"""Pairs of spellings that GeoNames lists for the same place, split by place before any fitting."""

import hashlib
import io
import json
import zipfile
from pathlib import Path

from slh.text import normalise
from tools.build_geonames import NOT_NAMES
from tools.names import RAW

SPLIT = Path("eval/spellings")
SHARES = {"held_out": 0.20, "settings": 0.10, "fit": 0.70}


def is_latin(text: str) -> bool:
    good = sum(char.isalpha() and ord(char) < 0x250 or char in " -'" for char in text)
    return bool(text) and good >= 0.8 * len(text)


def read_pairs() -> list[tuple[str, str, str]]:
    """(place id, main name, other spelling) for every differing pair of Latin spellings."""
    main = {}
    with zipfile.ZipFile(RAW / "geonames_IN.zip").open("IN.txt") as raw:
        for line in io.TextIOWrapper(raw, encoding="utf-8"):
            row = line.split("\t", 7)
            if row[6] == "P":
                main[row[0]] = normalise(row[1])
    pairs = set()
    with zipfile.ZipFile(RAW / "geonames_alternates_IN.zip").open("IN.txt") as raw:
        for line in io.TextIOWrapper(raw, encoding="utf-8"):
            row = line.rstrip("\n").split("\t")
            if row[1] in main and row[2] not in NOT_NAMES and is_latin(row[3]):
                name, other = main[row[1]], normalise(row[3])
                if name and other and name != other:
                    pairs.add((row[1], name, other))
    return sorted(pairs)


def part_of(place: str) -> str:
    """Decide a place's part from its id alone, so the split never depends on the results."""
    draw = int(hashlib.sha256(f"sounds-like-home:{place}".encode()).hexdigest()[:8], 16) / 2**32
    for part, share in SHARES.items():
        if draw < share:
            return part
        draw -= share
    return "fit"


def split(pairs: list[tuple[str, str, str]]) -> dict[str, list[tuple[str, str, str]]]:
    parts: dict[str, list] = {part: [] for part in SHARES}
    for pair in pairs:
        parts[part_of(pair[0])].append(pair)
    # A pair of spellings that also occurs in a stricter part must not help to fit the model.
    seen: set[frozenset[str]] = set()
    for part in ("held_out", "settings", "fit"):
        parts[part] = [pair for pair in parts[part] if frozenset(pair[1:]) not in seen]
        seen |= {frozenset(pair[1:]) for pair in parts[part]}
    # The held-out part keeps only pairs that share no spelling at all with the other two parts.
    used = {spelling for part in ("settings", "fit") for pair in parts[part] for spelling in pair[1:]}
    parts["held_out"] = [pair for pair in parts["held_out"] if not used & set(pair[1:])]
    return parts


def load(part: str) -> list[tuple[str, str]]:
    rows = json.loads((SPLIT / f"{part}.json").read_text(encoding="utf-8"))["pairs"]
    return [(name, other) for _, name, other in rows]


def main() -> None:
    SPLIT.mkdir(parents=True, exist_ok=True)
    for part, rows in split(read_pairs()).items():
        body = json.dumps({"source": "GeoNames alternate names, CC BY 4.0", "part": part, "pairs": rows})
        (SPLIT / f"{part}.json").write_text(body + "\n", encoding="utf-8", newline="\n")
        print(f"{part}: {len(rows):,} pairs from {len({row[0] for row in rows}):,} places")


if __name__ == "__main__":
    main()
