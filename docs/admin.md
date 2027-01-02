# Admin guide

Everything you need to run an EchoBook server. Start at the top and work down.

1. [Installing](guide/installing.md): Docker Compose, Kubernetes (Helm) or packages.
2. [First run and the administrator account](guide/first-run.md).
3. [Users, storage and repos](guide/users-storage-repos.md): who can store books, and where.
4. [Sharing and DLNA](guide/sharing-and-dlna.md): sharing with people, TVs and speakers.
5. [Backups, restore and moving databases](guide/backups.md).
6. [Helm chart settings](deploy/helm.md): every value, replicas and external databases.
7. [Compatibility](releases/COMPATIBILITY.md): which server, web and app versions were tested together.

Keep `ECHOBOOK_SECRET_KEY` safe and backed up: it seals stored secrets and signs web sessions.
