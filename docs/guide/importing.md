# Importing from another library server

> **Coming soon**: the web client's Import page is in review
> ([Sepiidae/echobook-web#9](https://github.com/Sepiidae/echobook-web/issues/9)). The server side
> is done. This page describes the Import page as it will ship.

Already keep your books in Audiobookshelf, Calibre, Kavita, Komga, BookLore or Storyteller? The
web client's **Import** page copies them into an EchoBook library, with their metadata, covers
and, where the source has it, your reading and listening progress.

- The source is only **read**, never changed. You can keep using it.
- Imported books go through **Review**, like uploads, unless the library approves new books
  automatically.
- Run the import again later and only what changed on the source comes over.

Importing from Jellyfin is coming soon, with its own page
([Sepiidae/echobook#47](https://github.com/Sepiidae/echobook/issues/47)).

## What you need

- A library (repo) that you **manage** in EchoBook. The books go there. See
  [Users, storage and repos](users-storage-repos.md).
- The source's address as the **EchoBook server** sees it (not only as your browser sees it), for
  example `http://books.home.arpa:13378`.
- Credentials for the source (see the table below). To bring over **everyone's** progress from
  Audiobookshelf or Komga, use an administrator's credentials there.

## What each source brings over

| Source | Sign in with | Books | Reading progress |
|---|---|---|---|
| Audiobookshelf | An API token (Settings → Users → your user → API token) | Audiobooks and ebooks, with chapters, series, narrators and covers. Podcast libraries are listed but skipped. | Each user's listening and reading position. With an administrator's token, every user's, for the users you match. |
| Calibre content server | A username and password, if the server asks for one | Every format of each book, with custom columns, identifiers and covers. | The signed-in user's positions from Calibre's web viewer. |
| Calibre library folder | Nothing: a folder on the EchoBook server (administrators only) | Every format on disk, read straight from `metadata.db`. Calibre's files are never changed. | Positions saved by Calibre's viewer and content server. |
| Kavita | An auth key (your user settings in Kavita) | Each chapter or volume file, with its series. | The key's user only: Kavita has no way to read other users' progress. |
| Komga | An API key, or a username (email) and password | Comics, manga and ebooks, with series and read lists. | The signed-in user's. Komga has no bookmarks. |
| BookLore | A username and password (or an access token) | Books with their formats, series, authors and shelves. Needs BookLore's download permission. | The signed-in user's. |
| Storyteller | An API token, or a username and password | Ebooks, audiobooks and aligned read-along books (they become read-along in EchoBook). | The signed-in user's. |

Progress comes over into your own reading progress in EchoBook, and the **newest position
wins**: if you read further here after the import, the next import doesn't move you back.

## Import, step by step

Select **Import** in the menu, then **New import**. Each step has a short explanation and a link
back to this page.

1. **Source**: choose the kind of server. *Calibre library folder* is shown to administrators only.
2. **Where**: the address (or, for a folder, its path on the EchoBook server) and a name for the
   connection. The address must start with `http://` or `https://`, and has no user name,
   password, `?` or `#` in it.
3. **Sign-in**: only the fields that source takes are shown. What you type is sent once, stored
   encrypted on the EchoBook server, and **never shown again**, not even to you: afterwards you
   see only a "saved" badge.
4. **Library**: the EchoBook library to import into. Only libraries you manage are listed. The
   page says whether that library approves new books automatically.
5. **Test**: **Save and test the connection** signs in to the source. You see the server's name,
   version and the account used, or the reason it failed (wrong address, refused credentials,
   and so on). Nothing is imported yet.
6. **Preview**: what an import would do, without doing it.
   - **Libraries on the source**: untick the ones to leave out. With all of them ticked, libraries
     added to the source later are imported too.
   - **Reading progress**: match each of the source's users to an EchoBook user. EchoBook suggests
     the person with the same username or email. Administrators can match anyone who can read the
     library; other people can match only themselves. Users left unmatched bring no progress.
   - **What would happen** to the first books: *New* (will be imported), *Changed* (imported
     again), *Unchanged* or *Already here* (skipped), *Waiting* (in Review from an earlier
     import), *Rejected* or *Removed* (not imported again), *No files* (nothing to import).

   Select **Apply the choices and refresh** to see the preview with your choices.
7. **Start**: choose how imported books are reviewed:
   - **Follow the library's rule**: books skip Review if the library approves new books
     automatically, and wait in Review otherwise;
   - **Always review**: every imported book waits in Review, whatever the library's rule.

   Leave **Import reading and listening progress** on to bring progress over. Then **Start
   import**, or **Save without starting**.

The import runs in the background. Its progress shows on the connection's card and on the
**Jobs** page, and you can leave the page while it runs.

## After the import

The **Import** page lists your connections. For each one you see when it last synced, the last
error if there was one, the saved credentials (as badges) and the progress of a running import.

- **Sync now** brings in what changed on the source since the last import.
- **Full re-sync** looks at every book again. Books already imported are not imported twice.
- **Edit** opens the steps again. If you change the address, the saved credentials are removed
  (they belong to the old address), so you are asked to enter them again. Moving the connection to
  another library starts its import records afresh.
- **Delete** forgets the connection. The books it imported stay in the library.
- **Records** (open the connection) lists what became of each of the source's books: *Queued or
  in Review*, *Imported*, *Already here*, *Rejected* or *Failed*, with the reason. Filter by status,
  open an imported book, or open its review item.

Only one import per connection runs at a time: Sync now, Full re-sync and Delete wait until the
running one finishes (or cancel it on the Jobs page).

## For administrators

### Folder imports (`ECHOBOOK_IMPORT_ROOTS`)

A Calibre library folder is read straight from the EchoBook server's disk. Only administrators can
make such a connection, and only for folders inside the ones you allow, as a JSON list:

```sh
ECHOBOOK_IMPORT_ROOTS='["/srv/calibre"]'
```

Left empty (the default), folder imports are off. The folder is checked when the connection is
saved and each time it is opened; paths that lead outside it (`..`, absolute paths, symbolic links
out) are refused. The library is opened read-only, so Calibre can keep using it. In Kubernetes or
Docker, mount the library into the server's container (read-only is fine) and list the mount path.

### Which addresses imports may reach (`ECHOBOOK_IMPORT_ALLOW_PRIVATE`)

Import connections make the EchoBook server fetch from an address a user typed, so it is careful:

- it **never** connects to the server itself or nearby system addresses: loopback (`127.0.0.1`,
  `::1`, `localhost`), link-local (including cloud metadata addresses), "this network",
  multicast or broadcast, also when they are reached through IPv4-mapped or NAT64 IPv6 addresses;
- the name is resolved and checked when connecting, and the connection goes to the checked
  address, so DNS can't be used to slip past the check;
- every request, redirect and file link stays on exactly the configured host;
- credentials go only to the server they were entered for, and never appear in logs or errors;
- responses are size-capped, and slow requests and downloads are cut off.

Private and LAN addresses (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `100.64.0.0/10`,
IPv6 ULA `fc00::/7`) **are** allowed by default, because the servers people import from usually run
beside EchoBook. To refuse them, set:

```sh
ECHOBOOK_IMPORT_ALLOW_PRIVATE=false
```

If the source runs on the same machine as EchoBook, use the machine's LAN address or a container
network name, not `localhost`.

### Permissions

Anyone who manages a library can import into it. Connections are private to the person who made
them; administrators don't see other people's connections. Imported books count toward the
library's storage like uploads, and stay within the same upload size limits.

## When something goes wrong

| What you see | What to do |
|---|---|
| "The source couldn't be reached" on the preview | Check the address works **from the EchoBook server**, and that the source is running. Then **Try again**. |
| The test says the credentials were refused (401 or 403) | Make a new token or key on the source, **Edit** the connection and enter it. |
| The address is refused as not allowed (loopback, link-local or private) | Use an address the rules above allow, or ask your administrator. |
| "only administrators" for a folder | Folder imports are for administrators, inside `ECHOBOOK_IMPORT_ROOTS`. |
| "isn't inside" an allowed folder | Ask your administrator to add the folder to `ECHOBOOK_IMPORT_ROOTS`. |
| "can't read the repo" when matching a user | Share the library with that person first (at least read), or leave them unmatched. |
| "An import from this connection is already running" | Wait for it, or cancel it on the **Jobs** page. |
| Books are missing after the import | Open **Records** and filter by *Failed* or *Rejected*; books waiting for you are on **Review**. |
| No progress came over | Check the users were matched on the preview, and that **Import reading and listening progress** is on. Kavita, Komga, BookLore, Storyteller and Calibre only share the signed-in account's progress. |

## Accessibility

Every step of the Import page works with the keyboard and a screen reader: the sources are
buttons, the current step is announced, statuses are written in words (not only colours), and the
live import progress is announced as it changes.
