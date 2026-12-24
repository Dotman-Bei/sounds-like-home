"""Find the names that sound most like a remembered one, without scoring every name in India."""

from collections.abc import Callable

import numpy as np

from slh.sound import SoundModel
from slh.text import WIDTH, encode

# Letters that are often swapped count as the same letter when picking candidates.
_SAME = {"e": "i", "y": "i", "o": "u", "w": "v", "b": "v", "f": "p", "q": "k", "c": "k", "z": "j", "x": "s"}
_VOWELS = "aiu"
PAIRS = 27 * 27
CHUNK = 150_000


def _classes() -> np.ndarray:
    table = np.arange(27, dtype=np.uint8)
    for letter, stand_in in _SAME.items():
        table[ord(letter) - 96] = ord(stand_in) - 96
    return table


CLASSES = _classes()
IS_VOWEL = np.isin(np.arange(27), [ord(v) - 96 for v in _VOWELS])


def _skeleton(letters: np.ndarray) -> np.ndarray:
    """Consonants only, moved to the left. "h" is dropped too, because it is often added or lost."""
    keep = (letters > 0) & ~IS_VOWEL[letters] & (letters != ord("h") - 96)
    order = np.argsort(~keep, axis=1, kind="stable")
    return np.where(np.take_along_axis(keep, order, 1), np.take_along_axis(letters, order, 1), 0).astype(np.uint8)


def _pairs(letters: np.ndarray) -> np.ndarray:
    """Neighbouring letters as numbers from 1 to 728, with a blank before the first and after the last."""
    padded = np.zeros((len(letters), WIDTH + 2), np.uint16)
    padded[:, 1:-1] = letters
    return padded[:, :-1] * 27 + padded[:, 1:]


class NameIndex:
    """Two lists for every letter pair: names with that pair, and names whose consonants have it."""

    def __init__(self, letters: np.ndarray, lengths: np.ndarray, model: SoundModel):
        self.letters, self.lengths, self.model = letters, lengths, model
        self._tables = [self._lists(lambda part: part), self._lists(_skeleton)]

    def _lists(self, view: Callable[[np.ndarray], np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """All names holding pair 0, then pair 1 and so on; where each pair starts; pairs per name."""
        parts = [slice(start, start + CHUNK) for start in range(0, len(self.letters), CHUNK)]
        per_name = np.zeros(len(self.letters), np.uint8)
        per_pair = np.zeros(PAIRS, np.int64)
        for part in parts:
            pairs = _pairs(view(CLASSES[self.letters[part]]))
            per_name[part] = (pairs > 0).sum(1)
            per_pair += np.bincount(pairs[pairs > 0], minlength=PAIRS)
        starts = np.concatenate([[0], np.cumsum(per_pair)])
        names = np.empty(starts[-1], np.int32)
        cursor = starts[:-1].copy()
        for part in parts:  # filled in pieces to keep memory low
            pairs = _pairs(view(CLASSES[self.letters[part]]))
            rows = np.repeat(np.arange(part.start, part.start + len(pairs), dtype=np.int32), per_name[part])
            values = pairs[pairs > 0]
            order = np.argsort(values, kind="stable")
            here = np.bincount(values, minlength=PAIRS)
            shift = np.repeat(cursor - (np.cumsum(here) - here), here)
            names[np.arange(len(values)) + shift] = rows[order]
            cursor += here
        return names, starts, per_name

    def candidates(self, heard: str, size: int) -> np.ndarray:
        """The `size` names that share the largest part of their letter pairs with `heard`."""
        if size >= len(self.lengths):
            return np.arange(len(self.lengths))
        plain = CLASSES[encode([heard])[0]]
        score = np.zeros(len(self.lengths), np.float32)
        for (names, starts, per_name), letters in zip(self._tables, (plain, _skeleton(plain))):
            pairs = _pairs(letters)[0]
            pairs = pairs[pairs > 0]
            shared = np.zeros(len(self.lengths), np.float32)
            for pair in np.unique(pairs):
                shared[names[starts[pair] : starts[pair + 1]]] += 1
            score += 2 * shared / (per_name + len(pairs))
        return np.sort(np.argpartition(-score, size)[:size])

    def search(self, heard: str, size: int) -> tuple[np.ndarray, np.ndarray]:
        """Candidate names and how far each one sounds from `heard`."""
        names = self.candidates(heard, size)
        return names, self.model.distance(heard, self.letters[names], self.lengths[names])
