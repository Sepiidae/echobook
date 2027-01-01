# 5. Read-along through a per-work sync map

Date: 2027-01-01 · Status: accepted

## Context
Page turns should follow the audio "as best we can". Sources vary: some EPUBs have Media Overlays,
generated audiobooks know their timings exactly, most human-narrated audiobooks have only chapters,
and PDFs and comics have pages rather than flowing text.

## Decision
One format for all of them: a **sync map** per work, a sorted list of anchors linking an audio
position `(asset, track, ms)` to a text position (`href` + character offset for reflowable text,
`page` for PDFs and comics), plus `source` and `confidence`. Clients interpolate between anchors
in both directions (audio → page to turn, page → where to start playing).

Sources in order of preference: EPUB 3 Media Overlays → generated audio (exact segment timings) →
forced alignment (speech-to-text with word timestamps, fuzzy-matched to the ebook text; an optional
queue job) → chapter alignment with linear interpolation. Stored in the database and as `sync.json`
beside `metadata.opf`. Users can nudge anchors in the web client.

## Consequences
- Read-along works for every ebook + audio pair, at varying precision. The UI says how precise it is.
- Forced alignment needs CPU (or GPU) and a speech model (faster-whisper / Whisper, MIT). It stays
  optional and admin-enabled.
- Comics have no text to align, so they only get anchors the user places.
