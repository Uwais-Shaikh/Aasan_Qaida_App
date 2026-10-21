# Prompt for Antigravity — "Aasan Qurani Qaida" Android TV app

Copy everything below the line into Antigravity (open the folder `C:\Projects\qaida-tv` as the workspace first).

---

## Role and goal

You are building a complete, offline, kid-friendly **Android TV app** for the book **"Aasan Qurani Qaida"** (Idara Islahul Muslimeen, Ahmedabad). Children learn to read Quranic Arabic: every letter (harf) and every word (lafz) on every page must be tappable/selectable and play the Qari's recorded audio. In **Hijje** mode the audio spells the word step by step ("kaaf zabar ka, te zabar ta, be zabar ba = kataba") and **each letter of the word must highlight in sync with the audio**. The whole page can be played in sequence, with loop options.

Work in phases (listed at the end). After every phase, build, run, and verify before moving on. Do not skip the verification steps.

## Workspace and existing material (read these first)

| Path | What it is |
|---|---|
| `C:\Users\admin\Downloads\Qaeda Inner Pages.pdf` | The book. 80 PDF pages, all scanned images (no text layer). **Book page N = PDF page N+5.** PDF pages 1–5 are cover, preface and table of contents (Fehrist). Lesson pages are book pages 1–75. |
| `design/qaida-tv-design.html` | **The approved UI design.** Open it in a browser. Follow the colours, sizes, layout and states exactly. |
| `recordings/SABAQ NO-<a>-<b>.mp3` | The Qari's recordings. One MP3 per lesson number (e.g. `SABAQ NO-3-1.mp3` = Sabaq 3/1). Each file is a **whole page/lesson read in book order**, not separate clips. Only these exist now: 1-1, 1-2, 1-3, 3-1, 3-2, 3-3. More will be added later with the same naming. |
| `content/qaida.txt` | Started transcription (book pages 1, 2, 3, 11, 12 only) in a small text format. Syntax is documented at the top of `tools/build_content.py`. |
| `tools/build_content.py` | Parses `content/qaida.txt` → `web/data/content.js` and `content/tracks.json` (item order per recording). |
| `tools/split_audio.py` | Auto-cuts each recording into one clip per item using silence gaps → `web/audio/<key>/<n>.mp3`, timings in `content/timings/<key>.json`. Auto timings are **unverified guesses**. |
| `android/` | Started Android project: Java, single `MainActivity` hosting a WebView that loads `file:///android_asset/web/index.html`; Gradle copies `web/` into assets. |
| `web/fonts/` | Ubuntu Bold/Regular (Roman UI font). Arabic uses the system **Noto Naskh Arabic** font on Android. |

You may restructure or rewrite any of the started code if you have a better approach, but keep the content format human-editable.

Tooling on this machine: JDK 17, Android SDK at `%LOCALAPPDATA%\Android\Sdk` (platforms 34/35, build-tools 34/36), Gradle 8.11.1 and Android Gradle Plugin 8.7.2 are in the Gradle cache, Python 3.13 (`py`) with numpy/pillow/pymupdf, ffmpeg on PATH.

## Hard requirements

1. **Platform:** Android TV (Leanback launcher, banner 320×180, landscape 1920×1080), fully usable with a **D-pad remote**; must also work by touch on phones/tablets. minSdk 21. Fully **offline**; all audio and fonts bundled.
2. **Content:** All book pages 1–75 that have readable Arabic: lesson tables (takhti), examples (misaalen), Imtihaan sections, and the Mashq pages' reading parts. Skip pure writing exercises (fill-in-the-blank, matching lines, marks/signature tables).
3. **Arabic is typed as Unicode text** with full harakat exactly as printed (zabar, zer, pesh, jazm/sukoon, tashdeed, tanween, khada zabar ٰ, khadi zer, ulta pesh, madd ٓ, small signs). Render the Arabic text with a font. Do not crop images.
4. **All non-Arabic text in Roman Urdu.** The book's instructions are Urdu written in Gujarati script. Transliterate them to Roman Urdu, e.g. "Zabar wale harf ko jaldi padhen, zara bhi na kheenchen." Lesson names: Mufradaat, Murakkabaat, Harakaat, Zabar, Zer, Pesh, Huroof-e-Madd, Alif Madd, Waao Madd, Ya Madd, Harakaat-e-Madd, Khada Zabar, Khadi Zer, Ulta Pesh, Huroof-e-Leen, Tanween, Sukoon (Jazm), Hamza Saakin, Qalqala, Tashdeed, Noon Mushaddad / Meem Mushaddad, Idghaam-e-Taam, Noon Saakin aur Tanween (Izhaar, Ikhfa, Idghaam ma'al ghunna / bila ghunna, Iqlaab), Meem Saakin (Idghaam-e-Shafawi, Ikhfa-e-Shafawi, Izhaar-e-Shafawi), Huroof-e-Qamari, Huroof-e-Shamsi, Ra ke qawaid (pur/baareek), Madd ke qawaid (Muttasil, Munfasil, Laazim), Lafz-e-Allah ke laam ka qaida, Aayat ke qawaid (waqf), Rasm-ul-khat. Use the Fehrist on PDF pages 3–5 for exact lesson numbers and page numbers.
5. **Hijje / Rawaan:** Most pages are headed "Sabaq X/1 Hijje — Sabaq X/2 Rawaan". Hijje means spelled step by step; Rawaan means read fluently. One table therefore has two recordings. Each item stores both audio references. A toggle on the lesson screen switches the mode. It is hidden when a page has only one mode.
6. **Playback:**
   - Select a tile and press OK (or tap) to play that item's clip.
   - **Poora page ▶** plays every item on the page in book order (right-to-left, row by row) with a ~400 ms gap. Remote Play/Pause does the same.
   - **Loop** cycles through three states: Off → Ek lafz (repeat the current item) → Poora page (repeat the page).
   - **Raftaar** (speed) cycles 0.75x / 1x / 1.25x. Keep the pitch unchanged.
   - Playing a new item stops the current one. Leaving the screen or pausing the app stops audio.
