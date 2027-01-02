# The EchoBook Manifesto

**Get people to their books, in the best way possible, whether they read them, hear them, or both.**

## What we care about

A book is a story, an argument or a memory. Paper, an EPUB, a PDF, a scan and an audiobook are
only ways of carrying it. People come to books with different eyes, ears, devices and days.
Some read at a desk and listen on the drive home. Some can't see small print. Some can't hear
narration. Some want both at once, with the words lighting up as they are spoken.

EchoBook exists for three things:

1. **A great reading experience.**
2. **A great listening experience.**
3. **The two together**, so the page and the voice follow each other.

We work on everything else only because it serves those three.

## Accessibility is the point

- **If your eyesight is poor, we've got you.** You can change the text size, fonts, spacing and
  themes, including dark ones. Any book can be read aloud: from its own audiobook, or from a voice
  generated for a book that never had one.
- **If your hearing is poor, we've got you.** Every audiobook can sit beside its text, with the
  sentence being spoken highlighted and the pages turning in time, so nothing is lost.
- **If you move between devices, we've got you.** Stop reading on the web, keep listening on
  Android, and pick up again on Windows or a Mac, at the place you left off.

Accessibility isn't a setting we bolt on at the end. It is why the project exists.

## Why we wrote a server

The syncing of text and audio on the market today has let us down. Matching an ebook to its
audiobook is locked to one store, it works for only some titles, and it often loses its place.
Machine-narrated "virtual voice" editions are sold as finished products when they should be a
choice the listener makes.

We wanted something better, and we wanted it to work with books you actually own. If you buy an
open-standard, DRM-free book, or you slice, scan and digitise your own collection, EchoBook should
let you read it, listen to it, and read along with it. You shouldn't need anyone's permission and
you shouldn't be tied to anyone's storefront.

So we built the EchoBook server. It:

- organises your library as repo / author / series / book;
- extracts and lets you review metadata and covers;
- builds read-along maps that tie each sentence to its moment in the audio;
- generates audiobooks, with chapters, from ebooks and PDFs using the text-to-speech provider you
  choose;
- keeps your progress, bookmarks and highlights in step on every device;
- backs up your library and restores it, and moves between SQLite, PostgreSQL and MariaDB;
- shares with the people you choose, and over DLNA and OPDS on your own network when you turn it
  on.

It runs on your own hardware. Your books and your reading history stay yours.

## We don't care where your books come from

We believe the reader matters more than the shelf, so EchoBook connects to the libraries people
already have:

- **Library servers:** Audiobookshelf, Jellyfin, Kavita, Komga, Calibre and Calibre-Web (through
  OPDS), BookLore, Storyteller, and any OPDS catalog.
- **Public-domain collections:** Project Gutenberg, Standard Ebooks, Feedbooks, ManyBooks and
  LibriVox.
- **Your own files:** EPUB, PDF, comics, and audiobooks in MP3, M4B and other common
  formats.

If a commercial store made it possible, lawfully and without breaking its protections, we would
support that too. EchoBook does not remove DRM and never will. We would simply rather meet you
where your books are than make you move them.

**If you don't want to use our server, that's fine.** The web, desktop and mobile apps are built to
be good readers and listeners for the server you already run. Our server is one choice among
several, never a condition.

## Archiving, access and library rights

Libraries have always been about preserving knowledge and making it reachable. Making accessible
copies, archiving what you own, and reading in the format your body needs are long traditions.
In many places the law protects them as fair use, fair dealing, or accessibility and library
exceptions. EchoBook is a tool for those purposes. It is not a tool for piracy. Use it with the
books you have the right to use.

## Where we're going

- **Scans to books.** Upload page images (PNG, TIFF) or scanned PDFs. EchoBook will run OCR,
  detect duplicate and blank pages, find the chapters, and build a real, reflowable ebook, ready
  to read, to have read aloud, or both.
- **Bringing your books together.** The apps themselves will be able to import, run
  text-to-speech and OCR, and push the results to whichever server you use: EchoBook,
  Audiobookshelf, Jellyfin, or cloud storage.
- **More ways in.** More servers, more formats and more devices, iOS among them.

Why? Because it was never about our server, our app or our format.

**It's about getting you to your content, in the best way possible.**

## Our principles

- **Readers and listeners come first.** When in doubt, do what makes reading or listening better.
- **Accessible by design.** Features must work for people with low vision, hearing loss, and
  motor or cognitive differences.
- **Open standards.** EPUB, OPDS, Media Overlays, M4B and plain files. No lock-in, in either
  direction.
- **Yours to keep.** Self-hosted, with your data exportable and backed up. No tracking.
- **Free and open.** MIT licensed and built on permissive open-source software. Supporters help
  fund the work; they never buy control of your library.
- **Respect for creators and the law.** No DRM circumvention, and support for every lawful way
  people own, borrow and preserve books.
