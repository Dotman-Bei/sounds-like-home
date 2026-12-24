import json

import pytest

from eval import cases, guards, publish

LOCK = {"commit": "a" * 40, "time": "2026-12-24T10:00:00+01:00"}


def ranked(chosen, place):
    row = {"folded": place, "unfolded": place, "first": "Somewhere"}
    return [{"id": case.id, "ranking": row, "fuzzy": {**row, "folded": None}} for case in chosen]


def guessed(chosen, place):
    return [{"id": case.id, "guesses": [{}] * 10, "problem": None, "seconds": 1.0, "rank": place} for case in chosen]


@pytest.fixture
def results(tmp_path, monkeypatch):
    """Invented results in the real file formats."""
    monkeypatch.setattr(publish, "RESULTS", tmp_path)
    monkeypatch.setattr(publish, "NOTES", tmp_path / "changes_after_lock.json")
    monkeypatch.setattr(guards, "require_lock", lambda: LOCK)
    monkeypatch.setattr(guards, "require_results", lambda names: None)
    new, tuning, lion = (cases.load(name) for name in ("new", "tuning", "lion"))
    score = {"top1": 1, "top10": 2, "top50": 3}
    spelling = {"lock": LOCK, "count": 5, "methods": {"sound": score, "fuzzy": score}}
    files = {
        "new": {"lock": LOCK, "cases": ranked(new, 3)}, "tuning": {"cases": ranked(tuning, 1)},
        "ai_new": {"lock": LOCK, "model": "big", "cases": guessed(new, None)},
        "model_check": {"alone": [{"model": "other", "cases": []}, {"model": "big", "cases": guessed(tuning, 1)}]},
        "spellings": spelling, "mishearings": spelling,
        "lion": {"lock": LOCK, "cases": ranked(lion, 40), "searched": {"stations": 4, "places": 9},
                 "stations": {"rank": 2, "share": 0.1, "first": "Somewhere", "rank_after_each_clue": [3, 2, 2]}},
    }
    for name, body in files.items():
        (tmp_path / f"{name}.json").write_text(json.dumps(body), encoding="utf-8")
    return tmp_path


def test_only_the_new_cases_are_counted_in_the_claim(results):
    body = publish.build()
    assert body["claim"]["outcome"] == "ranking_ahead"
    assert (body["claim"]["ranking"], body["claim"]["ai"], body["claim"]["cases"]) == (18, 0, 18)
    assert [(group["id"], group["counted"]) for group in body["groups"]] == [("new", True), ("tuning", False), ("lion", False)]


def test_ranks_are_shown_folded_and_unfolded_and_the_lion_case_has_no_ai_row(results):
    new, _, lion = publish.build()["groups"]
    assert [(total["method"], total["view"]) for total in new["totals"]] == [
        ("ranking", "folded"), ("ranking", "unfolded"), ("fuzzy", "folded"), ("fuzzy", "unfolded"), ("ai", "guesses")]
    assert new["totals"][-1]["top50"] is None  # it only gets ten guesses
    assert lion["cases"][0]["ranks"]["ai"] is None and len(lion["totals"]) == 4


def test_every_admission_and_the_hit_rule_are_published(results):
    body = publish.build()
    assert "30 km" in body["hit_rule"] and "sub-district" in body["hit_rule"]
    text = " ".join(body["admissions"])
    for words in ("already have read", "29.8", "February 2017", "nobody has checked", "run once by mistake"):
        assert words in text
    assert body["changes_after_lock"] == []


def test_a_dropped_case_stops_publishing(results):
    path = results / "new.json"
    body = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**body, "cases": body["cases"][1:]}), encoding="utf-8")
    with pytest.raises(SystemExit, match="do not match"):
        publish.build()


def test_a_result_from_an_older_lock_stops_publishing(results):
    path = results / "spellings.json"
    body = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**body, "lock": {**LOCK, "commit": "b" * 40}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="another lock: spellings"):
        publish.build()


@pytest.mark.parametrize(("ranking", "ai", "count", "outcome"), [
    (3, 0, 3, "too_few"), (9, 7, 18, "ranking_ahead"), (8, 7, 18, "level"), (7, 8, 18, "level"), (5, 7, 18, "ai_ahead"),
])
def test_what_we_may_claim_was_fixed_in_advance(ranking, ai, count, outcome):
    result = publish.claim(ranking, ai, count)
    assert result["outcome"] == outcome
    assert "better" not in result["text"] or outcome == "ai_ahead"
