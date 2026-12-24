"""Test the sound model on held-out spellings and on mishearings: does the right name come out near the top?"""

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from eval.fuzzy import edit_distance
from slh.places import load
from slh.search import NameIndex
from slh.settings import SOUND, Settings
from slh.sound import SoundModel
from slh.text import encode

SAMPLE = 1000
WORKERS = 3
SPELLINGS = Path(__file__).resolve().parent / "spellings"


def middle_rank(distance: np.ndarray, target: int) -> float:
    """Rank of the target, counting names at the same distance as half ahead and half behind."""
    here = distance[target]
    return 1 + float(np.sum(distance < here - 1e-4)) + (float(np.sum(np.abs(distance - here) <= 1e-4)) - 1) / 2


def held_out(size: int = SAMPLE) -> list[tuple[str, str]]:
    """A fixed sample of the held-out pairs: (main name, other spelling)."""
    pairs = json.loads((SPELLINGS / "held_out.json").read_text(encoding="utf-8"))["pairs"]
    order = sorted(pairs, key=lambda pair: hashlib.sha256("|".join(pair).encode()).hexdigest())
    return [(name, other) for _, name, other in order[:size]]


def ranks(pairs: list[tuple[str, str]]) -> dict[str, list[float | None]]:
    """For each (right name, what was heard), the rank of the right name among the GeoNames main names."""
    places = load()
    letters, lengths = places.letters[places.primary_names], places.lengths[places.primary_names]
    index = NameIndex(letters, lengths, SoundModel.load(SOUND))
    size = Settings.load().candidates
    number = {bytes(row).rstrip(b"\0"): place for place, row in enumerate(letters)}
    out: dict[str, list[float | None]] = {"sound": [], "fuzzy": []}
    for right, heard in pairs:
        row = encode([right])[0][0]
        target = number.get(bytes(row).rstrip(b"\0"))
        if target is None:
            raise ValueError(f"{right} is not in the list of names")
        names, distance = index.search(heard, size)
        spot = np.flatnonzero(names == target)
        out["sound"].append(middle_rank(distance, int(spot[0])) if len(spot) else None)
        out["fuzzy"].append(middle_rank(edit_distance(heard, letters, lengths), target))
    return out


def summary(found: list[float | None]) -> dict:
    return {f"top{top}": sum(rank is not None and rank <= top for rank in found) for top in (1, 10, 50)}


def measure(pairs: list[tuple[str, str]]) -> dict:
    """Counts of right names in the top 1, 10 and 50 for both methods."""
    parts = [pairs[start::WORKERS] for start in range(WORKERS)]
    with ProcessPoolExecutor(WORKERS) as pool:
        done = list(pool.map(ranks, parts))
    methods = {method: summary([rank for part in done for rank in part[method]]) for method in ("sound", "fuzzy")}
    return {"count": len(pairs), "methods": methods}
