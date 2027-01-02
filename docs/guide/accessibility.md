# Accessibility

Accessibility is why EchoBook exists ([the Manifesto](../../MANIFESTO.md)): if your eyesight is
poor, if your hearing is poor, or if you move between devices, EchoBook should get you to your
books. This page is honest about what helps today and what is still to come. If something gets
in your way, please [open an issue](https://github.com/Sepiidae/echobook/issues): accessibility
problems are bugs.

## Available now

### For reading when print is hard to see

- **Text size** in the apps' EPUB reader: from 0.6x to 3x (**A−** / **A+**, or `Ctrl` + `+` and
  `Ctrl` + `−`). The text reflows, so there's no sideways scrolling.
- **Page colours** in the apps' reader: **Light**, **Dark** and **Sepia**. Body text in every one
  meets WCAG AAA contrast (at least 7:1), and the apps' own screens meet WCAG AA, checked by
  automated tests.
- **Dark mode:** the apps start dark and offer **Light** or **System** under Appearance. Since web
  0.4.0 the web client has a high-contrast dark theme by default, with text that meets WCAG AA
  and focus outlines that stay visible; choose **Light** or follow your system from the user
  menu, and the choice is saved.
- **The web reader** (since web 0.4.0 with server 0.5.0): light, sepia and dark pages, text size
  and font for EPUBs, and fit page or width for comics
  ([Reading and listening on the web](web-reading-and-listening.md)).
- **Comics:** fit the page or the width, or view at full size and scroll.
- **Listen instead:** any book that has audio can be played in the web client and the apps.

### For following along when audio is hard to hear

- **Read-along** in the apps: the sentence being spoken is highlighted and the pages turn with the
  narration, for EPUBs with built-in narration (EPUB 3 Media Overlays) or with an EchoBook
  alignment file. Tap any sentence to jump the audio there. Read-along is free, always.
- **Read-along in the web browser** (since web 0.4.0 with server 0.5.0): the passage being spoken
  is highlighted and the pages turn with it; tap text to jump the audio there.
- **Any book read aloud** (since server 0.6.0 and web 0.6.0): make an audiobook, with read-along
  timings, from an EPUB or PDF that never had one
  ([Making audiobooks with text-to-speech](audiobooks.md)).

### For listening

- **Speed** from 0.5x to 3x in the apps, with voices kept at their natural pitch, and a speed
  control in the web client's audio bar.
- **30-second skips**, chapter lists and previous/next chapter.
- **Sleep timer** in the apps (15, 30, 45 or 60 minutes) and in the web client (minutes, or the
  end of the chapter).
- On Android, background playback with lock-screen controls, which pauses for calls and when
  headphones are unplugged.

### For keyboard and screen-reader users

- **The web client** gives every icon-only button a label and tooltip, announces status and
  progress to screen readers, labels its lists and regions, shows status in words as well as
  colour, and lets you submit every form with `Enter`. The review list works from the keyboard
  ([shortcuts](uploading-and-review.md#keyboard-shortcuts)).
- **The desktop apps** expose their controls to screen readers through AccessKit (Windows
  Narrator, macOS VoiceOver, Linux Orca), with labels on icon-only buttons and covers.
- **Keyboard control** of the apps' reader, comics and player
  ([keys](apps.md#reading)), and of the web reader (arrow keys, Page Up and Page Down, Space),
  with labels on its controls for screen readers.
- **Big touch targets** in the apps' navigation, which moves to a bottom bar on narrow screens.

### For moving between devices

- The apps sync your place with Audiobookshelf, Kavita, Komga and Jellyfin, and keep progress
  made offline until they can send it.
- **Your place on every device** with the EchoBook server (since server 0.5.0): reading and
  listening progress, bookmarks and highlights are kept on the server. The web reader (since web
  0.4.0) and the apps use them.

## Planned

- Fonts, line spacing and margins in the apps' reader.
- Screen-reader support in the Android app (today AccessKit is on for desktop only), and iOS.
- A text-size setting for the whole app, not just the reader.
- PDF reading in the apps.
- Read-along for books without built-in timings, by lining up the audio with the text
  automatically ([echobook#12](https://github.com/Sepiidae/echobook/issues/12)).
- Scans to books: OCR of page images and scanned PDFs into real, reflowable ebooks
  ([echobook#36](https://github.com/Sepiidae/echobook/issues/36)).
