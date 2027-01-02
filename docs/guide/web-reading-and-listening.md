# Reading and listening on the web

## Finding books

Your repos are listed on the home page under **Your libraries**. In a library you can:

- search titles and people;
- filter by author, series and format, and sort by title, author, series, date added or
  publication date;
- switch between a grid of covers and a list;
- browse by **Authors** (filtered by role, such as narrator) and **Series**.

A book's page shows its cover, people, series, publisher, language, length, identifiers,
subjects and description, with a **Download** button for each file.

## Listening

If a book has audio, its page has a **Listen** section with a player:

- play and seek anywhere in the track;
- **Back 30 seconds** and **Forward 30 seconds**;
- **Speed** from 0.75x to 2x;
- a list of tracks and chapters: select one to jump to it.

The web player doesn't remember your place yet; see below.

## Reading

Today the web client's **Open** button downloads the ebook, so you can read it in the reader app
of your choice, including the [EchoBook apps](apps.md).

## Coming soon: read and listen in the browser

A full reader and player for the web is in review
([echobook-web#35](https://github.com/Sepiidae/echobook-web/pull/35), with the server side in
[echobook-server#76](https://github.com/Sepiidae/echobook-server/pull/76)). It adds:

- **Reading** EPUB (paged or scrolling), PDF and comics (fit page or width, two-page spreads,
  right to left), with light, sepia and dark pages, text size and font, a table of contents,
  search, and highlights;
- **Listening** with an audio bar that plays multi-file books as one timeline, with chapters,
  speed, 30-second skips, a sleep timer (minutes or end of chapter) and your system's media
  controls;
- **Read-along:** while the audio plays, the passage being spoken is highlighted and the pages
  turn with it. Tap text to jump the audio there. It uses the book's own EPUB 3 Media Overlays,
  or the timings from an audiobook EchoBook generated;
- **Your place on every device:** progress is saved as you go. If another device is further
  ahead, EchoBook asks whether to continue from there. A **Continue** shelf brings you back;
- **Bookmarks and highlights**, in the reader and on the book page;
- keyboard, swipe and tap controls, and a layout that works on a phone.

A darker Material 3 look with a light option, home shelves and a search page is also in review
([echobook-web#36](https://github.com/Sepiidae/echobook-web/pull/36)).
