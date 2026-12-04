import threading

import numpy as np
import sounddevice as sd

from config import SAMPLE_RATE, CHANNELS


class Recorder:
    """Push-to-talk style recorder: call start() then stop() to get audio."""

    def __init__(self):
        self._frames = []
        self._stream = None
        self._lock = threading.Lock()

    def _callback(self, indata, frame_count, time_info, status):
        with self._lock:
            self._frames.append(indata.copy())

    def start(self):
        with self._lock:
            self._frames = []
        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    def stop(self):
        if self._stream is None:
            return np.zeros((0,), dtype=np.float32)
        self._stream.stop()
        self._stream.close()
        self._stream = None
        with self._lock:
            if not self._frames:
                return np.zeros((0,), dtype=np.float32)
            audio = np.concatenate(self._frames, axis=0)
        return audio.flatten()


def is_silent(audio, rms_threshold=0.01):
    if audio.size == 0:
        return True
    return float(np.sqrt(np.mean(np.square(audio)))) < rms_threshold
