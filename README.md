# Aasan Qurani Qaida — Android TV & Mobile App

An offline, kid-friendly Android TV and mobile application for **"Aasan Qurani Qaida"** (Idara Islahul Muslimeen, Ahmedabad).

Designed specifically for Android TV (1080p Leanback launcher with D-pad remote navigation) and touchscreens (tablets and phones). Children learn to read Quranic Arabic: every letter (*harf*) and word (*lafz*) is selectable and plays the recorded audio of the Qari. In **Hijje** mode, the audio spells the word step by step (*"kaaf zabar ka, te zabar ta, be zabar ba = kataba"*), and **each letter of the word highlights in synchronized coral/ink/green colors**.

---

## Features

- **1080p Android TV Experience**: Full D-pad spatial navigation, remote play/pause mapping, TV safe-area margins (44px), Leanback launcher banner (320×180), and high-contrast pastel visual hierarchy.
- **Touch & Mobile Support**: Responsive CSS grid adapting gracefully down to mobile screens with zero horizontal scrolling.
- **Synchronized Per-Letter Highlighting**: Real-time `requestAnimationFrame` timing highlighting individual Arabic letters (`<span>` cluster segmentation) without breaking Arabic ligature shaping.
- **Dual Playback Modes**:
  - **Hijje (Spelling)**: Letter-by-letter step spelling with Roman Urdu step pills and whole-word completion.
  - **Rawaan (Fluent)**: Fluent reading audio with smooth per-letter sync.
- **Audio Controls**:
  - **Poora Page ▶**: Continuous sequential reading across the entire page with smooth auto-scroll.
  - **Looping**: Off → Ek lafz (repeat single item) → Poora page (repeat entire page).
  - **Raftaar (Speed)**: 0.75x, 1.0x, and 1.25x with pitch preservation.
- **100% Offline**: All Arabic fonts, 3,200+ sliced audio clips, and data bundled directly in the APK assets.
- **Teacher Review & Timing Suite**:
  - `tools/review.html`: Side-by-side verification comparing transcribed Unicode text with high-resolution PDF page crops.
  - `tools/marker.html`: Waveform audio timing editor with interactive spacebar live-tapping and boundary dragging.
- **Progress Tracking**: Star completion badges (★) persisted in `localStorage`.

---

## Directory Structure

```
qaida-tv/
├── android/                   # Android TV WebView native shell (Gradle + Java)
│   ├── app/
│   │   ├── build.gradle       # Asset packaging, release signing & SDK config
│   │   └── src/main/
│   │       ├── AndroidManifest.xml   # Leanback TV & touchscreen support
│   │       ├── java/.../MainActivity.java
│   │       └── res/           # TV banner (320x180) & adaptive icons
│   └── local.properties       # Android SDK directory configuration
├── content/
│   ├── qaida.txt              # Complete human-readable transcription of pages 1–74
│   ├── tracks.json            # Item-to-track mapping for audio slicing
│   └── timings/               # JSON per-letter and item boundary timing files
├── recordings/                # Master recordings from the Qari (SABAQ NO-x-y.mp3)
├── tools/
│   ├── build_content.py       # Compiles qaida.txt -> web/data/content.js
│   ├── split_audio.py         # Slices master recordings into web/audio/ clips
│   ├── arabic_timing.py       # Unicode Arabic cluster parsing & Roman spelling engine
│   ├── marker.html            # Visual waveform audio marker & timing editor
│   ├── review.html            # Teacher review tool (PDF vs Unicode text)
│   └── run_interactive_test.py # Automated test runner & layout validator
└── web/                       # Pure offline HTML5/CSS/JS frontend
    ├── index.html             # TV & Mobile single-page application
    ├── css/app.css            # 1080p TV layout, pastel palette & animations
    ├── js/
    │   ├── app.js             # State management, screen routing & page renderer
    │   ├── nav.js             # D-pad spatial remote navigation & touch handlers
    │   ├── player.js          # Audio playback, looping, speed & sync loop
    │   └── arabic.js          # Arabic text formatting & timing utilities
    ├── data/
    │   ├── content.js         # Compiled lesson data & Urdu instructions
    │   ├── audio.js           # Available audio track counts & clip registries
    │   └── timings.js         # Per-letter timing data for Hijje & Rawaan
    └── audio/                 # Sliced MP3 audio clips (<key>/<index>.mp3)
```

