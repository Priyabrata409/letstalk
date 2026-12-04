import threading
import time
import traceback

import rumps

from audio import Recorder, is_silent
from hotkey import FnKeyListener
from transcribe import transcribe
from inject import insert_text
from permissions import ensure_microphone_access
from config import SAMPLE_RATE, MIN_RECORDING_SECONDS


class LetsTalkApp(rumps.App):
    def __init__(self):
        super().__init__("LetsTalk", title="\U0001F3A4")
        self.recorder = Recorder()
        self._record_start = None
        self._busy = False

    def set_status(self, icon):
        self.title = icon

    def on_fn_press(self):
        if self._busy:
            return
        try:
            self._record_start = time.time()
            self.recorder.start()
            self.set_status("\U0001F534")  # red = recording
        except Exception:
            traceback.print_exc()
            self.set_status("❌")  # X = error

    def on_fn_release(self):
        if self._record_start is None:
            return
        try:
            duration = time.time() - self._record_start
            self._record_start = None
            audio = self.recorder.stop()
            print(f"[letstalk] recorded {duration:.2f}s, "
                  f"{audio.size} samples, rms={float((audio ** 2).mean() ** 0.5):.4f}")
            self.set_status("⌛")  # hourglass = transcribing

            if duration < MIN_RECORDING_SECONDS:
                self.set_status("\U0001F3A4")
                return

            self._busy = True
            threading.Thread(
                target=self._transcribe_and_insert, args=(audio,), daemon=True
            ).start()
        except Exception:
            traceback.print_exc()
            self.set_status("❌")

    def _transcribe_and_insert(self, audio):
        try:
            if is_silent(audio):
                print("[letstalk] skipped: audio judged silent")
                return
            text = transcribe(audio)
            print(f"[letstalk] transcribed: {text!r}")
            if text:
                insert_text(text)
        except Exception:
            traceback.print_exc()
        finally:
            self._busy = False
            self.set_status("\U0001F3A4")


def main():
    if not ensure_microphone_access():
        print(
            "[letstalk] Microphone access denied. Grant it in "
            "System Settings > Privacy & Security > Microphone, "
            "then restart this app."
        )
        return

    app = LetsTalkApp()
    listener = FnKeyListener(app.on_fn_press, app.on_fn_release)
    listener.start()
    app.run()


if __name__ == "__main__":
    main()
