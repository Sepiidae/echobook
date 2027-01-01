# 3. Database-neutral backup format that doubles as the migration path

Date: 2027-01-01 · Status: accepted

## Context
SQLite is the default. Users must be able to back up daily to many targets, pick what is included,
and move to PostgreSQL or MariaDB.

## Decision
A backup is a `tar.zst` holding `manifest.json` (schema revision, components, counts, checksums) and
one NDJSON file per table, plus the chosen file components (settings, OPF sidecars, covers,
optionally media). Restore creates the schema at the backup's Alembic revision on *any* supported
database, loads the rows, then upgrades to head. Migrating a database is simply a restore to a new URL.

## Consequences
The database engine's native dump tools aren't used. Every new table must be added to the
backup/restore round-trip test, which CI runs against all three databases.