---

## Workflows & Commands

### 1. Rebuilding Content

When you edit or add lessons in `content/qaida.txt`:
```bash
py tools/build_content.py
```
This updates `web/data/content.js` and `content/tracks.json`.

### 2. Adding a New Recording

1. Name the recording matching the lesson track format, for example:
   `recordings/SABAQ NO-3-1.mp3` (where `3-1` is Lesson 3, Track 1).
2. Slice into individual item clips:
   ```bash
   py tools/split_audio.py
   ```
   This automatically detects silence gaps, slices clips into `web/audio/<key>/<n>.mp3`, and updates `web/data/audio.js` and `web/data/timings.js`.

### 3. Re-Timing Audio with `tools/marker.html`

Auto-slicing uses acoustic silence heuristics. To adjust or refine boundaries:
1. Start the local development & editor server:
   ```bash
   py tools/serve.py
   ```
2. Open `http://localhost:8000/tools/marker.html` in Chrome or Edge.
3. Select the track from the dropdown (e.g. `1-1` or `3-1`). The editor automatically loads live timings directly from `content/timings/<key>.json`.
4. Drag item and letter boundaries on the waveform, or press **Space** in Live Tap mode to mark boundaries live.
5. Click **💾 Save & Apply**: this directly saves `content/timings/<key>.json` and instantly re-slices that track's audio clips in 1-2 seconds!
6. If working offline without the server, you can click **📂 Import JSON** to load any `.json` file, or **📥 Export JSON** and manually run:
   ```bash
   py tools/split_audio.py --track <key>
   ```

### 4. Reviewing Transcriptions with `tools/review.html`

To verify Arabic harakat against the printed book:
1. Open `tools/review.html` in any modern web browser.
2. Compare the extracted Unicode Arabic text on the left against the original scanned PDF page on the right.
3. Toggle harakat inspection to verify dots, jazm, tashdeed, and madd signs.

---

## Building the Android TV Release APK

### Prerequisites
- **JDK 17** installed and configured.
- **Android SDK** (API 34/35 build tools).
- Path configured in `android/local.properties`:
  ```properties
  sdk.dir=C:/Users/admin/AppData/Local/Android/Sdk
  ```

### Build APK
Run the Gradle wrapper from the project root:
```bash
C:\Users\admin\.gradle\wrapper\dists\gradle-8.11.1-all\2qik7nd48slq1ooc2496ixf4i\gradle-8.11.1\bin\gradle.bat -p android assembleRelease
```

The resulting standalone release APK will be located at:
```
android/app/build/outputs/apk/release/app-release.apk
```

*(Note: The release build is configured with `signingConfig signingConfigs.debug` by default so that the APK can be immediately sideloaded onto test TV devices without configuring a private production keystore.)*

### Installing on Android TV via ADB
Connect to your Android TV box or television over Wi-Fi or USB:
```bash
adb connect <TV_IP_ADDRESS>:5555
adb install -r android/app/build/outputs/apk/release/app-release.apk
```

---

## Production Keystore Signing (Play Store)

To sign with your organization's private release key for Google Play deployment:
1. Create a release keystore:
   ```bash
   keytool -genkey -v -keystore release.jks -alias qaida -keyalg RSA -keysize 2048 -validity 10000
   ```
2. Update `android/app/build.gradle`:
   ```groovy
   signingConfigs {
       release {
           storeFile file("path/to/release.jks")
           storePassword System.getenv("KEYSTORE_PASSWORD")
           keyAlias "qaida"
           keyPassword System.getenv("KEY_PASSWORD")
       }
   }
   buildTypes {
       release {
           signingConfig signingConfigs.release
       }
   }
   ```
3. Run `gradle assembleRelease`.
