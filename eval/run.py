"""Run the evaluation, one step at a time and in a fixed order.

uv run python -X utf8 -m eval.run tuning|lock|new|spellings|mishearings|lion
"""

import json
import sys
from pathlib import Path

import numpy as np

from eval import cases, guards, spellings
from eval.measure import run_case
from slh.engine import Engine

RESULTS = Path(__file__).resolve().parent / "results"
MISHEARD = Path(__file__).resolve().parent / "spellings" / "misheard.json"


def write(name: str, body: dict) -> None:
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{name}.json").write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                          newline="\n")


def run_cases(name: str, lock: dict | None) -> None:
    engine = Engine.load()
    rows = [run_case(engine, case) for case in cases.load(name)]
    write(name, {"set": name, "lock": lock, "searched": len(engine.places), "cases": rows})
    for row in rows:
        print(row["id"], "ranking", row["ranking"]["folded"], "fuzzy", row["fuzzy"]["folded"])


def tuning() -> None:
    run_cases("tuning", None)


def lock() -> None:
    print("locked at", guards.write_lock()["locked_at"])


def new() -> None:
    run_cases("new", guards.require_lock())


def held_out() -> None:
    found = guards.require_lock()
    guards.require_results(["new"])
    write("spellings", {"lock": found, **spellings.measure(spellings.held_out())})
    print("held-out spellings done")


def mishearings() -> None:
    found = guards.require_lock()
    if guards.committed(MISHEARD.relative_to(guards.ROOT)) is None:
        raise guards.NotAllowed("Commit eval/spellings/misheard.json before scoring it.")
    pairs = [tuple(pair) for pair in json.loads(MISHEARD.read_text(encoding="utf-8"))["pairs"]]
    write("mishearings", {"lock": found, **spellings.measure(pairs)})
    print("mishearings done")


def lion() -> None:
    found = guards.require_lock()
    guards.require_results(["new", "ai_new", "spellings", "mishearings"])
    engine = Engine.load()
    case = cases.load("lion")[0]
    places = run_case(engine, case)
    ranking = engine.rank(list(case.clues), "stations")
    station = engine.places.codes.all().index(case.raw["station_code"])
    wanted = np.array([station])
    steps = [engine.rank(list(case.clues[: size + 1]), "stations") for size in range(len(case.clues))]
    write("lion", {"lock": found, "searched": {"stations": ranking.count, "places": len(engine.places)},
                   "cases": [places],
                   "stations": {"rank": ranking.position(wanted), "share": round(ranking.share(station), 4),
                                "first": engine.describe(int(ranking.order[0]))["name"],
                                "rank_after_each_clue": [step.position(wanted) for step in steps]}})
    print("the Lion case is done")


STEPS = {"tuning": tuning, "lock": lock, "new": new, "spellings": held_out, "mishearings": mishearings, "lion": lion}


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in STEPS:
        raise SystemExit(__doc__)
    STEPS[sys.argv[1]]()
