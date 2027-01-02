# Backups, restore and moving databases

## What a backup holds

A backup is one zip file with a `manifest.json` and one file per database table. It holds your
accounts, organizations, storage settings, repos, shares, book metadata and server settings. It
does **not** hold the book files themselves: back up your storage folders separately (the
`metadata.opf` and cover beside each book mean the files make sense on their own).

The format doesn't depend on the database, so a backup taken on SQLite restores into PostgreSQL
or MariaDB, and the other way round.

**Keep backups as safe as the server.** They contain password hashes and sealed secrets.

## Daily backups (on by default)

Every server takes a backup **every day at 03:00 UTC** and keeps the last **7**, in the `backups`
folder of its data folder (`/data/backups` in Docker, `/var/lib/echobook/backups` with the Linux
packages). Administrators can change the time, the sections, how many to keep, and the destination
(a folder, or one of the server's storage locations) through the API (`PUT /api/v1/backups/schedule`,
documented at `/api/v1/docs` on your server). A page for this in the web client is planned.

## Take a backup now

On the server's command line (in Docker, prefix commands with
`docker compose -f deploy/docker-compose.yml --env-file deploy/.env exec server`):

```sh
echobook backup create                       # into <data>/backups
echobook backup create --out /mnt/usb/       # somewhere else
echobook backup verify echobook-backup.zip   # check every checksum
echobook backup list                         # the scheduled backups
```

Administrators can also start one and download it through the API (`/api/v1/backups`).

## Restore

Restore is done on the command line. Stop the server first:

```sh
echobook backup restore echobook-backup.zip
```

In Docker, stop the server and run the command in a one-off container that shares its volume
(copy the backup into the volume's `backups` folder first):

```sh
docker compose -f deploy/docker-compose.yml --env-file deploy/.env stop server
docker compose -f deploy/docker-compose.yml --env-file deploy/.env run --rm server backup restore /data/backups/echobook-backup.zip
docker compose -f deploy/docker-compose.yml --env-file deploy/.env start server
```

- It checks every checksum first, and needs an empty database. `--force` first saves a snapshot
  of the current database in `<data>/backups`, then replaces it.
- It brings the backup up to this server's version on the way in.
- **Use the same secret key** (`ECHOBOOK_SECRET_KEY`, or the `secret.key` file in the data folder).
  If the new server has a different key, restore stops before changing anything. Give it the old
  key in a file to re-seal the secrets under the new one:
  `echobook backup restore echobook-backup.zip --old-secret-key-file old.key`.

## Move to another database

EchoBook starts on SQLite, which is fine for a home. To move to PostgreSQL or MariaDB (for
example, to run more than one server replica):

1. Create an empty database and a user for EchoBook.
2. Stop the server.
3. Run:

   ```sh
   echobook db migrate --to postgresql+asyncpg://echobook:PASSWORD@db.example.com/echobook
   # or mysql+aiomysql://echobook:PASSWORD@db.example.com/echobook
   ```

   It creates the tables, copies every row, and compares row counts and checksums.
4. Set `ECHOBOOK_DATABASE_URL` to the address it prints (with Helm: `database.url` or
   `database.existingSecret`), keep the same secret key, and start the server.

It never switches over on its own, so your SQLite database stays as it was until you change the
setting.

You can also restore a backup straight into another database:
`echobook backup restore echobook-backup.zip --database postgresql+asyncpg://…`.

## Upgrades

With Helm, a backup is taken automatically before every upgrade. With Docker or packages, run
`echobook backup create` before you update.
