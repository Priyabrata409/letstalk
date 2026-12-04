import subprocess
import tempfile
import wave
import os

import numpy as np

from config import WHISPER_CLI, MODEL_PATH, SAMPLE_RATE


def _write_wav(path, audio_f32):
    audio_i16 = np.clip(audio_f32, -1.0, 1.0)
    audio_i16 = (audio_i16 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_i16.tobytes())


def transcribe(audio_f32):
    """Run whisper.cpp on a float32 mono buffer and return the text."""
    if audio_f32.size == 0:
        return ""

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = tmp.name
    try:
        _write_wav(wav_path, audio_f32)
        result = subprocess.run(
            [
                WHISPER_CLI,
                "-m", MODEL_PATH,
                "-f", wav_path,
                "-nt",   # no timestamps
                "-np",   # no extra prints, just the transcription
                "-l", "en",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        text = result.stdout.strip()
        return text
    finally:
        os.remove(wav_path)
