"""Choose the ranking settings on the six tuning cases, trying a small fixed grid.

Only settings that these cases can inform are tried. No tuning case has a train journey, so the travel
settings keep their defaults.
"""

import itertools
import json
import math
from dataclasses import replace
from pathlib import Path

from eval import cases
from eval.hits import hit_places
from slh.engine import Engine
from slh.places import load
from slh.settings import SOUND, Settings
from slh.sound import SoundModel

RESULTS = Path(__file__).resolve().parent / "results"
GRID = {"name_decay": [0.5, 0.7, 1.0], "wrong_region": [0.2, 0.3, 0.5], "near_km": [10.0, 15.0, 25.0]}
START = Settings()


def loss(found: list[int | None], places: int) -> float:
    """Average size of the rank on a doubling scale. Lower is better."""
    return sum(math.log2(rank or places) for rank in found) / len(found)


def main() -> None:
    size = json.loads((RESULTS / "search_size.json").read_text(encoding="utf-8"))["chosen"]
    start = replace(START, candidates=size)
    places, model = load(), SoundModel.load(SOUND)
    engine = Engine(places, model, start)
    tuning = cases.load("tuning")
    hits = {case.id: hit_places(places, case.home) for case in tuning}
    tried = []
    for values in itertools.product(*GRID.values()):
        settings = replace(start, **dict(zip(GRID, values)))
        engine.scorer.settings = engine.shortlister.settings = settings
        found = [engine.rank(list(case.clues), "places").position(hits[case.id]) for case in tuning]
        far = sum(getattr(settings, key) != getattr(start, key) for key in GRID)
        tried.append((round(loss(found, len(places)), 3), far, settings, found))
    best = min(tried, key=lambda row: row[:2])  # ties go to the settings closest to the starting ones
    best[2].save()
    report = {"chosen_on": "tuning cases only", "cases": [case.id for case in tuning],
              "tried": [{**{key: getattr(row[2], key) for key in GRID}, "loss": row[0], "ranks": row[3]}
                        for row in tried]}
    (RESULTS / "tuning_search.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("chosen", {key: getattr(best[2], key) for key in GRID}, "ranks", best[3])


if __name__ == "__main__":
    main()
