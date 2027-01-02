# Uploading and reviewing books

You add books in the web client. EchoBook reads each upload, works out the title, people, series
and cover, and puts it in a **review** list. Once you approve it, the book is filed in its repo.

## What you can upload

| Kind | Formats |
|---|---|
| Ebooks | EPUB, PDF, MOBI |
| Comics | CBZ, CBR, CB7 |
| Audiobooks | M4B, M4A, MP3, FLAC, Ogg, Opus |

Formats are recognised by their content, not just the file name. A zip of audio files is unpacked
into its tracks. An audiobook in many files (one per chapter, or "CD 1", "CD 2" folders) becomes
one book.

## Upload

1. Select **Upload** in the menu and choose the **Repository**.
2. Drop files or whole folders on the page, or use **Choose files** or **Choose a folder**.
3. Check the list before sending. EchoBook groups files into books by the folder they sit in:
   - folders such as "CD 1", "Disc 2" or "Part 3" are merged into their parent;
   - a folder holding several ebooks becomes one book per ebook;
   - hidden, system and empty files are listed under **Left out**.

   You can tick books and **Combine selected**, split a book into one per file, rename a book, or
   remove single files.
4. Select **Upload**. Each file shows its own progress.

Uploads are sent in chunks and can be resumed. If the connection drops, EchoBook retries on its
own. If you close the page, the upload appears under **Unfinished uploads**: select **Resume**
and choose the same files again, or **Discard**. An unfinished upload is discarded after 24 hours with no progress.

## Review quickly

Select **Review** in the menu. The badge shows how many uploads are waiting.

- **Order** the list by oldest or newest, lowest or highest confidence, or file name, and filter by
  **Repository**.
- Each row has a checkbox, an approve button and an edit button that opens an editor in place.
- **Select high confidence without duplicates** picks the uploads EchoBook is surest about. Then
  select **Approve N**, or **Reject N**, and confirm. Rejected uploads are deleted from the server.
- Bulk approve leaves out possible duplicates unless you tick **Also approve the N that may be
  duplicates**.

### Keyboard shortcuts

| Key | Does |
|---|---|
| `j` or ↓ | Next row |
| `k` or ↑ | Previous row |
| `x` | Select or deselect the row |
| `a` | Approve the row and move on |
| `e` | Open or close the editor |
| `Shift` + `A` | Approve the selected rows (asks first) |
| `Esc` | Cancel the confirmation |

Shortcuts are ignored while you are typing in a field.

## Review one book in detail

Open an upload to see:

- its cover and a **confidence** rating (High, Medium or Low);
- a warning if it **may already be in the library** (the same file, the same ISBN, or the same
  title and author);
- **What the server found**: each field, its value, and where it came from;
- the **Proposed metadata** form: title, subtitle, people (authors, narrators, editors,
  illustrators, translators, in order), series and number, language, publisher, date,
  identifiers (ISBN, ASIN and others), subjects and description.

Then **Approve**, **Save changes**, **Reject**, or **Add to an existing book**. Use the last one
to put an audiobook with the ebook you already have (or the other way round), so the two are one
book you can read and listen to.

## After approval

The book is moved into the repo's folder layout with a `metadata.opf` file and its cover beside
it. You can watch this, and every other background task, under **Jobs**, with live progress and
**Pause**, **Resume**, **Retry** and **Cancel**.

To change a book later, open it in the library and select **Edit**. Switch on **Move the files if
the folder changes** if the new title or series should move its folder. **Delete** removes its
files from storage for good.

## Coming soon

- **Audiobooks made from ebooks:** turn an EPUB or PDF into an M4B audiobook with chapters, using
  a text-to-speech service you choose
  ([echobook-server#80](https://github.com/Sepiidae/echobook-server/pull/80)).
- **Ebooks from scans (OCR):** upload page images, a zip, a folder or a scanned PDF and get a
  reflowable EPUB with chapters, plus a compressed PDF of the page photos
  ([echobook#36](https://github.com/Sepiidae/echobook/issues/36)).
- **Imports** from Audiobookshelf, Calibre, Kavita, Komga, BookLore and Storyteller
  ([echobook-server#82](https://github.com/Sepiidae/echobook-server/pull/82)).
- **A Discover page for public-domain catalogs.** The server can already search Project
  Gutenberg, Standard Ebooks and LibriVox and add a book straight to a repo, with the catalog's
  metadata and attribution (through its API, `/api/v1/catalogs`). The web page for it is in
  progress.

Next: [reading and listening on the web](web-reading-and-listening.md).
