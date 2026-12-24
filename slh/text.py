"""Turn place names in any of ten scripts into plain Latin letters for matching."""

import re
import unicodedata

import numpy as np

WIDTH = 24  # longest name kept for matching; longer names are cut, never dropped

# The nine Indian scripts below share one layout, so a letter's position in its block says what it is.
_BLOCKS = {
    0x0900: "devanagari",
    0x0980: "bengali",
    0x0A00: "gurmukhi",
    0x0A80: "gujarati",
    0x0B00: "odia",
    0x0B80: "tamil",
    0x0C00: "telugu",
    0x0C80: "kannada",
    0x0D00: "malayalam",
}
_DROPS_LAST_A = {"devanagari", "bengali", "gurmukhi", "gujarati"}
_VOWELS = {
    0x05: "a", 0x06: "a", 0x07: "i", 0x08: "i", 0x09: "u", 0x0A: "u", 0x0B: "ri", 0x0D: "e", 0x0E: "e",
    0x0F: "e", 0x10: "ai", 0x11: "o", 0x12: "o", 0x13: "o", 0x14: "au",
}
_SIGNS = {
    0x3E: "a", 0x3F: "i", 0x40: "i", 0x41: "u", 0x42: "u", 0x43: "ri", 0x45: "e", 0x46: "e", 0x47: "e",
    0x48: "ai", 0x49: "o", 0x4A: "o", 0x4B: "o", 0x4C: "au",
}
_CONSONANTS = {
    0x15: "k", 0x16: "kh", 0x17: "g", 0x18: "gh", 0x19: "n", 0x1A: "ch", 0x1B: "chh", 0x1C: "j",
    0x1D: "jh", 0x1E: "n", 0x1F: "t", 0x20: "th", 0x21: "d", 0x22: "dh", 0x23: "n", 0x24: "t", 0x25: "th",
    0x26: "d", 0x27: "dh", 0x28: "n", 0x29: "n", 0x2A: "p", 0x2B: "ph", 0x2C: "b", 0x2D: "bh", 0x2E: "m",
    0x2F: "y", 0x30: "r", 0x31: "r", 0x32: "l", 0x33: "l", 0x34: "l", 0x35: "v", 0x36: "sh", 0x37: "sh",
    0x38: "s", 0x39: "h", 0x58: "k", 0x59: "kh", 0x5A: "g", 0x5B: "z", 0x5C: "r", 0x5D: "rh", 0x5E: "f",
    0x5F: "y",
}
_NASALS = {0x01, 0x02, 0x70}
_VIRAMA = 0x4D
_FINAL_M = ("\u0b82", "\u0c02", "\u0c82", "\u0d02")  # in southern scripts this mark ends a word as "m"


def _romanise_word(word: str) -> str:
    sounds: list[tuple[str, bool]] = []  # (letters, whether this is an unwritten "a")
    script = None
    for char in unicodedata.normalize("NFC", word):
        code = ord(char)
        block = code & ~0x7F
        if block not in _BLOCKS:
            sounds.append((char, False))
            continue
        script = _BLOCKS[block]
        spot = code & 0x7F
        if spot in _CONSONANTS:
            sounds += [(_CONSONANTS[spot], False), ("a", True)]
        elif spot in _VOWELS:
            sounds.append((_VOWELS[spot], False))
        elif spot in _SIGNS or spot == _VIRAMA:
            if sounds and sounds[-1][1]:
                sounds.pop()
            if spot in _SIGNS:
                sounds.append((_SIGNS[spot], False))
        elif spot in _NASALS:
            sounds.append(("n", False))
        elif spot == 0x3C and sounds and sounds[-1][1]:  # dot below: d and dh become r and rh
            last = sounds[-2][0]
            sounds[-2] = ({"d": "r", "dh": "rh"}.get(last, last), False)
    if script in _DROPS_LAST_A:
        if len(sounds) > 2 and sounds[-1][1]:
            sounds.pop()
        # An unwritten "a" is also silent between a vowel-consonant and a consonant-vowel.
        for i in range(len(sounds) - 3, 2, -1):
            if sounds[i][1] and _is_vowel(sounds[i - 2]) and _is_vowel(sounds[i + 2]):
                sounds[i] = ("", False)
    elif sounds and word[-1:] in _FINAL_M:
        sounds[-1] = ("m", False)
    return "".join(letters for letters, _ in sounds)


def _is_vowel(sound: tuple[str, bool]) -> bool:
    return sound[0][:1] in tuple("aeiou")


def romanise(text: str) -> str:
    """Write Indian-script words in Latin letters. Latin text comes back unchanged."""
    if all(ord(c) < 0x0900 or ord(c) >= 0x0D80 for c in text):
        return text
    return " ".join(_romanise_word(word) for word in text.split())


def normalise(name: str) -> str:
    """Lower-case Latin letters only, with accents, brackets, spaces and marks removed."""
    text = romanise((name or "").split("(")[0])
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub("[^a-z]", "", text)[:WIDTH]


def encode(names: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Pack normalised names into a matrix of letter numbers (a=1 … z=26, 0=empty) and their lengths."""
    lengths = np.array([len(name) for name in names], np.uint8)
    matrix = np.zeros((len(names), WIDTH), np.uint8)
    letters = np.frombuffer("".join(names).encode("ascii"), np.uint8) - 96
    matrix[np.arange(WIDTH)[None, :] < lengths[:, None]] = letters
    return matrix, lengths
