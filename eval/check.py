"""Check that one evaluation step was finished and written down. It never runs a step again.

uv run python -X utf8 -m eval.check tuning|choose|lock|new|ai_new|spellings|lion|results

Prints PASS, or stops with what is missing. It says nothing about whether a result is good.
"""

import json
import sys
from pathlib import Path

from eval import cases, guards

RESULTS = Path(__file__).resolve().parent / "results"
SPELLINGS = Path(__file__).resolve().parent / "spellings"
ANSWERED = {None, "bad-answer", "too-long"}  # the model did reply
REFUSED = {"http-400", "http-404", "http-422"}  # the model does not exist or does not take this kind of request


def expect(ok: bool, problem: str) -> None:
    if not ok:
        raise SystemExit(f"FAIL: {problem}")


def read(path: Path) -> dict:
    expect(path.exists(), f"{path.name} has not been written")
    return json.loads(path.read_text(encoding="utf-8"))


def is_fault(problem: str | None) -> bool:
    """A technical fault, such as a lost connection or a busy service. It says nothing about the model."""
    return problem not in ANSWERED | REFUSED


def every_case(name: str, rows: list[dict]) -> None:
    expect([row["id"] for row in rows] == [case.id for case in cases.load(name)],
           f"the results do not match the committed list of {name} cases")


def locked(body: dict) -> None:
    expect(body.get("lock") == guards.require_lock(), "this was not run with the committed lock")


def tuning() -> None:
    every_case("tuning", read(RESULTS / "tuning.json")["cases"])


def choose() -> None:
    chosen = read(guards.ROOT / "settings/ai.json")
    expect(all(chosen.get(key) for key in ("reader", "alone", "alone_effort")), "a model was not chosen")
    tried = {entry["model"]: entry for entry in read(RESULTS / "model_check.json")["alone"]}
    every_case("tuning", tried[chosen["alone"]]["cases"])


def lock() -> None:
    read(guards.ROOT / guards.LOCK)
    expect(guards.changed_since_lock() == [], "a locked file was changed")


def new() -> None:
    body = read(RESULTS / "new.json")
    locked(body)
    every_case("new", body["cases"])


def ai_new() -> None:
    body, heard = read(RESULTS / "ai_new.json"), read(SPELLINGS / "misheard.json")
    locked(body)
    every_case("new", body["cases"])
    faults = [row["id"] for row in body["cases"] if row["problem"] not in ANSWERED]
    expect(not faults, "no answer because of a technical fault: " + ", ".join(faults))
    expect(len(heard["pairs"]) >= 80, "too few mishearings were written")


def spellings() -> None:
    for name in ("spellings", "mishearings"):
        body = read(RESULTS / f"{name}.json")
        locked(body)
        expect(set(body["methods"]) == {"sound", "fuzzy"} and body["count"] >= 80, f"{name} is not complete")


def lion() -> None:
    body = read(RESULTS / "lion.json")
    locked(body)
    every_case("lion", body["cases"])
    expect(len(body["stations"]["rank_after_each_clue"]) == len(cases.load("lion")[0].clues), "a step is missing")


def results() -> None:
    body = read(RESULTS / "results.json")
    locked(body)
    expect([group["id"] for group in body["groups"]] == ["new", "tuning", "lion"], "a group is missing")
    expect(bool(body["claim"]["text"] and body["admissions"]), "the claim or the admissions are missing")


STEPS = {"tuning": tuning, "choose": choose, "lock": lock, "new": new, "ai_new": ai_new, "spellings": spellings,
         "lion": lion, "results": results}


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in STEPS:
        raise SystemExit(__doc__)
    STEPS[sys.argv[1]]()
    print("PASS")


if __name__ == "__main__":
    main()
