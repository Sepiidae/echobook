# EchoBook user guide

EchoBook is about getting you to your books in the best way possible, whether you read them, hear
them, or both at once ([the EchoBook Manifesto](../../MANIFESTO.md)). These pages explain how to
set it up and use it. They describe what works in the released versions, and say which version
brought each newer feature. Plans that haven't been released yet are listed under **Planned**,
with a link to follow their progress where there is one.

## Set up a server

1. [Installing EchoBook](installing.md): Docker, Kubernetes (Helm) and packages.
2. [First run and the administrator account](first-run.md).
3. [Users, storage and repos](users-storage-repos.md): who can store books, and where.

## Build your library

4. [Uploading and reviewing books](uploading-and-review.md), including fast bulk review.
   [Importing from another library server](importing.md): Audiobookshelf, Calibre, Kavita, Komga,
   BookLore and Storyteller, with reading progress, and
   [Importing from Jellyfin](importing-jellyfin.md).
5. [Sharing and DLNA](sharing-and-dlna.md): share repos with people, and with TVs and speakers.
6. [Backups, restore and moving databases](backups.md).

## Read and listen

7. [Reading and listening on the web](web-reading-and-listening.md), including read-along.
8. [The desktop and Android apps](apps.md), and connecting them to Audiobookshelf, OPDS, Kavita,
   Komga, Calibre and Jellyfin. **You don't need the EchoBook server to use them.**
9. [Accessibility](accessibility.md): what helps today, and what is planned.
10. [Making audiobooks with text-to-speech](audiobooks.md): turn an EPUB or PDF into an audiobook
    with read-along, and (for administrators) set up the speech services it uses.

## The parts of EchoBook

| Part | What it does |
|---|---|
| [Server](https://github.com/Sepiidae/echobook-server) | Keeps your library: uploads, metadata, storage, users, sharing, backups |
| [Web client](https://github.com/Sepiidae/echobook-web) | Runs in a browser. Where you upload, review and manage the library |
| [Apps](https://github.com/Sepiidae/echobook-clients) | Windows, macOS, Linux and Android. Read, listen and read along, offline too |

Something wrong or missing in these pages? [Open an issue](https://github.com/Sepiidae/echobook/issues).
