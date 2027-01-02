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
supporter_license (user, key_text)      sync_map (work, source, anchors)
job (kind, owner, status, progress, eta) ── job_task        tts_provider (base_url, key_encrypted)
generation_prefs (user)    import_source (kind: abs, url, token_encrypted, last_sync)
backup_policy / backup_run    audit_log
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
  ▼ job: extract    EPUB: OPF (ebooklib/lxml)   PDF: info dict + XMP + outline (pypdf)
  │                 MOBI/AZW3: EXTH   CBZ/CBR/CB7: ComicInfo.xml, page images
  │                 M4B/MP3/FLAC/OGG/Opus: tags + chapters (mutagen)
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
- **PDFs and comics (CBZ/CBR/CB7) are fully supported from M2**: metadata, covers from the first
  page, page counts and page-based progress.
- Duplicates are detected by sha256 and ISBN/ASIN. An audiobook and an ebook of the same work are
  linked to one `work` (the user confirms), so clients can switch between reading and listening.

### 2.5 Sharing

- **Between users:** `repo_share` grants read, write or manage to a user or group. Write still means
  "through the web client"; native clients are read-only.
- **To TVs and devices on the local network:**
  - **DLNA/UPnP MediaServer** (SSDP + ContentDirectory) for audiobooks, browsable by
    Author / Series / Book. **Off by default, at two levels**: the admin turns it on for the
    server (`ECHOBOOK_DLNA_ENABLED`) *and* the repo owner turns it on for each repo. A repo is
    only visible when both are on. It needs multicast, so it runs either in the server process (bare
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

### 2.8 Job queue

Long-running work goes through **one shared queue**, so users can always see what's happening:
ingest, audiobook generation, Audiobookshelf imports, backups, alignment and rescans.
- `job` (kind, owner, status: queued | running | paused | waiting for user | done | failed |
  cancelled, progress 0–100, ETA, message, created/started/finished) and `job_task` (a step within a
  job: a chapter, a segment, an item). Stored in the database, so jobs survive restarts and resume
  from their last finished task.
- API: list, get, cancel, pause, resume, retry, reorder, plus a live **Server-Sent Events** stream
  (`/api/v1/jobs/{id}/events` and `/api/v1/jobs/events` for everything you can see).
- Web: a **Queue** page with live progress bars, per-task detail, logs and controls. Admins see
  every user's jobs. Limits on concurrency per kind and per external provider.

### 2.9 Read-along (page turns follow the audio)

When a work has both an ebook and audio, the reader follows the narration: it turns pages and
highlights the current sentence, and switching between reading and listening continues at the
same place. It's built on a per-work **sync map** (ADR 0005), a sorted list of anchors
`{audio: (asset, track, ms), text: (href + char offset | PDF/comic page)}`. Clients interpolate
between anchors. Sources, best first:
1. **EPUB 3 Media Overlays** (SMIL) in the book: exact.
2. **Generated audio** (§2.10): exact, because we know which text made each segment.
3. **Forced alignment**: speech-to-text with word timings (faster-whisper, optional, run as a
   queue job; a GPU helps), fuzzy-aligned to the ebook text. One anchor every sentence or so.
4. **Chapter alignment**: ebook chapters matched to audio chapters, with linear interpolation
   inside each chapter. Coarse, but works with nothing else.

PDFs get page-level anchors (from text when there is a text layer). Comics get page anchors only
when the user places them. Sync maps are saved as a `sync.json` sidecar next to `metadata.opf`,
and can be nudged in the web client. Read-along is free.

### 2.10 Audiobook generation (text to speech)

Turns a PDF, EPUB, MOBI/AZW3, DOCX, TXT or Markdown book into an audiobook.
- **Providers:** the admin adds one or more **OpenAI-compatible speech endpoints**
  (`POST {base_url}/v1/audio/speech`: hosted services, or self-hosted ones such as Kokoro-FastAPI,
  OpenedAI-Speech, or a MeloTTS wrapper) with an API key (encrypted, never returned). Admins also
  set who may generate, concurrency, and optional character quotas.
- **User preferences** (changeable per job): provider, model, voice (with preview), speed, MP3
  and/or M4B, bitrate, one file per chapter (preferred) or one file, what to read aloud
  (headings, footnotes, alt text), a pronunciation dictionary, and the target repo.
- **Pipeline** (a queue job, resumable per segment): extract the text → find chapters (TOC, nav or
  PDF outline; otherwise headings, "Chapter N" and roman-numeral patterns, page breaks; at worst
  ~20-minute splits at paragraph boundaries; the user can review the chapters first) → split into
  sentence groups under the provider's limit → synthesise with retries and rate limits → assemble
  with ffmpeg (loudness normalised) into per-chapter MP3s (ID3 tags and cover) and an M4B (chapter
  markers, tags and cover) → link to the same `work` as the ebook and write the **sync map** from
  the segment timings → review queue → organised like any other book.

### 2.11 Importing from other library servers

All imports share one **connector framework**: connect → dry-run preview → map libraries to repos
and users → import as a queue job → re-sync later (only new or changed items). Dedupe rules,
storage quotas and "never write to the source" are the same for every connector. Connectors:
**Audiobookshelf** (details below), **Calibre** (content server API or a library folder's
`metadata.db` + OPF files), **Kavita**, **BookLore**, **Komga** and **Storyteller**. Storyteller's
aligned EPUB 3 Media Overlays become read-along sync maps (#17).

Audiobookshelf:

- Connect with an ABS URL and API token (read-only use, encrypted), or point at an ABS library
  folder that EchoBook can see and read its `metadata.json` / `metadata.abs` sidecars.
- ABS book libraries become repos. Items become works with their audio and ebook assets, metadata,
  chapters, covers, bookmarks and (optionally) each user's progress, with ABS users matched to
  EchoBook users by the admin. Podcast libraries are skipped for now.
- A dry-run preview comes first. The import then runs as a queue job. Duplicates are found by
  hash, ASIN/ISBN, then author+title. ABS metadata counts as reviewed. Running it again imports
  only new or changed items, so both servers can run side by side during a move.

### 2.12 Public-domain catalogs

Users can browse and search **Project Gutenberg, Standard Ebooks, Feedbooks Public Domain,
ManyBooks** (only if it offers an official API or feed) and **LibriVox** (audiobooks) from a
Discover page, and add books to a repo. Downloads go through normal ingest with the metadata
already filled in. EchoBook uses each site's official API, OPDS feed or catalog dump (never
scraping), caches and rate-limits, honours robots.txt and terms, and keeps attribution. LibriVox
recordings are paired with the matching Gutenberg text for read-along. The admin can turn each
catalog off (#18).

### 2.13 Scans to ebooks (OCR)

Users upload page images (PNG, TIFF, JPEG), scanned PDFs, a zip or a folder. Pages are sorted by
file name ascending by default. Metadata is found as in a normal import (§2.4). A queue job then:
runs OCR through an **external program** (Tesseract by default, called as a subprocess, never
linked; ADR 0007) → drops blank pages and flags duplicate pages → asks the admin-configured
**decision model** whether each page starts a new chapter → asks an **LLM** for the chapter
name or number (a free string; not every book has numbers) → builds a reflowable EPUB with
chapters, with the cover and chapter art extracted from the scans → builds a **PDF of all the
page photos**, compressed to a sane size, kept with every EPUB generated. The result goes to the
normal review queue, and can be read, read aloud (§2.10) and read along (§2.9) (#36).

## 3. Web client (`echobook-web`)

- **Python, [NiceGUI](https://nicegui.io/)** (FastAPI + Vue/Quasar, a **Material Design**
  component set) with a Material 3 colour theme and dark mode.
- **It's the only client that writes.** Drag-and-drop and folder upload (tus, resumable), a metadata
  review queue (side by side: extracted value, online value, your edit; cover picker), the job
  **Queue** page, audiobook generation settings, Audiobookshelf import, sync-map adjustment, repos,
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
  echobook-ui       egui screens and the Material 3 theme, shared by both apps
  desktop           eframe shell, Windows/macOS/Linux, Velopack updates
  mobile            eframe shell, Android (NativeActivity) and iOS
```

- **UI: [egui](https://github.com/emilk/egui)/eframe** (MIT/Apache-2.0) with our own **Material 3**
  theme in `echobook-ui`. It is native, needs no WebView, and one UI codebase runs on desktop and
  mobile (see ADR 0006, which replaced Slint for licensing reasons).
- **Read-only.** Browse, search, read, listen. The only things they write are progress, bookmarks
  and device registration.
- **Other servers:** the apps can also connect, read-only, to other open-source library servers
  through a `LibrarySource` trait in `echobook-core`: any **OPDS 1.2/2.0** catalog first (that
  covers calibre-web, Calibre, Kavita, Komga, BookLore and COPS), then the native APIs of
  Audiobookshelf, Kavita, Komga, the Calibre content server and Jellyfin. The offline cache,
  progress queue and read-along work the same for every source (#19).
- **Offline cache:** download a book or a whole series. Files are stored by content hash in SQLite
  (rusqlite), with a size cap, LRU eviction and pinning ("keep this series").
- **Progress sync:** ebook positions as Readium locators (href + progression + CFI), audio as
  `{asset, track, position_ms}`. Updates made offline are queued and sent when back online. On a
  conflict the newest position wins. If another device is further ahead, the client asks "Jump to
  where you left off on *Pixel 9*?"
- Mobile must play audio in the background (Android foreground service, iOS audio session). That
  is the biggest platform risk and gets a spike early (see §8).

## 5. Supporter features (GitHub Sponsors licence keys)

Everything is MIT licensed. Gating is a nudge toward sponsoring, not copy protection: a fork can
take it out, and that's accepted. Support goes through
[GitHub Sponsors](https://github.com/sponsors/Sepiidae). See ADR 0004.

- **What's gated:** only nice-to-have, top-level client features. Free forever: browse, search,
  stream, read (EPUB, PDF, comics), listen, progress sync, bookmarks, speed, basic sleep timer,
  single-book offline download, **read-along**. The server and web client are never gated, so
  self-hosters get everything they need.

| Bit | Feature | Free | Supporter |
|---|---|---|---|
| 0 | Download whole series, auto-download next | — | ✓ |
| 1 | Unlimited devices (free: 2) | — | ✓ |
| 2 | Desktop casts its cache over DLNA | — | ✓ |
| 3 | Themes and app icons | — | ✓ |
| 4 | Reading and listening stats | — | ✓ |
| 5 | Sleep timer extras (end of chapter, shake, fade) | — | ✓ |
| 6 | Reader typography (fonts, margins, spacing) | — | ✓ |
| 7 | Audio enhancements (boost, skip silence, EQ) | — | ✓ |
| 8 | Android Auto and CarPlay | — | ✓ |
| 9 | Widgets | — | ✓ |
| 10 | Smart shelves | — | ✓ |

- **Licence key:** an Ed25519 signature over *(the sponsor's normalised email, a 128-bit feature
  mask, expiry day)*. Bit *n* of the mask turns on feature *n*, and bit numbers are permanent.
  The email isn't stored in the key: the client checks the key against the signed-in account's
  email, so a key only works for that account. Keys look like `EB1-XXXXXXXX-…` (base32).
- **Issuing:** the maintainer runs `echobook-license issue --email … --all --days 400` (in
  `echobook-clients/tools`), with the signing key kept outside any repository. Sponsors' emails
  come from the Sponsors dashboard export, and the key goes to the sponsor by email. Automating this
  (a Sponsors webhook → a small issuer that signs and emails) is a later option.
- **Delivery to devices:** the user pastes the key once in the web client (Account → Supporter).
  The server stores it on the account *without judging it*, and every client fetches it and
  checks it locally. Guards are checked only in `echobook-core::features`
  (`Entitlements::guard`), before a feature starts. They never interrupt reading or playback.
- Clients show a small "Support EchoBook" link. A locked feature explains what it is and links to
  GitHub Sponsors.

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
- **Helm:** chart repo at `https://sepiidae.github.io/echobook`, with a `helm upgrade`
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
| M2 | Ingest | server, web | Job queue; upload EPUB/PDF/MOBI/CBZ/CBR/M4B/MP3, extract, review in web, organize + OPF sidecar, covers |
| M3 | Auth & storage breadth | server, web | Passkeys, OIDC providers, S3/GCS/SFTP/Google Drive, quotas, admin approval, repo sharing |
| M4 | Backups & migration | server | Scheduled selective backups to every target, restore, SQLite → PostgreSQL/MariaDB migration test in CI |
| M5 | Packaging & updates | all | MSI, deb, rpm, pkg, Docker, Helm, latest.json, apt/dnf repos, automatic update flows |
| M6 | Desktop client | clients | Browse, stream, EPUB reader, audio player, offline cache, progress sync, Velopack |
| M7 | Mobile clients | clients | Android then iOS; background audio; stores |
| M8 | Local sharing | server, clients | DLNA MediaServer, share-agent, OPDS, WebDAV |
| M9 | Supporter licences | clients, server, web | Real signing key, key stored on account, guards wired into features, Sponsors link |
| M10 | Imports | server, web | Connector framework; Audiobookshelf (#15), Calibre, Kavita, BookLore, Komga, Storyteller (#17) |
| M11 | Audiobook generation | server, web | OpenAI-compatible TTS, chapter detection, MP3 + M4B, queue (#14) |
| M12 | Read-along | server, web, clients | Sync maps (overlays, generated, aligned, chapter), follow-along in readers (#12) |
| M13 | Public-domain catalogs | server, web | Gutenberg, Standard Ebooks, Feedbooks, ManyBooks, LibriVox; Discover page (#18) |
| M14 | Other servers in the apps | clients | LibrarySource; OPDS, then Audiobookshelf, Kavita, Komga, Calibre, Jellyfin (#19) |
| M15 | Scans to ebooks | server, web | External OCR, blank/duplicate pages, chapter detection, EPUB + page PDF (#36) |

**Spike first (before M6):** egui on Android and iOS (an iOS winit shell) with background audio
playback, and EPUB rendering quality in egui. If the EPUB renderer isn't good enough, the fallback is a minimal
system WebView used only for the reader view (ADR needed).

## 9. Decisions (2027-01-01)

1. Repositories are **public**.
2. Supporter features are unlocked by **GitHub Sponsors** licence keys (§5, ADR 0004).
3. Only nice-to-have, top-level client features are gated (§5 table).
4. **DLNA is off by default**, per server and per repo (§2.5).
5. **PDFs and comics are in M2**, and **read-along** ties page turns to the audio as closely as the
   source allows (§2.9, ADR 0005).
6. Added: **audiobook generation** with OpenAI-compatible TTS (§2.10) and **Audiobookshelf import**
   (§2.11), both on the shared job queue (§2.8).
7. Added: imports from **Calibre, Kavita, BookLore, Komga, Storyteller** (§2.11), **public-domain
   catalogs** (§2.12), and the native apps connecting to **other library servers** (§4).
8. Added: **scans to ebooks** with an external (not linked) OCR program (§2.13, ADR 0007).
