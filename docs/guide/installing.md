# Installing EchoBook

A home for your books has two parts that you install: the **server**, which keeps the library,
and the **web client**, the website you use to manage it. The
[desktop and Android apps](apps.md) are installed separately on each device.

Pick one way to install:

- [Docker Compose](#docker-compose): the easiest way on one machine.
- [Kubernetes with Helm](#kubernetes-helm): for a cluster.
- [Packages](#packages-deb-rpm-msi): the server as a system service on Linux or Windows.

## Docker Compose

You need Docker with the Compose plugin. The Compose file runs the server (port 8080) and the web
client (port 8081), with SQLite and a Docker volume for your data.

```sh
git clone https://github.com/Sepiidae/echobook.git
cd echobook
echo "ECHOBOOK_SECRET_KEY=$(openssl rand -hex 32)" > deploy/.env
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d
```

Open <http://localhost:8081> and go on to [first run](first-run.md).

- **Keep `deploy/.env` safe and backed up.** `ECHOBOOK_SECRET_KEY` seals stored secrets and signs
  web sessions. A backup restored on a server with a different key needs the old key (see
  [backups](backups.md)).
- Pin a version by adding `ECHOBOOK_VERSION=0.4.0` (for example) to `deploy/.env`. The default is
  `latest`.
- To reach EchoBook from other machines, put it behind a reverse proxy with HTTPS, such as
  `https://books.example.com`, pointing at port 8081 for the web client. The apps need the
  server's address (port 8080, or a second hostname for it).

Running the server container on its own:

```sh
docker run -d -p 8080:8080 -v echobook-data:/data \
  -e ECHOBOOK_SECRET_KEY="$(openssl rand -hex 32)" ghcr.io/sepiidae/echobook-server
```

The images are multi-arch (amd64 and arm64) and include ffmpeg and bsdtar.

## Kubernetes (Helm)

```sh
helm repo add echobook https://sepiidae.github.io/echobook
helm install echobook echobook/echobook \
  --set ingress.enabled=true --set ingress.host=books.example.com
```

- The chart installs the server and the web client. By default it uses SQLite on a 20 GiB volume
  and the cluster's default StorageClass and IngressClass.
- With SQLite, keep `server.replicas` at 1. For more replicas, set `database.url` (or
  `database.existingSecret`) to PostgreSQL or MariaDB.
- A secret key is generated for you unless you set `secretKey.existingSecret`.
- Before each `helm upgrade`, a hook job takes a backup and updates the database schema
  (`upgradeHook.enabled`, on by default).
- DLNA is off by default. See [sharing and DLNA](sharing-and-dlna.md) and the
  [chart README](../../deploy/helm/echobook/README.md) before turning it on.

Every setting is in [`values.yaml`](../../deploy/helm/echobook/values.yaml).

## Packages (deb, rpm, MSI)

Each [server release](https://github.com/Sepiidae/echobook-server/releases) has:

| Package | Installs |
|---|---|
| `echobook-server_<version>_amd64.deb` / `_arm64.deb` | A systemd service, `echobook-server`, started on install |
| `echobook-server-<version>-1.x86_64.rpm` / `.aarch64.rpm` | The same, for Fedora, RHEL and similar |
| `echobook-server-<version>-x64.msi` | A Windows service, "EchoBook Server", in `Program Files\EchoBook Server` |
| `echobook-server-<version>-macos-arm64.tar.gz` | The `echobook` program for Apple silicon Macs, to run yourself |

On Linux:

- Data lives in `/var/lib/echobook`. Settings go in `/etc/echobook/server.env` as
  `ECHOBOOK_...=value` lines (create the file, then `sudo systemctl restart echobook-server`).
- The server listens on `127.0.0.1:8080`. To reach it from other machines, set
  `ECHOBOOK_HOST=0.0.0.0` or put a reverse proxy in front.
- Install `ffmpeg` and `bsdtar` (libarchive-tools) too. The packages recommend them.

On Windows the data lives in `%ProgramData%\EchoBook`.

**The web client** is not packaged yet (MSI, deb and rpm are planned). Run it with Docker
(`ghcr.io/sepiidae/echobook-web`), or install the wheel from its
[release page](https://github.com/Sepiidae/echobook-web/releases) with Python 3.12 or newer:

```sh
pipx install ./echobook_web-<version>-py3-none-any.whl
ECHOBOOK_WEB_API_URL=http://127.0.0.1:8080 \
ECHOBOOK_WEB_STORAGE_SECRET="$(openssl rand -base64 32)" echobook-web   # http://127.0.0.1:8081
```

Keep the storage secret the same between restarts, or everyone has to sign in again.

## Server settings you may want

All server settings are environment variables starting with `ECHOBOOK_`.

| Setting | Default | What it does |
|---|---|---|
| `ECHOBOOK_DATA_DIR` | `./data` (`/data` in Docker) | Database, library, staging and backups |
| `ECHOBOOK_DATABASE_URL` | SQLite in the data folder | PostgreSQL (`postgresql+asyncpg://…`) or MariaDB (`mysql+aiomysql://…`) |
| `ECHOBOOK_SECRET_KEY` | generated in `<data>/secret.key` | Seals secrets; at least 32 characters |
| `ECHOBOOK_HOST`, `ECHOBOOK_PORT` | `127.0.0.1`, `8080` | Where the API listens |
| `ECHOBOOK_SQLITE_JOURNAL_MODE` | `wal` | Use `delete` on a network share (NFS, SMB) |
| `ECHOBOOK_MAX_UPLOAD_BYTES` | 8 GiB | Largest single upload |
| `ECHOBOOK_WORKERS` | `2` | Background job slots in the server process |

## Updating

- **Docker:** `docker compose -f deploy/docker-compose.yml --env-file deploy/.env pull && docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d`.
- **Helm:** `helm repo update && helm upgrade echobook echobook/echobook`.
- **Packages:** install the newer package over the old one.

The server updates its database schema when it starts (`ECHOBOOK_AUTO_MIGRATE`, on by default).
Take a [backup](backups.md) first.

Next: [first run and the administrator account](first-run.md).
