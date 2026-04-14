from __future__ import annotations

from pathlib import Path

import pygame


class AudioPlayer:
    def __init__(self) -> None:
        self._initialized = False

    def initialize(self) -> None:
        if self._initialized:
            return
        pygame.mixer.init()
        self._initialized = True

    def play(self, file_path: Path, volume: float) -> None:
        self.initialize()
        sound = pygame.mixer.Sound(str(file_path))
        sound.set_volume(max(0.0, min(1.0, volume)))
        sound.play()
