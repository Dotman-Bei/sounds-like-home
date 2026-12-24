"""Join all committed results into the one file that the Results page shows."""

import json
from datetime import UTC, datetime
from pathlib import Path

from eval import cases, guards
from eval.hits import AI_RULE, RULE
from eval.spellings import summary

RESULTS = Path(__file__).resolve().parent / "results"
OUT = RESULTS / "results.json"
NOTES = RESULTS / "changes_after_lock.json"  # only exists if a real bug forced a change
METHODS = {"ranking": "Our ranking", "fuzzy": "Ordinary fuzzy search", "ai": "The AI model on its own"}
ADMISSIONS = [
    "Case numbers are small. These counts describe these cases and nothing more.",
    "Clues come from news reports, which may have tidied up what the person said. In seven of the new cases the "
    "report prints only the correct spelling, which makes them easier than real life.",
    "The AI model may already have read these published cases.",
    "We knew two things about Saroo Brierley's case before we began: his 14 hours is about 29.8 in the timetable, "
    "and the second place was about an hour away. So the travel and distance settings were not chosen blind for "
    "that case.",
    "OpenStreetMap gained Ganesh Talai, his neighbourhood, in February 2017, after the film.",
    "While planning, three names from his case were used in a speed test of the search. No ranking was seen, and "
    "the search size was then set from spelling data only.",
    "The held-out spelling test was run once by mistake during planning, before the settings were locked. The sound "
    "model was not changed afterwards. Pairs that share a spelling with the fitting pairs were then taken out of the test.",
    "Many spelling pairs in GeoNames are two different names for one place. No search by sound can match those.",
    "The mishearings were written by an AI model, not by people.",
    "The Hindi and Bengali example notes were written by an AI model and nobody has checked them.",
]


def claim(ranking: int, ai: int, count: int) -> dict:
    """The sentence we may use, fixed before any new case was run."""
    if count < 4:
        outcome, text = "too_few", "Too few cases to compare our ranking with the AI model."
    elif ranking - ai >= 2:
        outcome = "ranking_ahead"
        text = (f"On {count} new cases, our ranking put the right area in its first ten lines {ranking} times, and "
                f"the AI model on its own did so {ai} times. This is a count for these cases only.")
    elif ai - ranking >= 2:
        outcome = "ai_ahead"
        text = (f"On {count} new cases, the AI model on its own did better: {ai} right in ten guesses, against "
                f"{ranking} for our ranking. We do not claim better accuracy. Our ranking shows its evidence and "
                "works without AI.")
    else:
        outcome = "level"
        text = (f"On {count} new cases, our ranking did about the same as the AI model on its own: {ranking} "
                f"against {ai} in the first ten. Our ranking shows its evidence and works without AI.")
    return {"outcome": outcome, "text": text, "ranking": ranking, "ai": ai, "cases": count}


def read(name: str) -> dict | None:
    path = RESULTS / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def case_row(case: cases.Case, row: dict, ai: dict | None) -> dict:
    home = case.raw["home"]
    return {
        "id": case.id, "title": case.title, "note": case.raw["note"],
        "clues": [{"kind": clue.kind, "names": list(clue.names), "hours": clue.hours, "text": clue.quote or None}
                  for clue in case.clues],
        "home": {key: home[key] for key in ("name", "sub_district", "district", "state", "position")},
        "sources": [{key: source[key] for key in ("publisher", "date", "url")} for source in case.raw["sources"]],
        "ranks": {"ranking": row["ranking"], "fuzzy": row["fuzzy"],
                  "ai": None if ai is None else {"rank": ai["rank"], "guesses": len(ai["guesses"]),
                                                 "problem": ai["problem"]}},
    }


def group(name: str, title: str, counted: bool, ai_rows: list[dict] | None) -> dict:
    found, chosen = read(name), cases.load(name)
    if [row["id"] for row in found["cases"]] != [case.id for case in chosen]:
        raise SystemExit(f"{name}: the results do not match the committed list of cases")
    ai = {row["id"]: row for row in ai_rows or []}
    rows = [case_row(case, row, ai.get(case.id)) for case, row in zip(chosen, found["cases"])]
    totals = [{"method": method, "title": METHODS[method], "view": view,
               **summary([row["ranks"][method][view] for row in rows])}
              for method in ("ranking", "fuzzy") for view in ("folded", "unfolded")]
    if ai_rows is not None:
        totals.append({"method": "ai", "title": METHODS["ai"], "view": "guesses",
                       **{**summary([row["ranks"]["ai"]["rank"] for row in rows]), "top50": None}})
    return {"id": name, "title": title, "counted": counted, "cases": rows, "totals": totals}


def spelling_test(name: str, title: str, note: str) -> dict:
    found = read(name)
    methods = [{"method": method, "title": label, **found["methods"][method]}
               for method, label in (("sound", "Our sound-alike model"), ("fuzzy", METHODS["fuzzy"]))]
    return {"id": name, "title": title, "note": note, "count": found["count"], "methods": methods}


def build() -> dict:
    lock = guards.require_lock()
    guards.require_results(["tuning", "new", "ai_new", "model_check", "spellings", "mishearings", "lion"])
    old = [name for name in ("new", "ai_new", "spellings", "mishearings", "lion") if read(name)["lock"] != lock]
    if old:
        raise SystemExit("run these again, they were made under another lock: " + ", ".join(old))
    ai_new, checked, lion = read("ai_new"), read("model_check"), read("lion")
    tuned = next(entry["cases"] for entry in checked["alone"] if entry["model"] == ai_new["model"])
    groups = [group("new", "New cases, run after the settings were locked", True, ai_new["cases"]),
              group("tuning", "Tuning cases, used to choose the settings", False, tuned),
              group("lion", "Saroo Brierley", False, None)]
    ours = next(total for total in groups[0]["totals"] if total["method"] == "ranking" and total["view"] == "folded")
    alone = next(total for total in groups[0]["totals"] if total["method"] == "ai")
    return {
        "made_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "lock": lock,
        "changes_after_lock": json.loads(NOTES.read_text(encoding="utf-8")) if NOTES.exists() else [],
        "claim": claim(ours["top10"], alone["top10"], len(groups[0]["cases"])),
        "hit_rule": f"{RULE} {AI_RULE}",
        "ai_model": ai_new["model"],
        "searched": lion["searched"],
        "groups": groups,
        "lion_stations": lion["stations"],
        "spelling_tests": [
            spelling_test("spellings", "Held-out spellings",
                          "Another spelling goes in; does the main name come out near the top?"),
            spelling_test("mishearings", "Mishearings written by an AI model",
                          "A mishearing goes in; does the right name come out near the top?"),
        ],
        "admissions": ADMISSIONS,
    }


def main() -> None:
    body = build()
    OUT.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("published:", body["claim"]["text"])


if __name__ == "__main__":
    main()
