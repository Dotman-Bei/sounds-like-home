"""Choose how many candidates the fast search scores, using the fitting pairs only."""

import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from slh.places import load
from slh.search import NameIndex
from slh.settings import SOUND
from slh.sound import SoundModel
from tools import spelling_pairs

SIZES = [2000, 5000, 10_000, 20_000]
QUERIES, WORKERS, KEEP = 36, 3, 0.98
REPORT = Path(__file__).resolve().parent / "results" / "search_size.json"


def kept(queries: list[str]) -> list[list[float]]:
    """For each query and size, the share of the full search's top 10 that the fast search also scores."""
    places, model = load(), SoundModel.load(SOUND)
    index = NameIndex(places.letters, places.lengths, model)
    out = []
    for heard in queries:
        distance = model.distance(heard, places.letters, places.lengths)
        best = np.flatnonzero(distance <= np.partition(distance, 9)[9])
        out.append([float(np.isin(best, index.candidates(heard, size)).mean()) for size in SIZES])
    return out


def choose(shares: list[list[float]]) -> int:
    """The smallest size at which every query keeps at least 98% of the full search's top 10."""
    worst = np.min(np.array(shares), axis=0)
    good = [size for size, share in zip(SIZES, worst) if share >= KEEP]
    if not good:
        raise SystemExit("no size keeps enough of the full search; add a larger size")
    return good[0]


def main() -> None:
    queries = [other for _, other in spelling_pairs.load("fit")]
    random.Random(7).shuffle(queries)
    queries = queries[:QUERIES]
    with ProcessPoolExecutor(WORKERS) as pool:
        shares = [row for part in pool.map(kept, [queries[i::WORKERS] for i in range(WORKERS)]) for row in part]
    size = choose(shares)
    report = {"queries": len(queries), "sizes": SIZES, "average_kept": np.mean(shares, axis=0).round(4).tolist(),
              "worst_kept": np.min(shares, axis=0).round(4).tolist(), "chosen": size}
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(report)


if __name__ == "__main__":
    main()
