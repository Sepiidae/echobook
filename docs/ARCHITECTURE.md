# EchoBook architecture and plan

EchoBook is a self-hosted library manager for ebooks and audiobooks. You upload books and audio,
EchoBook pulls the metadata out, you review and approve it, and the book is filed as
`repo / author / series / book`. Users read and listen from web, desktop and mobile clients, which
sync progress and can keep books offline.

## 1. Projects and repositories

| Repo | Language | What it is | Ships as |
|---|---|---|---|
| [`echobook`](https://github.com/Sepiidae/echobook) | docs, YAML | Umbrella: this plan, ADRs, Helm chart, docker-compose, release matrix | Helm chart repo (gh-pages) |
| [`echobook-server`](https://github.com/Sepiidae/echobook-server) | Python 3.12+ | REST API: auth, orgs, users, groups, repos, storage, ingest, metadata, backups, sharing (OPDS, DLNA) | Docker, MSI, deb, rpm, wheel |
| [`echobook-web`](https://github.com/Sepiidae/echobook-web) | Python 3.12+ | Web client. **The only client that writes**: uploads, metadata review, repos, storage, sharing, admin | Docker, MSI, deb, rpm, wheel |
| [`echobook-clients`](https://github.com/Sepiidae/echobook-clients) | Rust | Desktop app (Windows, macOS, Linux) and mobile apps (Android, iOS). Read-only: browse, read, listen, offline cache, progress sync | MSI, dmg, deb, rpm, AppImage, apk/aab, ipa |

Splitting them this way means:

- Each part has its own version and release schedule. A fix to the web UI doesn't rebuild the server.
- Server and web scale separately (see the Helm chart: `server.replicas`, `web.replicas`).
- The only thing shared between them is the contract: **the OpenAPI document** the server
  publishes at `/api/v1/openapi.json` (checked into `echobook-server/openapi/v1.json` and attached to
  every release). Web and Rust clients generate their API bindings from it.

### Compatibility rules

- The API is versioned in the path (`/api/v1`). Within v1, changes are additive only.
- `GET /api/v1/meta` returns `{version, api: {min: 1, max: 1}, min_client: {web, desktop, mobile}}`.
  A client older than `min_client` tells the user to update and refuses to sync progress, so old
  clients can't corrupt data.
- Each component uses SemVer. A major version of the server may drop an API version, but only after
  at least one minor release that serves both.

## 2. Server (`echobook-server`)

**Stack:** FastAPI, Pydantic v2, SQLAlchemy 2 (async) + Alembic, uvicorn, APScheduler (in-process
jobs), [Apache OpenDAL](https://opendal.apache.org/) (Python bindings) for every storage and backup
target, argon2-cffi, pyotp, webauthn, Authlib, lxml, ebooklib, mutagen, pypdf. Managed with `uv`.

### 2.1 Data model (core tables)

```
organization ─┬─ group ─── group_member ── user
              └─ org_member ── user (role: owner | admin | member)
user ── credential (password | totp | passkey | oidc:<provider>)   session / refresh_token
storage_location (kind: fs|sftp|s3|gcs|gdrive|azblob, config_encrypted, owner: org|user,
                  approved_by, quota_bytes, used_bytes)
repo (owner_user | owner_org, storage_location, name, path_template)
repo_share (repo, principal: user|group, permission: read | write | manage)
work (title, sort_title, subtitle, description, language, published, isbn/asin/identifiers,
      series_id, series_index, tags)       contributor (author | narrator | editor | translator)
asset (work, kind: ebook|audio, format, path, size, sha256, duration_ms, chapters_json)
cover (work, source, path, width, height)
ingest (uploader, repo, staging_path, status: uploaded|extracting|review|approved|rejected|failed,
        proposed_metadata_json, approved_metadata_json, errors)
progress (user, work, asset, locator_json, percent, device_id, updated_at)   progress_history
entitlement (user, token, features, expires_at)    backup_policy / backup_run    audit_log
```

All primary keys are UUIDv7. Column types stay within what SQLite, PostgreSQL and MariaDB all do
well (no arrays, JSON stored as `JSON`/`TEXT`), so the same Alembic migrations run on all three.
CI runs the test suite against all three.

### 2.2 Authentication

| Method | How |
|---|---|
| Username + password + MFA | argon2id hashes. MFA by TOTP (pyotp) or a passkey as the second factor; one-time recovery codes. Admins can require MFA per org. |
| Username + passkey | WebAuthn (`webauthn` package), discoverable credentials, so passwordless sign-in also works |
| Google, Facebook, GitHub, Microsoft, Apple, any OIDC | Authlib. Admin configures providers in settings. Accounts are linked by verified email only when the admin allows it. |

Tokens: short-lived access JWT (15 min, EdDSA) + rotating refresh token (stored hashed and revoked
on reuse). Web uses an httpOnly cookie session. Desktop signs in with OAuth 2.0 authorization code +
PKCE through a loopback redirect, mobile through a custom scheme. Clients keep refresh tokens in the
OS keychain.

### 2.3 Storage

Each `storage_location` is an OpenDAL operator: filesystem, SFTP/SCP, S3 (and S3-compatible such as
MinIO and R2), GCS, Google Drive, Azure Blob. Credentials are encrypted at rest (AES-GCM, key from
`ECHOBOOK_SECRET_KEY` or a key file).

**Who pays for storage:** users get no storage by default.
- An **admin** creates *server* locations (usually local filesystem) and grants them to users or
  groups with a quota.
- Otherwise a user adds **their own** cloud location (their S3 bucket, GCS bucket, Google Drive
  folder). The server checks it with a write/read/delete probe before it can be used.
- Creating a repo requires a location the user may use. Uploads are refused over quota.

Downloads and streams use HTTP Range. For S3/GCS the server hands out short-lived pre-signed URLs,
so large files don't pass through the API pods. Filesystem and SFTP are streamed by the server.

### 2.4 Ingest pipeline (upload → metadata → review → organize)

```
upload (resumable, tus protocol, chunked)      ──► staging area on the target repo's location
  │
  ▼ job: identify   magic bytes + extension; zip/folder of MP3s grouped as one audiobook
  ▼ job: extract    EPUB: OPF (ebooklib/lxml)   PDF: info dict + XMP (pypdf)   MOBI/AZW3: EXTH
  │                 CBZ/CBR: ComicInfo.xml      M4B/MP3/FLAC/OGG/Opus: tags + chapters (mutagen)
  ▼ job: enrich     optional online lookups: Open Library, Google Books, Audnexus (ASIN),
  │                 each its own provider plugin, rate limited, admin can turn off
  ▼ job: cover      embedded cover → first image/page → online providers; keep the best by size
  ▼ status=review   proposed metadata with the source of each field and a confidence score
  │
  ▼ user edits and approves in the web client (or "approve all high-confidence" for bulk)
  ▼ job: organize   move to {repo}/{author_sort}/{series}/{series_index:02} - {title}/
                    write metadata.opf (OPF 3, Calibre-compatible) + cover.jpg beside the files,
                    upsert database rows, remove staging
```

- **The XML sidecar (`metadata.opf`) travels with the files.** The database indexes them and can
  be rebuilt from them (`echobook repo rescan`). That means a repo can be moved, backed up without
  the database, or read by Calibre and Audiobookshelf.
- Books without a series go in `{author}/{title}/`. The path template can be changed per repo.
- Duplicates are detected by sha256 and ISBN/ASIN. An audiobook and an ebook of the same work are
  linked to one `work` (the user confirms), so clients can switch between reading and listening.

### 2.5 Sharing

- **Between users:** `repo_share` grants read, write or manage to a user or group. Write still means
  "through the web client"; native clients are read-only.
- **To TVs and devices on the local network:**
  - **DLNA/UPnP MediaServer** (SSDP + ContentDirectory) for audiobooks, browsable by
    Author / Series / Book. It needs multicast, so it runs either in the server process (bare
    metal, MSI, deb or rpm, or Docker with `network_mode: host`) or as a small
    `echobook share-agent` on the LAN that proxies to a server in Kubernetes. The desktop client
    can also serve its offline cache over DLNA.
  - **OPDS 1.2 and 2.0 catalogs** (`/opds`) for ebook reader apps (KOReader, Moon+, Thorium,
    e-ink readers).
  - Optional read-only **WebDAV** for other devices. Each repo owner chooses which repos appear on
    which protocol. It is off by default.

### 2.6 Backups, restore and database migration

- Runs **daily** (cron set by the admin) via APScheduler, with a single-runner lock in the database
  so only one replica runs it.
- **Components you choose** to keep backups a sane size:
  `database` (always) · `settings` · `sidecars` (metadata.opf) · `covers` · `media` (off by default)
  · per-repo include/exclude.
- **Format:** `echobook-backup-<utc>.tar.zst` containing `manifest.json` (schema revision,
  components, row counts, sha256 of every part) and **one NDJSON file per table**. It doesn't depend
  on any one database, so the same file restores into SQLite, PostgreSQL or MariaDB:
  `echobook restore <file> --database postgresql+asyncpg://…` creates the schema with Alembic at the
  backup's revision, loads the rows, then upgrades to head. **That's how you migrate** off SQLite.
- **Targets:** any OpenDAL operator, the same as storage: local directory, SCP/SFTP, S3, GCS,
  Google Drive, Azure. Optional encryption with `age`.
- **Retention:** keep 7 daily, 4 weekly and 12 monthly (configurable). Every run is recorded in
  `backup_run` and can be checked (`echobook backup verify`).
- A backup is also taken automatically **before every schema migration**, which is what makes
  automatic updates safe.

### 2.7 Operations

- One package, with these commands: `echobook serve`, `echobook worker` (or run jobs in-process when
  there's only one node), `echobook migrate`, `echobook backup|restore|verify`, `echobook share-agent`,
  `echobook admin create`.
- Settings come from environment variables, then `/etc/echobook/server.toml`, then the admin UI.
- `/healthz`, `/readyz`, and Prometheus metrics at `/metrics`.

## 3. Web client (`echobook-web`)

- **Python, [NiceGUI](https://nicegui.io/)** (FastAPI + Vue/Quasar, a **Material Design**
  component set) with a Material 3 colour theme and dark mode.
- **It's the only client that writes.** Drag-and-drop and folder upload (tus, resumable), a metadata
  review queue (side by side: extracted value, online value, your edit; cover picker), repos,
  storage locations, shares, users and groups, auth providers, backups, and the admin console. It
  can also read and play in the browser (epub.js and HTML audio).
- It talks to the server **only through the REST API**, using a Python client generated from the
  OpenAPI document. It has no database access, so it can be scaled and upgraded separately.

## 4. Native clients (`echobook-clients`, Rust)

```
crates/
  echobook-core     API client (reqwest, generated from OpenAPI), auth + keyring, offline cache,
                    sync queue, feature gates (entitlements)
  echobook-player   audio: symphonia decode, cpal output, chapters, speed (time-stretch), sleep timer
  echobook-reader   EPUB/CBZ parsing and pagination, Readium-style locators; PDF via pdfium-render
apps/
  desktop           Slint UI (Material style), Windows/macOS/Linux, Velopack updates
  mobile            Slint UI (Material style), Android (android-activity) and iOS
```

- **UI: [Slint](https://slint.dev)** with its built-in **Material** style. It is native, needs no
  WebView, and one UI codebase runs on desktop and mobile. Slint is used under its Royalty-free
  licence. Our code stays MIT, but the apps must show Slint attribution (see ADR 0002).
- **Read-only.** Browse, search, read, listen. The only things they write are progress, bookmarks
  and device registration.
- **Offline cache:** download a book or a whole series. Files are stored by content hash in SQLite
  (rusqlite), with a size cap, LRU eviction and pinning ("keep this series").
- **Progress sync:** ebook positions as Readium locators (href + progression + CFI), audio as
  `{asset, track, position_ms}`. Updates made offline are queued and sent when back online. On a
  conflict the newest position wins. If another device is further ahead, the client asks "Jump to
  where you left off on *Pixel 9*?"
- Mobile must play audio in the background (Android foreground service, iOS audio session). That
  is the biggest platform risk and gets a spike early (see §8).

## 5. Feature gating (donations and paid features)

Everything is MIT licensed. Gating is a nudge toward donating, not copy protection: a fork can take
it out, and that's accepted.

- An **entitlement** is a signed token (Ed25519, with a public key built into the clients) that
  lists features and an expiry date. It is issued by the project's donation/licence service and
  attached to a user account through the server, so it follows the user to every device.
- Gates exist **only in the clients**, in one place: `echobook-core::features`. The server and web
  are never gated. Self-hosters always get the full server.
- Suggested tiers (to decide):

| Feature | Free | Supporter |
|---|---|---|
| Read, listen, stream, progress sync | ✓ | ✓ |
| Offline download, single book | ✓ | ✓ |
| Offline download, whole series / auto-download next | — | ✓ |
| Devices signed in at once | 2 | unlimited |
| Desktop serving its cache over DLNA | — | ✓ |
| Themes, sleep timer extras, listening stats | — | ✓ |

- Clients show a small "Support EchoBook" link. A locked feature explains what it is and links to
  donate. It never nags during playback.

## 6. Packaging, installation and automatic updates

| | Server | Web | Desktop | Mobile |
|---|---|---|---|---|
| **Docker** (ghcr.io/sepiidae/…) | ✓ multi-arch | ✓ multi-arch | — | — |
| **Helm** (umbrella chart: server + web, optional PostgreSQL) | ✓ | ✓ | — | — |
| **MSI** (Windows service) | ✓ PyInstaller + WiX | ✓ | ✓ | — |
| **deb / rpm** (systemd unit) | ✓ nfpm | ✓ nfpm | ✓ | — |
| **pkg / dmg** (macOS) | ✓ launchd | ✓ | ✓ dmg | — |
| **apk / aab, ipa** | — | — | — | ✓ |

An **all-in-one** install (server + web in one service) is the default for MSI, deb, rpm and pkg,
for home users. Docker and Helm keep them separate.

**Automatic updates**, following the rustyamp pattern:
- Every release publishes `latest.json` (version, URL and sha256 per platform) to gh-pages.
- **Server/web MSI and pkg:** a daily check. Updates install on their own, or when the admin clicks
  "update" (their choice). The service takes a backup, installs, migrates, then restarts.
- **deb/rpm:** apt and dnf repositories on gh-pages. A `echobook-autoupdate.timer` (optional, off by
  default) runs `apt-get install --only-upgrade echobook` or the dnf equivalent.
- **Docker:** `:1`, `:1.4` and `:latest` tags. The admin UI shows "update available". Automating it
  is left to Watchtower or Renovate.
- **Helm:** chart repo at `https://sepiidae.github.io/echobook/charts`, with a `helm upgrade`
  pre-upgrade hook Job that runs the backup and then `echobook migrate`.
- **Desktop:** [Velopack](https://velopack.io) gives delta updates on Windows, macOS and Linux.
- **Mobile:** through the app stores (and F-Droid for the apk).

## 7. CI/CD (GitHub Actions, the same in every repo)

- `ci.yml` on every pull request and push to `main`. It ends in one **`CI passed`** job, which is
  the check branch protection requires.
  - Python: `ruff check`, `ruff format --check`, `mypy`, `pytest` on Python 3.12 and 3.13. The
    server also runs pytest against SQLite, PostgreSQL and MariaDB service containers once database
    code exists. Docker build (no push) and `pip-audit` also run.
  - Rust: `cargo fmt --check`, `clippy -D warnings`, `cargo test` on Linux, macOS and Windows, plus
    an Android `cargo ndk` build.
  - Umbrella: `helm lint`, `helm template`, and `docker compose config`.
- `release.yml` runs on a `v*` tag. It builds every package, pushes images to GHCR, creates the
  GitHub release, then updates `latest.json`, the apt/dnf repos and the Helm chart repo. Tags are
  only ever pushed by a person.
- Dependabot for pip, cargo and actions. CodeQL for Python. `cargo deny` for licences and
  advisories.

## 8. Milestones

| # | Milestone | Repos | Exit criteria |
|---|---|---|---|
| M0 | Scaffolding | all | Repos, licences, AGENTS.md, CI green, this plan |
| M1 | Server core | server | Users, local auth + TOTP, orgs and groups, filesystem storage, repos, SQLite and Alembic; tests on all 3 databases |
| M2 | Ingest | server, web | Upload EPUB/M4B/MP3, extract, review in web, organize + OPF sidecar, covers |
| M3 | Auth & storage breadth | server, web | Passkeys, OIDC providers, S3/GCS/SFTP/Google Drive, quotas, admin approval, repo sharing |
| M4 | Backups & migration | server | Scheduled selective backups to every target, restore, SQLite → PostgreSQL/MariaDB migration test in CI |
| M5 | Packaging & updates | all | MSI, deb, rpm, pkg, Docker, Helm, latest.json, apt/dnf repos, automatic update flows |
| M6 | Desktop client | clients | Browse, stream, EPUB reader, audio player, offline cache, progress sync, Velopack |
| M7 | Mobile clients | clients | Android then iOS; background audio; stores |
| M8 | Local sharing | server, clients | DLNA MediaServer, share-agent, OPDS, WebDAV |
| M9 | Entitlements | clients, server | Signed entitlements, gates, donation link |

**Spike first (before M6):** Slint on Android and iOS with background audio playback, and EPUB
rendering quality in Slint. If the EPUB renderer isn't good enough, the fallback is a minimal
system WebView used only for the reader view (ADR needed).

## 9. Open decisions

1. Public or private repos (MIT implies public). They're created private for now.
2. Who runs the entitlement issuer: a hosted Sepiidae service, or GitHub Sponsors webhooks only?
3. Tiers in §5.
4. Whether to ship DLNA in the server by default or only in the share-agent.
5. Comics (CBZ/CBR) and PDFs: fully supported in M2, or later?
