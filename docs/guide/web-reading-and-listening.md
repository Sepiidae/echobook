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

Reading and listening in the browser is available since web 0.4.0, with server 0.5.0 or newer.

## Reading

Select **Read** on a book's page. The reader opens:

- **EPUB**, one page at a time or scrolling, with light, sepia and dark pages, text size and font,
  a table of contents, search, and highlights;
- **PDF**;
- **comics** (CBZ): fit page, fit width or full size, two-page spreads, and right to left.

Use the arrow keys, Page Up and Page Down, or Space to move through a book, or swipe and tap the
sides of the page. The layout works on a phone. Each file also has a **Download** button on the
book's page, if you'd rather use another reader app, such as the [EchoBook apps](apps.md).

## Listening

If a book has audio, select **Listen** on its page. The audio bar, on the book page and in the
reader, plays a book made of many files as one timeline, with:

- a list of chapters: select one to jump to it;
- **speed**, and 30-second skips back and forward;
- a **sleep timer**, in minutes or at the end of the chapter;
- your browser's and system's media controls.

## Read-along

While the audio plays, the passage being spoken is highlighted and the pages turn with it. Tap
or click text to jump the audio there. Read-along uses the book's own EPUB 3 Media Overlays, or
the timings of an audiobook EchoBook made for it
([Making audiobooks with text-to-speech](audiobooks.md)).

## Your place on every device

- Your place is saved on the server as you read and listen, and the book opens where you left
  off.
- If another device got further, EchoBook asks whether to **continue from** that device's place
  or **stay here**.
- The **Continue** shelf on the home page brings you back to the books you're in the middle of.
  Since web 0.6.0 (with server 0.6.0 or newer), select the **X** on a book to hide it from
  Continue on every device; it comes back when you read or listen to it again.
- **Bookmarks and highlights**: add, list, jump to and delete them, in the reader and on the
  book's page.

## Known gaps

- Right-to-left page order in EPUBs, media and SVG images inside EPUBs, and highlights in PDFs
  aren't supported yet.
- In Safari, taps and keys inside the page may not reach the reader; the toolbar buttons and the
  audio bar still work.
