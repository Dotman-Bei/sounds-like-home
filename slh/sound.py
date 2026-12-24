"""How far apart two place names sound, using letter costs learned from real spelling pairs."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from slh.text import encode

SYMBOLS = 28  # 0 is "no letter", 1 to 26 are a to z, 27 is "the letter before, again"
AGAIN = 27
CHUNK = 60_000


def mark_doubles(letters: np.ndarray) -> np.ndarray:
    """Write "oo" as "o, again", so that the model can learn how little a doubled letter matters."""
    marked = letters.copy()
    marked[:, 1:][(letters[:, 1:] == letters[:, :-1]) & (letters[:, 1:] > 0)] = AGAIN
    return marked


@dataclass(frozen=True)
class SoundModel:
    swap: np.ndarray  # cost of hearing one symbol as another
    gap: np.ndarray  # cost of adding or losing a symbol
    doubles: bool = True  # whether doubled letters are marked

    def distance(self, heard: str, letters: np.ndarray, lengths: np.ndarray) -> np.ndarray:
        """Cheapest way to turn `heard` into each name. 0 means the same spelling."""
        query = self._symbols(encode([heard])[0])[0, : len(heard)]
        out = np.empty(len(lengths), np.float32)
        for start in range(0, len(lengths), CHUNK):
            part = slice(start, start + CHUNK)
            out[part] = self._distance(query, self._symbols(letters[part]), lengths[part])
        return out

    def _symbols(self, letters: np.ndarray) -> np.ndarray:
        return mark_doubles(letters) if self.doubles else letters

    def _distance(self, query: np.ndarray, letters: np.ndarray, lengths: np.ndarray) -> np.ndarray:
        if not len(lengths):
            return np.empty(0, np.float32)
        letters = letters[:, : max(1, int(lengths.max()))]
        added = np.cumsum(self.gap[letters], axis=1, dtype=np.float32)
        added = np.concatenate([np.zeros((len(lengths), 1), np.float32), added], axis=1)
        row = added
        for letter in query:
            best = row + self.gap[letter]
            np.minimum(best[:, 1:], row[:, :-1] + self.swap[letter][letters], out=best[:, 1:])
            # Adding letters from the name is a running total, so its best start is a running minimum.
            row = np.minimum.accumulate(best - added, axis=1) + added
        return row[np.arange(len(lengths)), lengths]

    def between(self, one: str, other: str) -> float:
        return float(self.distance(one, *encode([other]))[0])

    def save(self, path: Path, about: dict) -> None:
        costs = {"swap": np.round(self.swap, 3).tolist(), "gap": np.round(self.gap, 3).tolist()}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"about": about, **costs}) + "\n", encoding="utf-8", newline="\n")

    @classmethod
    def load(cls, path: Path) -> "SoundModel":
        saved = json.loads(path.read_text(encoding="utf-8"))
        return cls(np.array(saved["swap"], np.float32), np.array(saved["gap"], np.float32))


def plain_model() -> SoundModel:
    """Ordinary edit distance: every change costs 1. Used as the baseline."""
    swap = np.ones((SYMBOLS, SYMBOLS), np.float32)
    np.fill_diagonal(swap, 0)
    return SoundModel(swap, np.ones(SYMBOLS, np.float32), doubles=False)
