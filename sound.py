"""Programmatically generated sound effects for Space Invaders Lite.

No external audio assets are used. Sounds are synthesized as simple tones/noise
using pygame.mixer.Sound buffers so the game remains fully open/free.
"""

from __future__ import annotations

import math
import random
import struct

import pygame


class SoundManager:
    """Create and play small synthesized sound effects.

    If the mixer/audio device is unavailable (common in headless CI), all play
    methods become silent no-ops so gameplay and tests still run.
    """

    def __init__(self) -> None:
        self.enabled = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self.enabled = True
        except Exception:
            # No audio device or mixer failure: keep gameplay running silently.
            self.enabled = False
            return
        self.sounds = {
            "shoot": self._tone(880, 0.08, volume=0.35, sweep_to=660),
            "alien_hit": self._noise(0.10, volume=0.30),
            "player_hit": self._tone(220, 0.25, volume=0.40, sweep_to=90),
            "shield_hit": self._tone(180, 0.07, volume=0.25, sweep_to=120),
            "game_over": self._melody([(440, 0.12), (330, 0.12), (220, 0.25)], volume=0.35),
            "win": self._melody([(523, 0.10), (659, 0.10), (784, 0.18)], volume=0.35),
        }

    @staticmethod
    def _tone(frequency: float, duration: float, volume: float = 0.5, sweep_to: float | None = None) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = max(1, int(sample_rate * duration))
        amplitude = int(32767 * max(0.0, min(volume, 1.0)))
        buf = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            # Linear frequency sweep gives a bit more character than a plain beep.
            if sweep_to is not None and n_samples > 1:
                freq = frequency + (sweep_to - frequency) * (i / (n_samples - 1))
            else:
                freq = frequency
            # Simple decay envelope to avoid clicks.
            env = 1.0 - (i / n_samples) * 0.8
            sample = int(amplitude * env * math.sin(2 * math.pi * freq * t))
            buf += struct.pack("<h", sample)
        return pygame.mixer.Sound(buffer=bytes(buf))

    @staticmethod
    def _noise(duration: float, volume: float = 0.4, seed: int = 42) -> pygame.mixer.Sound:
        sample_rate = 44100
        n_samples = max(1, int(sample_rate * duration))
        amplitude = int(32767 * max(0.0, min(volume, 1.0)))
        rng = random.Random(seed)  # deterministic generation
        buf = bytearray()
        for i in range(n_samples):
            env = 1.0 - (i / n_samples)
            sample = int(amplitude * env * rng.uniform(-1.0, 1.0))
            buf += struct.pack("<h", sample)
        return pygame.mixer.Sound(buffer=bytes(buf))

    @classmethod
    def _melody(cls, notes: list[tuple[float, float]], volume: float = 0.4) -> pygame.mixer.Sound:
        sample_rate = 44100
        amplitude = int(32767 * max(0.0, min(volume, 1.0)))
        buf = bytearray()
        for frequency, duration in notes:
            n_samples = max(1, int(sample_rate * duration))
            for i in range(n_samples):
                t = i / sample_rate
                env = 1.0 - (i / n_samples) * 0.7
                sample = int(amplitude * env * math.sin(2 * math.pi * frequency * t))
                buf += struct.pack("<h", sample)
        return pygame.mixer.Sound(buffer=bytes(buf))

    def play(self, name: str) -> None:
        if not self.enabled:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except Exception:
                # Never let audio issues crash gameplay.
                pass