7. **Per-letter highlight (most important):** While a clip plays, the currently pronounced letter of that word is coloured coral (#D85A30), letters already read are dark ink (#412402), letters still to come are faded (#c9b89a). At the final "= kataba" step the whole word turns green (#1D9E75). This happens simultaneously in:
   - the playing tile, and
   - the big word in the left "now playing" panel.

   The hijje step pills update in the same way (past = green, current = coral). Letters must stay **connected/shaped**: wrap each letter+harakat cluster in its own `<span>` and change only the colour (this keeps Arabic joining in Chromium WebView — verify it visually).

   Single-letter tiles (Mufradaat) highlight the whole tile.
8. **Timing data model.** Every item gets a clip window plus per-letter "parts":
   ```json
   { "start": 12.40, "end": 21.85,
     "parts": [ {"letters":[0], "start":12.40, "end":14.10, "say":"kaaf zabar ka"},
                {"letters":[1], "start":14.10, "end":16.00, "say":"te zabar ta"},
                {"letters":[2], "start":16.00, "end":18.20, "say":"be zabar ba"},
                {"letters":[0,1,2], "start":18.20, "end":21.85, "say":"kataba", "whole":true} ] }
   ```
   - For **Rawaan**, generate parts by splitting the item's duration evenly per letter cluster. The editor can refine them.
   - For **Hijje**, auto-detect the sub-pauses inside the clip (count = letters + 1 for the whole word) as a first guess.
   - Generate the `say` text (Roman spelling step) automatically from the Arabic. Use letter names: alif, be, te, se, jeem, haa, khaa, daal, zaal, re, ze, seen, sheen, suaad, zuaad, toe, zoe, ain, ghain, fe, qaaf, kaaf, laam, meem, noon, waao, haa, hamza, ye. Use harakat names: zabar, zer, pesh, jazm, tashdeed, do zabar, do zer, do pesh, khada zabar, khadi zer, ulta pesh.
   - The highlight is driven by `audio.currentTime` (use `requestAnimationFrame`, and scale correctly when the playback rate changes).
9. **Timing editor tool** (`tools/marker.html`, opens in a desktop browser, not shipped in the APK). It is essential, because auto-splitting is only a guess and nobody has listened to the cuts yet.
   - Shows the recording's waveform with the item list.
   - Lets the user play and seek audio, and **tap a key (Space) while listening to mark each boundary** live.
   - Lets the user drag item boundaries and per-letter part boundaries.
   - Has buttons "Auto (silence)", "Play this item", and "Play this part".
   - Exports/saves `content/timings/<key>.json`. Use the File System Access API, or download and copy the file.

   After editing, `tools/split_audio.py` (or your replacement) must regenerate clips and the timing data the app uses.
10. **Missing audio:** Items whose recording does not exist yet are shown at 45% opacity with a small mute icon. Pressing them shows the toast "Is sabaq ki audio jald aa rahi hai, In shaa Allah". Adding a new `SABAQ NO-x-y.mp3` plus running one build command must make those items playable. No code change should be needed.
11. **Kid-friendly design** exactly as in `design/qaida-tv-design.html`:
    - Background cream #FFF6E0 with an orange top bar #EF9F27.
    - Pastel tiles rotating through pink, mint, sky, sun, lavender and leaf, each with its dark text colour (see the colour table in the design).
    - Rounded tiles (30px) and buttons (pill).
    - Arabic sizes: 132px for single letters, 100px for words, 84px for aayaat lines, at 1920×1080. Scale proportionally on other screens.
    - Focus = 7px dark border plus a slight scale-up. Playing = yellow tile, coral border, 110% scale, ♫ icon. Done = 55% opacity.
    - 44px TV safe-area margins. Long phrases/aayaat use full-width line tiles.
    - Add a star badge on lesson cards the child has completed (whole page played once), stored in localStorage.
12. **Screens:**
    - **Home:** greeting "Assalamu alaikum! Aaj kaunsa sabaq padhenge?" and a grid of lesson cards (sample Arabic, "Sabaq N", Roman name). It scrolls with the D-pad.
    - **Lesson/page screen:** top bar with Wapas, title pills (e.g. "Sabaq 3/1 Hijje · 3/2 Rawaan"), Hijje/Rawaan toggle, Poora page, Loop, Raftaar. Left panel has the Roman notes plus the now-playing box (big word, step pills). The right area holds the sections with tiles, scrolled into view as focus or playback moves. The footer has the page number, a progress bar, and Pichla / Agla page buttons.
    - Optional **About** screen with a Roman summary of the book's preface (Pesh Lafz) and the publisher's name.
13. **Remote navigation:** Implement spatial navigation in JS: arrow keys move to the nearest focusable element in that direction, OK/Enter activates, and Back works as follows:
    - closes the lesson and returns to home, or
    - exits the app when already on home.

    MainActivity forwards Back to `window.qaidaBack()`; this is already wired. Handle Play/Pause by mapping `MediaPlayPause` / `MediaPlay` / `MediaPause` keys.
14. **Build output:** `android/app/build/outputs/apk/release/app-release.apk`, installable on a TV by USB/ADB. Signed with the debug key for now; note how to switch to a real keystore. Also provide an app icon and a TV banner (the Roman title plus a few colourful Arabic letters).

## Accuracy rules for transcription (critical — this is Quran teaching material)

- Render each PDF page at ≥200 dpi (`pymupdf`) and transcribe **one page at a time**, zooming into cells when harakat are small. Keep the book's reading order: right-to-left, top-to-bottom, section by section.
- Copy harakat exactly as printed. Do not "correct" or add harakat that the book omits.
- Use the letter forms the book uses (e.g. ى vs ي, ك vs ک, ه vs ہ, ے in the Mufradaat page) and Quranic signs (ٰ ٖ ٗ ٓ ۡ) where printed.
- After transcribing a page, render your Unicode text next to the PDF crop in a side-by-side **review page** (`tools/review.html`) so a teacher can check every page quickly. Add a `verified` flag per page in the content file.
- Every recording's item order must match the Qari's reading order. If a recording contains extra speech (e.g. the lesson title or Bismillah at the start), model it as a non-displayed "intro" item rather than shifting all timings.

## Phases (build + verify after each)

1. **App shell and design:** Implement home + lesson screens from the design using the already transcribed pages (1, 2, 3, 11, 12). Add spatial navigation, playback, loop, speed and missing-audio states. Verify in a desktop browser at 1920×1080 and 375px phone width (no horizontal scroll).
2. **Per-letter timing and highlight:** Implement the data model in requirement 8, the auto sub-segmentation, and the synced highlight. Verify the highlight follows `currentTime` on the existing recordings, including at 0.75x and 1.25x.
3. **Timing editor:** Build `tools/marker.html`. Re-time all six existing recordings with it as a first pass and save the timings.
4. **Full transcription:** Transcribe book pages 4–10 and 13–75 with the review page. Run `build_content.py` after each batch and fix any errors.
5. **Android build:** Build the APK and test it on an Android TV emulator (1080p TV profile):
   - D-pad focus on every screen,
   - Back behaviour,
   - audio playback from assets,
   - the Hijje highlight,
   - memory use on the longest page.
6. **Polish:**
   - App icon and TV banner.
   - Completion stars.
   - Smooth focus/scroll animations, and no jank on low-end TV boxes (prefer CSS transforms; avoid heavy shadows).
   - A `README.md` explaining how to add a new recording, re-time it, rebuild content and build the APK.

## Definition of done

- Every lesson page of the book is in the app with correct Arabic and Roman headings/notes, and is marked for teacher review.
- On pages that have recordings, every item plays its own clip. Hijje mode highlights each letter in sync, and Poora page and the three loop states work with the remote alone.
- Dropping a new `recordings/SABAQ NO-x-y.mp3` and running one documented command (then optionally fixing timings in the editor) makes that lesson playable.
- A release APK installs and runs offline on Android TV and on an Android phone.
