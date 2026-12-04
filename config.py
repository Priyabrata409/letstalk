import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

WHISPER_CLI = "/opt/homebrew/opt/whisper.cpp/bin/whisper-cli"
MODEL_PATH = os.path.join(MODELS_DIR, "ggml-small.bin")

SAMPLE_RATE = 16000
CHANNELS = 1

# Minimum recording length (seconds) to bother transcribing; avoids
# spurious insertions from an accidental fn tap.
MIN_RECORDING_SECONDS = 0.3
