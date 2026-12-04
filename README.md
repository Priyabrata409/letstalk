# LetsTalk

A local, no-cloud alternative to WisprFlow. Hold `fn`, speak, release — the
transcribed text is inserted at your cursor in whatever app you're focused
on. Everything runs on-device via whisper.cpp; no network calls.

## Install

```
git clone <repo-url> letstalk
cd letstalk
./bin/letstalk install
```

This is idempotent — safe to re-run any time. It:
- Installs `whisper-cpp` via Homebrew (gives the `whisper-cli` binary)
- Creates a `.venv/` virtualenv and installs Python dependencies
- Downloads `models/ggml-small.bin` (~465MB)
- Symlinks `bin/letstalk` onto your Homebrew `bin` directory, so the
  `letstalk` command works from any directory afterward

Open a **new terminal** after installing (so the freshly-linked `letstalk`
command is on your `PATH`).

## Run

```
letstalk start      # launches LetsTalk in the background
letstalk status      # check if it's running
letstalk logs         # tail its debug output (Ctrl+C to stop watching)
letstalk stop
letstalk restart
```

A microphone emoji (🎤) appears in the menu bar. It turns red (🔴) while
recording and an hourglass (⌛) while transcribing.

## macOS permissions (required, one-time)

The first run will likely fail or silently not capture the `fn` key, or
capture only silence, until you grant these in **System Settings >
Privacy & Security**:

1. **Accessibility** — add **Python** (the app that actually runs — on
   this Homebrew setup it's
   `/opt/homebrew/Cellar/python@3.11/.../Python.app`, i.e. the framework
   build's `Python.app`, which the venv delegates to for GUI apps). The
   easiest way to add it: run `letstalk start` once, then in System
   Settings use the "+" button and browse to that `Python.app` path (or
   just search running apps — it'll show as "Python").
2. **Input Monitoring** — same `Python.app` as above. Needed to detect
   the global `fn` key.
3. **Microphone** — a system prompt should appear the first time
   recording starts; allow it. If no prompt appears and `letstalk logs`
   shows `rms=0.0000` even while speaking, the permission is likely
   attributed to the terminal app you launched `letstalk start` from
   (Terminal.app, iTerm2, VSCode, etc.) rather than to Python — check
   for that app under **Privacy & Security > Microphone** and enable it
   there. If it's missing from the list entirely, run
   `tccutil reset Microphone` and retry.

After granting permissions, run `letstalk restart`.

## How it works

- `hotkey.py` — global `fn` key press/release via a `CGEventTap`
- `audio.py` — records mic audio while `fn` is held
- `permissions.py` — triggers the real macOS microphone permission prompt
- `transcribe.py` — runs `whisper-cli` (whisper.cpp) on the recording
- `inject.py` — swaps the clipboard, sends ⌘V, restores the original
  clipboard shortly after
- `main.py` — menu bar app wiring it all together
- `bin/letstalk` / `scripts/install.sh` — the CLI (`install`, `start`,
  `stop`, `restart`, `status`, `logs`)

## Known limitations (v1)

- Each release of `fn` blocks on transcription (`small` model is fast but
  not instant — a few hundred ms to ~2s depending on utterance length).
- No streaming/partial transcription.
- No app bundling/launch-at-login yet — `letstalk start` runs it as a
  background process you start manually each session.
- Silence/very short taps are filtered out via a basic RMS check to avoid
  Whisper hallucinating text (e.g. "you") on near-silent audio.
