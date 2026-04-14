from __future__ import annotations

import time
from typing import Optional

import numpy as np
import sounddevice as sd
from PyQt5.QtCore import QObject, pyqtSignal


class AudioDetector(QObject):
    detection = pyqtSignal(float)
    error = pyqtSignal(str)
    listening_changed = pyqtSignal(bool)

    def __init__(self) -> None:
        super().__init__()
        self.threshold = 0.30
        self.cooldown_ms = 450
        self.device: Optional[int] = None
        self._stream: Optional[sd.InputStream] = None
        self._enabled = False
        self._last_trigger_ms = 0.0

    def set_threshold(self, threshold: float) -> None:
        self.threshold = threshold

    def start(self) -> None:
        if self._enabled:
            return
        try:
            self._stream = sd.InputStream(
                samplerate=44100,
                channels=1,
                blocksize=256,
                callback=self._audio_callback,
                device=self.device,
            )
            self._stream.start()
            self._enabled = True
            self.listening_changed.emit(True)
        except Exception as exc:  # pragma: no cover
            self._enabled = False
            self.error.emit(f"Microphone error: {exc}")

    def stop(self) -> None:
        if self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
        self._stream = None
        self._enabled = False
        self.listening_changed.emit(False)

    def _audio_callback(self, indata, frames, time_info, status) -> None:  # pragma: no cover
        if status:
            self.error.emit(str(status))
            return
        rms = float(np.sqrt(np.mean(np.square(indata))))
        now_ms = time.time() * 1000.0
        if rms >= self.threshold and now_ms - self._last_trigger_ms >= self.cooldown_ms:
            self._last_trigger_ms = now_ms
            self.detection.emit(rms)
