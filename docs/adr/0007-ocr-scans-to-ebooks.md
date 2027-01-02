# 7. Scans to ebooks with an external OCR program

Date: 2027-01-01 · Status: accepted (Refs #36)

## Context
The manifesto promises to turn scans (PNG, TIFF, scanned PDFs) into real, reflowable ebooks.
That needs OCR, page clean-up, chapter detection and EPUB building. Server code is licensed
permissively, so a GPL OCR engine must not be linked into it.

## Decision
A new **scan import** pipeline in the server, run as a resumable queue job (§2.13 of the plan):

- **Input:** images (PNG, TIFF, JPEG), scanned PDFs, a zip, or a folder. Pages are sorted by file
  name, ascending, unless the user reorders them. Metadata is then looked up like any normal import.
- **OCR engine:** run as an **external program** (default Tesseract, Apache-2.0, called as a
  subprocess; others such as OCRmyPDF or PaddleOCR can be plugged in through the same interface).
  Nothing GPL is linked into the server.
- **Page analysis:** blank-page and duplicate-page detection (image hashes plus text similarity).
- **Chapter detection:** an admin-configured **decision model** (any OpenAI-compatible endpoint)
  decides, per page, whether a new chapter starts; a second **LLM** call names it. A chapter name
  is a free string: not every book has numbers.
- **Output:** a reflowable EPUB with chapters, plus extracted images (cover, chapter art) and a
  **PDF of all page photos**, compressed to a sane size, stored with every generated EPUB. The
  EPUB goes through normal review and organise, so it can be read, read aloud (TTS) and read along.

## Consequences
- Admins install the OCR program (the container image ships it) and configure the models; with no
  model configured, chapters fall back to heading and "Chapter N" patterns.
- OCR is CPU-heavy, so it is limited by the job queue's concurrency settings.
- Page text comes from OCR, so the review screen flags low-confidence pages.
