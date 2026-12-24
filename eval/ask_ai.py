"""The steps that call the AI models. They need ADAPTION_API_KEY and are run with the builder's go-ahead.

uv run python -X utf8 -m eval.ask_ai choose   (tuning cases and the example notes only)
uv run python -X utf8 -m eval.ask_ai new      (after the settings lock)
"""

import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from eval import cases, guards
from eval.check import ANSWERED, is_fault
from eval.hits import guess_hits
from slh import reader
from slh.adaption import Adaption, AIUnavailable
from slh.guesser import ask_for_guesses
from slh.guesses import Locator
from slh.places import GEONAMES, Places, load
from slh.settings import FOLDER, SOUND, Settings
from slh.sound import SoundModel
from slh.text import normalise

RESULTS = Path(__file__).resolve().parent / "results"
NEW = RESULTS / "ai_new.json"
MISHEARD = Path(__file__).resolve().parent / "spellings" / "misheard.json"
AI = FOLDER / "ai.json"
ALONE = ["glm-5.2", "qwen3.5-397b"]  # the most expensive model listed, then the fallback
EFFORT = "high"
MISHEARING_MODEL = "glm-5.3-flash"
AT_ONCE = 4
PASSES = 3
MISHEARINGS, BATCH = 100, 10
MISHEARING_SYSTEM = """A person in India says the name of a village or town out loud. A listener who has never \
heard of the place writes down what they think they heard, in Latin letters.
For each name, write one realistic mishearing: sounds confused, dropped, added or swapped, as happens with a \
child, a strong accent or a noisy room. Do not repeat the name unchanged, and do not explain."""
MISHEARING_SCHEMA = {
    "type": "object",
    "properties": {
        "answers": {
            "type": "array",
            "items": {"type": "object",
                      "properties": {"name": {"type": "string"}, "heard": {"type": "string"}},
                      "required": ["name", "heard"], "additionalProperties": False},
        }
    },
    "required": ["answers"],
    "additionalProperties": False,
}


def save(path: Path, body: dict) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def refuse_lion(chosen: list[cases.Case]) -> list[cases.Case]:
    """The Lion case never goes to an AI model: it has very likely read the story."""
    lion = {normalise(name) for case in cases.load("lion") for clue in case.clues for name in clue.names}
    for case in chosen:
        if case.id == "lion" or lion & {normalise(name) for clue in case.clues if clue.kind in ("name", "near")
                                        for name in clue.names}:
            raise guards.NotAllowed("The Lion case must never be sent to an AI model.")
    return chosen


def guess_case(client: Adaption, model: str, case: cases.Case) -> dict:
    started = time.perf_counter()
    try:
        guesses, problem = ask_for_guesses(client, model, list(case.clues), EFFORT), None
    except AIUnavailable as error:
        guesses, problem = [], error.reason
    return {"id": case.id, "guesses": guesses, "problem": problem, "seconds": round(time.perf_counter() - started, 1)}


def guess_all(client: Adaption, model: str, chosen: list[cases.Case], earlier: list[dict] = ()) -> list[dict]:
    """One answer for each case. A case without a usable answer is asked again, up to three times in all.

    `earlier` holds rows from a run that a technical fault cut short. Every answer in it is kept.
    """
    rows = {row["id"]: row for row in earlier if row["problem"] in ANSWERED}
    kept = set(rows)
    refuse_lion(chosen)
    for _ in range(PASSES):
        waiting = [case for case in chosen
                   if case.id not in kept and (case.id not in rows or rows[case.id]["problem"])]
        with ThreadPoolExecutor(AT_ONCE) as pool:
            rows |= {row["id"]: row for row in pool.map(lambda case: guess_case(client, model, case), waiting)}
    return [rows[case.id] for case in chosen]


def judge(rows: list[dict], chosen: list[cases.Case], places: Places) -> list[dict]:
    """Add the position of the first guess that is a hit."""
    locator = Locator(places, SoundModel.load(SOUND), Settings.load().known_name)
    homes = {case.id: case.home for case in chosen}
    for row in rows:
        row["rank"] = next((number for number, guess in enumerate(row["guesses"], 1)
                            if guess_hits(locator, guess, homes[row["id"]])), None)
    return rows


def stop_on_fault(report: dict, problems: list[str | None]) -> None:
    """A technical fault must never decide which model we use, so stop instead of trying the next model."""
    faults = sorted({problem for problem in problems if is_fault(problem)})
    if faults:
        save(RESULTS / "model_check.json", report)
        raise SystemExit(f"technical fault ({', '.join(faults)}), no model was chosen: run this step again")


