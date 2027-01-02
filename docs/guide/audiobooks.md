# Making audiobooks with text-to-speech

EchoBook can read an ebook aloud and add the result to the book as an audiobook: an M4B file with
chapters, plus the timings that read-along needs. It uses a text-to-speech service that speaks the
OpenAI speech API. That can be a hosted service you pay for, or one you run yourself for free.
Available since server 0.6.0 and web 0.6.0.

- **Readers and listeners:** [Create an audiobook](#create-an-audiobook) and
  [Choose your voice](#choose-your-voice).
- **Administrators:** [Set up text-to-speech providers](#set-up-text-to-speech-providers-administrators).

## Create an audiobook

You need permission to add files to the book's library (write or manage), and the book needs an
EPUB or a PDF. An administrator has to have set up at least one provider.

1. Open the book and select **Create audiobook**.
2. **Read from:** if the book has more than one EPUB or PDF, choose which one to read.
3. **Voice:** choose the provider, the voice and the speed (0.25 to 4), and whether chapter
   titles are read aloud. **Play sample** lets you hear the voice first.
4. **Chapters:** EchoBook finds the chapters from the table of contents (or the PDF's outline, or
   the headings). Front and back matter and empty chapters start unticked.
   - Untick the chapters that shouldn't be read aloud (contents pages, indexes, notes).
   - Fix a title as it should be spoken (it is also the chapter's name in the audiobook).
   - Open **Preview** to see how a chapter begins.
   - **All** and **None** tick or untick every chapter.
5. **Estimate:** updates as you change things. It shows roughly how long the audiobook will be,
   how big the file will be, how many characters will be sent (what providers charge for), the
   cost if the administrator entered a price, and whether it fits in the library's storage.
6. Select **Generate audiobook**. You can leave the page: the work runs on the server.

While it runs, the page shows how many characters have been spoken, the chapter being spoken and
the time left, with a link to the job. The **Jobs** page shows it too, where you can **pause**,
**resume** or **cancel** it. A paused or interrupted job carries on from the last finished
chapter.

When it's done the book has a new M4B file and **Listen** works. Read-along follows a little
later, once the text has been matched to the audio (a second job, linked from the page).

### If it doesn't start

| Message | What to do |
|---|---|
| An audiobook is already being made for this book | Only one runs per book. Follow it on the Jobs page, or cancel it there and start again. |
| This audiobook won't fit in the space left | Leave out some chapters, or ask an administrator for more space (Admin → Storage). |
| You've heard enough samples for now | Samples are limited per person per hour. Wait for the time shown. |
| The text-to-speech provider didn't answer | Try again later, or tell an administrator: the provider may be down or its key may have run out. |
| No text-to-speech provider is set up yet | An administrator has to add one (see below). |

## Choose your voice

**My account → Voice for audiobooks** sets the provider, voice, speed and "read chapter titles"
that new audiobooks start with. You can still choose differently for each book.

## Set up text-to-speech providers (administrators)

Open **Settings (the gear) → Text-to-speech**. Every enabled provider can be used by everyone who
can make audiobooks.

### What you need

- A service that speaks the OpenAI speech API (`POST /v1/audio/speech`). For example:
  - a hosted service with an OpenAI-compatible API (it charges per character);
  - **Kokoro** (for example the Kokoro-FastAPI server) on your own machine, with a GPU or even a
    CPU: free, and good quality;
  - **openedai-speech**, which serves Piper and XTTS voices behind the same API.
- **ffmpeg and ffprobe** on the EchoBook server (they build the M4B). The official container
  images include them; for other installs, install them from your package manager or set
  `ECHOBOOK_FFMPEG_PATH` and `ECHOBOOK_FFPROBE_PATH`.

### Add a provider

Select **Add provider** and fill in:

| Field | What it is |
|---|---|
| Name | What people see when they choose a voice. |
| Address | The API's address **including the version**, e.g. `https://speech.example/v1` or `http://kokoro.example:8880/v1`. |
| Model | The model name the service expects, e.g. `tts-1` or `kokoro`. |
| Voices | The voice names, separated by commas. **Check connection** can fill them in. |
| Default voice | Used when nobody has chosen one. |
| API key | If the service needs one. Stored sealed on the server; it is never shown again. The form only says whether a key is set, and lets you replace or clear it. |
| Price per million characters | Optional: only used to show an estimated cost, in your currency. |
| Longest request | The most characters sent in one request (the service's own limit; 4096 for OpenAI). |
| Requests at a time | How many requests one audiobook sends at once. Lower it if the service rate-limits you. |
| Enabled | Off hides the provider from everyone, without deleting it. |

Then select **Check connection**. EchoBook asks the service for its voices and speaks a short test
phrase. It shows whether that worked (any error is shown with the API key removed) and the voices
it found: **Use these voices** saves them. **Play sample** lets you hear the default voice.

### Cost

Providers charge by the characters sent. The estimate shows the number of characters (exact) and,
if you entered a price, the cost. A typical novel is 400,000 to 1,000,000 characters. Self-hosted
services cost nothing but electricity.

### Limits

- **Samples:** each person can ask for 20 new voice samples an hour (samples already heard don't
  count), because they may cost money. Change it with `ECHOBOOK_TTS_SAMPLES_PER_HOUR`.
- **Audiobooks at once:** one per book. To limit how many run across the whole server, set
  `ECHOBOOK_JOB_LIMITS='{"audiobook": 1}'`.
- **Storage:** the audiobook counts against the library's storage quota; a book that won't fit is
  refused before anything is spoken.
- **Scratch space:** work in progress is kept in `ECHOBOOK_TTS_WORK_DIR` (by default the `tts`
  folder in the data directory), so a job can resume. Keep it on a persistent disk.

Deleting a provider makes audiobooks still being made with it fail, with a message.
