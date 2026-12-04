#!/usr/bin/env bash
set -euo pipefail

LETSTALK_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$LETSTALK_HOME"

echo "==> Checking Homebrew..."
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew not found. Install it from https://brew.sh, then re-run 'letstalk install'."
  exit 1
fi

echo "==> Installing whisper.cpp (whisper-cli)..."
if ! brew list whisper-cpp >/dev/null 2>&1; then
  brew install whisper-cpp
else
  echo "    already installed."
fi

echo "==> Setting up Python virtual environment..."
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install --upgrade pip -q
pip install -q -r requirements.txt

echo "==> Downloading Whisper 'small' model (~465MB) if missing..."
mkdir -p models
if [ ! -f models/ggml-small.bin ]; then
  curl -L --fail -o models/ggml-small.bin \
    https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin
else
  echo "    already downloaded."
fi

echo "==> Linking 'letstalk' command onto PATH..."
BREW_BIN="$(brew --prefix)/bin"
if [ -w "$BREW_BIN" ]; then
  ln -sf "$LETSTALK_HOME/bin/letstalk" "$BREW_BIN/letstalk"
  echo "    linked $BREW_BIN/letstalk -> $LETSTALK_HOME/bin/letstalk"
else
  echo "    couldn't write to $BREW_BIN, add this to your shell profile instead:"
  echo "    export PATH=\"$LETSTALK_HOME/bin:\$PATH\""
fi

echo ""
echo "Install complete."
echo ""
echo "Next steps:"
echo "  1. Open a new terminal (so the 'letstalk' command is on PATH), then run:  letstalk start"
echo "  2. Allow the Microphone permission prompt that appears."
echo "  3. In System Settings > Privacy & Security, grant"
echo "     Accessibility and Input Monitoring to 'Python' (it will"
echo "     show up in the list after step 1 runs once)."
echo "  4. Run:  letstalk stop && letstalk start"
echo "  5. Hold fn, speak, release fn in any text field."
