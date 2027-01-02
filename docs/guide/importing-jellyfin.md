# Importing from Jellyfin

**Coming soon**: this needs EchoBook server with Jellyfin imports
([echobook-server#100](https://github.com/Sepiidae/echobook-server/pull/100)). This page is the
Jellyfin part of the import guide. The general steps (adding a connection, previewing, importing,
re-syncing) are the same for every kind of server.

If you keep books and audiobooks in Jellyfin, EchoBook can copy them into one of your repos, along
with where each person is in each book. Nothing on your Jellyfin server changes: EchoBook only
reads from it.

> You don't have to import to use Jellyfin with EchoBook. The desktop and Android apps can read
> and play straight from Jellyfin ([The desktop and Android apps](apps.md)). Import when you
> want the books kept in EchoBook, with its review, metadata and read-along.

## What comes across

| From Jellyfin | In EchoBook |
|---|---|
| Libraries whose content type is **Books** | You choose which ones. Other libraries (music, films) are never read |
| Ebooks: EPUB, PDF, MOBI, AZW3, FB2 | Ebooks |
| Comics: CBZ, CBR, CB7 | Comics |
| A single-file audiobook (M4B, M4A, MP3...) | An audiobook, with its chapters |
| The files of a multi-file audiobook | **One** audiobook, files in disc and track order, one chapter per file |
| Title, authors, narrators, series and number, publisher, year, description, genres, tags, rating, ISBN and other ids | The book's metadata, as a proposal that review can check |
| The cover | The book's cover |
| Each person's played state and listening position | Their reading progress |

**How a multi-file audiobook is recognised.** Jellyfin lists each file of an audiobook on its
own. EchoBook joins files that sit **in the same folder** and have **the same album tag**. Files
without an album tag are each imported as a book of their own. If an audiobook is split across
folders ("CD 1", "CD 2"), move its files into one folder in Jellyfin first, or combine the books
in EchoBook afterwards.

Not imported: Jellyfin collections and playlists, and positions inside ebooks (Jellyfin only
keeps whether an ebook has been read and how far through it is, as a percentage).

## Before you start

- **Jellyfin 10.8 or newer.**
- A **Jellyfin account** that can see the libraries. Its progress is what comes across (see
  [Progress for other people](#progress-for-other-people) for everyone's).
- **Allow media downloading** must be on for that account (Jellyfin: **Dashboard > Users >** the
  user **> Allow media downloading**). Without it Jellyfin refuses to hand over the ebook files,
  and the import reports that.
- In EchoBook, you must **manage** the repo you import into.

## Connect

1. Open **Import**, add a connection and choose **Jellyfin**.
2. Enter the server's **address**, such as `http://jellyfin.local:8096`. Use the address the
   EchoBook server can reach, which may differ from the one in your browser.
3. Enter your Jellyfin **username** and **password**.

   EchoBook signs in to Jellyfin **once, when you save**, and keeps only the access token
   Jellyfin gives it. **Your password is never stored.** If Jellyfin refuses the sign-in, nothing
   is saved and you see why. Jellyfin lists EchoBook under its devices as
   **EchoBook server**; you can sign it out from there at any time, which stops further imports
   until you sign in again.

   If you'd rather not give a password, paste a user's **access token** instead.
   Jellyfin's **API keys** (Dashboard > API Keys) don't work: they belong to no user, and
   progress belongs to a user.
4. Choose the **repo** to import into, then **Test** the connection.
5. **Preview** shows the Books libraries and what importing would do: which books are new, which
   are already in the repo, and which files each brings. Nothing is downloaded yet.
6. Pick the libraries to import (all of them if you pick none), and start the import.

Each book then goes through the same steps as an upload ([Uploading and reviewing
books](uploading-and-review.md)): EchoBook reads the files, combines what they say with
Jellyfin's metadata, and files the book, or puts it in **Review** when it isn't sure. Audiobooks
whose only metadata is in MP3 tags usually wait for review.

**To sign in again** (after changing your Jellyfin password, or signing EchoBook out in
Jellyfin), edit the connection and enter the password again. **Changing the address** always
asks for the password (or a token) again: credentials are only ever sent to the server they were
given for.

## Re-sync

Run the import again whenever you like. It looks only at books that are new or changed in
Jellyfin since the last run; an audiobook counts as changed when any of its files has. Books
already imported aren't downloaded again, and books that were already in the repo (from an
upload, or another import) are recognised rather than duplicated. **Full re-sync** looks at
every book again.

## Progress

With **Import progress** on (the default), each person's place comes across:

- **Audiobooks:** the listening position. For a multi-file audiobook, EchoBook works out the time
  into the whole book from the file last played. A book is **finished** when Jellyfin marks it
  played (every file, for a multi-file audiobook).
- **Ebooks and comics:** read or not, and the percentage.

The newest place wins. If you've read or listened further in EchoBook since, a re-sync doesn't
move you back; if you've listened further in Jellyfin, a re-sync brings you forward.

### Progress for other people

Signed in as an ordinary Jellyfin user, only that user's progress comes across, and it goes to
you. Signed in as a **Jellyfin administrator**, EchoBook can read everyone's progress: the
preview lists the Jellyfin users and suggests who they are in EchoBook (by name), and an EchoBook
administrator maps each one to an EchoBook account that can read the repo. Progress of unmapped
users is left out.

## For administrators: network rules

An import connects from the **EchoBook server** to the address given, under the same rules as
every other import:

- Only `http` and `https`, and only that exact host: EchoBook never follows a link or a redirect
  to another host, or to a subdomain.
- Addresses on the server itself (loopback), link-local and cloud metadata addresses are always
  refused. Private and LAN addresses are allowed, since Jellyfin usually runs beside EchoBook.
  Set `ECHOBOOK_IMPORT_ALLOW_PRIVATE=false` on the server to refuse them too.
- Every request and download has a time limit, and an import can be cancelled from the queue at
  any time.
- Access tokens are sealed with the server's secret key and never shown again, in the web client,
  the API or the logs.

## When something goes wrong

| What you see | What to do |
|---|---|
| **couldn't sign in to Jellyfin: ... refused the credentials (401)** when saving | Check the username and password by signing in to Jellyfin's own web page. Usernames are as Jellyfin shows them. |
| **Test** says the credentials were refused, after it worked before | The token was signed out in Jellyfin (Dashboard > Devices) or the password changed. Edit the connection and enter the password again. |
| An import fails with **does not allow this for these credentials (403)** | Turn on **Allow media downloading** for the Jellyfin user, then import again. |
| **Test** can't reach the server | Use an address the EchoBook server can reach (from inside Docker, `localhost` is the EchoBook container itself, and is refused). If it's a private address and the administrator set `ECHOBOOK_IMPORT_ALLOW_PRIVATE=false`, ask them. |
| No libraries in the preview | Only libraries whose content type is **Books** are read. Check the library's type in Jellyfin (Dashboard > Libraries). |
| An audiobook came in as many books | Its files have no album tag, or sit in different folders. Fix the tags or folders in Jellyfin and re-sync, or combine the books in EchoBook. |
| No progress came across | Check **Import progress** is on, and, when signed in as a Jellyfin administrator, that the Jellyfin user is mapped to an EchoBook account that can read the repo. |