def choose() -> None:
    client = Adaption()
    examples = json.loads((Path(reader.__file__).parent / "content" / "examples.json").read_text(encoding="utf-8"))
    report: dict = {"reader": [], "alone": []}
    chosen_reader = None
    for model in reader.MODELS:
        rows = []
        for example in examples:
            try:
                found = reader.read_notes(client, model, example["text"])
                rows.append({"id": example["id"], "clues": len(found.clues), "dropped": found.dropped, "problem": None})
            except AIUnavailable as error:
                rows.append({"id": example["id"], "clues": 0, "dropped": 0, "problem": error.reason})
        report["reader"].append({"model": model, "notes": rows})
        stop_on_fault(report, [row["problem"] for row in rows])
        if all(row["clues"] >= 3 for row in rows):
            chosen_reader = model
            break
    tuning, places, chosen_alone = cases.load("tuning"), load(), None
    for model in ALONE:
        rows = guess_all(client, model, tuning)
        report["alone"].append({"model": model, "cases": judge(rows, tuning, places)})
        stop_on_fault(report, [row["problem"] for row in rows])
        if all(row["problem"] is None and row["guesses"] for row in rows):
            chosen_alone = model
            break
    save(RESULTS / "model_check.json", report)
    if not chosen_reader or not chosen_alone:
        raise SystemExit(f"no usable model: reader={chosen_reader} alone={chosen_alone}; see eval/results/model_check.json")
    save(AI, {"reader": chosen_reader, "alone": chosen_alone, "alone_effort": EFFORT,
              "mishearings": MISHEARING_MODEL})
    print("models chosen:", chosen_reader, "reads notes;", chosen_alone, "guesses alone")


def names_to_mishear(places: Places) -> list[str]:
    """A fixed sample of larger places, leaving out every name used in the published cases."""
    used = {normalise(name) for group in cases.SETS for case in cases.load(group)
            for name in [case.home.name, *case.home.also, *(n for clue in case.clues for n in clue.names)]}
    start, end = int(places.starts[GEONAMES]), int(places.starts[GEONAMES + 1])
    pool = sorted({places.display(place) for place in range(start, end) if places.people[place] >= 5000})
    pool = [name for name in pool if len(normalise(name)) >= 5 and normalise(name) not in used and " " not in name]
    return random.Random(20261224).sample(pool, MISHEARINGS)


def mishear(client: Adaption, names: list[str]) -> list[list[str]]:
    """[right name, what was heard], both normalised."""
    answer = client.ask(MISHEARING_MODEL, MISHEARING_SYSTEM, "\n".join(names), MISHEARING_SCHEMA, timeout=120)
    heard = {normalise(str(item.get("name", ""))): normalise(str(item.get("heard", ""))) for item in answer["answers"]}
    pairs = [[normalise(name), heard.get(normalise(name), "")] for name in names]
    return [pair for pair in pairs if pair[1] and pair[0] != pair[1]]


def mishear_all(client: Adaption, names: list[str]) -> list[list[str]]:
    """All pairs, or a stop when some names could not be asked."""
    batches = [names[start : start + BATCH] for start in range(0, len(names), BATCH)]
    done: dict[int, list[list[str]]] = {}

    def ask(number: int) -> None:
        try:
            done[number] = mishear(client, batches[number])
        except AIUnavailable:
            pass  # asked again in the next pass

    for _ in range(PASSES):
        with ThreadPoolExecutor(AT_ONCE) as pool:
            list(pool.map(ask, [number for number in range(len(batches)) if number not in done]))
    if len(done) < len(batches):
        raise SystemExit("the mishearings are not complete because of a technical fault: run this step again")
    return [pair for number in range(len(batches)) for pair in done[number]]


def new() -> None:
    lock = guards.require_lock()
    client, chosen, places = Adaption(), cases.load("new"), load()
    model = json.loads(AI.read_text(encoding="utf-8"))["alone"]
    before = json.loads(NEW.read_text(encoding="utf-8")) if NEW.exists() else {}
    earlier = before["cases"] if before.get("lock") == lock else []
    rows = judge(guess_all(client, model, chosen, earlier), chosen, places)
    save(NEW, {"set": "new", "model": model, "effort": EFFORT, "lock": lock, "cases": rows})
    if not MISHEARD.exists():  # once written, the mishearings stay as they are
        names = names_to_mishear(places)
        save(MISHEARD, {"written_by": MISHEARING_MODEL, "asked": len(names), "pairs": mishear_all(client, names)})
    failed = [row["id"] for row in rows if row["problem"]]
    print(f"AI alone answered {len(rows) - len(failed)} of {len(rows)} cases; the mishearings are written")


if __name__ == "__main__":
    steps = {"choose": choose, "new": new}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(__doc__)
    steps[sys.argv[1]]()
