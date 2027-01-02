# The desktop and Android apps

The EchoBook apps are a reader, an audiobook player and read-along in one, for Windows, macOS,
Linux and Android. **You don't need the EchoBook server to use them.** They connect to the library
server you already run, and they open files on your device.

## Getting the apps

The apps haven't had a first release yet, so there are no installers. Until then:

- **Android:** each change to the apps builds a test APK. Open a recent successful
  [CI run](https://github.com/Sepiidae/echobook-clients/actions/workflows/ci.yml?query=branch%3Amain),
  download the `echobook-android-debug-apk` artifact (you must be signed in to GitHub), unzip it,
  and install the APK (allow installing from unknown sources). Android 8.0 or newer.
- **Windows, macOS and Linux:** build from source with Rust:
  `cargo run --release -p echobook-desktop` in a checkout of
  [echobook-clients](https://github.com/Sepiidae/echobook-clients#build). On macOS,
  `packaging/macos/bundle.sh` makes an `EchoBook.app`.

Installers (MSI, dmg, deb, rpm) with automatic updates, a signed Android release and iOS are
planned.

## Opening your own files

Choose **Open a file…** (`Ctrl`+`O` on desktop) to open an EPUB, a CBZ comic or an audiobook
(MP3, M4B/M4A, FLAC, Ogg Vorbis, Opus). On Android this uses the system file picker, and the app
keeps a copy so the book reopens later. Opened books are listed under **Recent**.

PDFs can't be opened in the apps yet.

## Connecting to a library server

1. Choose **Add a server** (in Settings → Account, or on first start you're asked straight away).
2. Under **Server type**, keep **Detect automatically** or choose the type.
3. Enter the **Server address**, the same one you use in a browser, for example
   `https://books.example.com` (or the catalog's address, such as `https://books.example.com/opds`,
   for OPDS). An `http://` address works but shows a warning that it isn't encrypted.
4. Sign in. Some servers let you use an **API key** instead of a password.

You can add several servers and accounts and **Switch** between them. Passwords are never stored:
the apps keep only a sign-in token, in your system's secure store (Keychain, Credential Manager,
Secret Service or the Android Keystore).

### What each server can do

| Server | Sign in with | What works | Progress syncs |
|---|---|---|---|
| **Audiobookshelf** 2.26 or newer | Password, or an API key (Settings → API Keys in Audiobookshelf) | Libraries, books, authors, series, collections, search, read, listen, bookmarks | Reading and listening, both ways |
| **Kavita** | Password or API key (Kavita's user settings) | Libraries, series, collections, search, read | Reading |
| **Komga** 1.x | Email and password, or an API key (Komga 1.13+, Account Settings → API Keys) | Libraries, series, read lists, authors, search, read (not CBR/CB7) | Reading |
| **Jellyfin** 10.8 or newer | Username and password | Books libraries: ebooks and audiobooks, search | Listening |
| **Calibre** (calibre's own content server) | None, or the server's username and password | Libraries, books, authors, series, search, read EPUB and CBZ | No, kept on the device |
| **OPDS catalog**, 1.2 or 2.0 (calibre-web, BookLore, Project Gutenberg, Standard Ebooks and more) | None, or a username and password | Sections, books, search, read, listen | No, kept on the device |
| **EchoBook** | Username or email and password, with two-factor codes | Libraries, books, authors, series, search, read, listen, download, bookmarks, your signed-in devices | Once the server supports it (see below) |

- For **calibre-web**, choose **OPDS catalog** and use its `/opds` address.
- For **Jellyfin** ebooks, your Jellyfin user needs **Allow media downloading**.
- Nothing in your library server is ever changed, except your progress and bookmarks.

**With an EchoBook server**, **Home** shows "Continue listening", "Continue reading" and
"Recently added" shelves across your libraries. Each library has cover grids of books, authors
and series, and search. A book's page has **Listen**, **Read** and **⬇ Download**, its chapters
and bookmarks, and how far you've got. Progress and bookmarks sync with the EchoBook server as
soon as it supports them
([echobook-server#76](https://github.com/Sepiidae/echobook-server/pull/76), coming soon); until
then the apps keep them on the device and nothing is lost.

## Reading

- **EPUB:** one chapter at a time. Choose **Light**, **Dark** or **Sepia** pages and make the text
  smaller or larger (**A−** / **A+**, from 0.6x to 3x). Open **Contents** to jump to a chapter.
- **Comics:** **Fit page**, **Fit width** or **Original size**, **Two pages** side by side, and
  right-to-left reading for manga that says so. On a phone, tap or swipe the sides to turn pages.

| Key (desktop) | Does |
|---|---|
| ← / → | Previous or next chapter (EPUB) or page (comics) |
| Page Up / Page Down / Space | Scroll (EPUB) or turn pages (comics) |
| `Ctrl` + `+` / `Ctrl` + `−` | Larger or smaller text |
| `T` | Table of contents |
| `F` / `S` | Comics: change the fit / two pages |
| `Esc` | Close the book |

## Listening

- Play and pause, 30-second skips, previous and next chapter, and a **Chapters** list.
- **Speed** from 0.5x to 3x, with voices kept at their natural pitch. **1×** returns to normal.
- **Sleep timer:** 15, 30, 45 or 60 minutes.
- On Android, listening carries on in the background with a notification and lock-screen
  controls. It pauses for phone calls and when headphones are unplugged, and lowers the volume
  under navigation prompts.
- Audiobooks from a server are downloaded track by track in listening order, and play starts as
  soon as the first track you need is in.

Keys: `Space` play or pause, ← / → skip 30 seconds, `Shift` + ← / → chapters, `[` / `]` speed.

## Read-along

When an EPUB has narration built in (EPUB 3 Media Overlays), select the headphones button in the
reader to **listen along**. The sentence being read is highlighted, and with **Follow the
narration** on, the pages turn and scroll with it. Tap a sentence to jump the audio there; `P`
plays and pauses.

You can also open an EPUB together with its audio and an `alignment.json` file from EchoBook's
generated narration. Without an alignment file the audio plays without following the text.

Read-along is free, always.

## Offline

- Select **⬇ Download** on a book's page to keep it on the device. Downloaded books are listed
  under **Downloads**, where you can open or remove them.
- Books and audiobooks from a server are also kept on the device once you've opened them, and
  play again without a network.
- Reading and listening progress made offline is kept in a queue and sent when you're back
  online. If two devices disagree, the latest update wins.

## Supporting EchoBook

Everything you need to read, listen and read along is free. A few extras (downloading a whole
series, the "end of chapter" sleep timer, and later ones such as themes and stats) are for
[GitHub Sponsors](https://github.com/sponsors/Sepiidae). See **Settings → Supporter**.
