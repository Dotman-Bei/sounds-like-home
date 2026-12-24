import json
import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from slh.adaption import AIUnavailable
from slh.quota import CounterDown, MemoryCounter, Quota
from slh.reader import MAX_NOTES
from slh.server import Holder, create_app, page_file
from tests import small

NOTES = "Zebedee says the village is Tamsole, near Birpat."
FOUND = {"clues": [{"kind": "name", "names": ["Tamsole"], "hours": None, "quote": "the village is Tamsole"},
                   {"kind": "near", "names": ["Birpat"], "hours": None, "quote": "near Birpat"}]}
GUESSED = {"guesses": [{"place": "Neelgaon", "district": "Eastdist", "state": "Upland"}] * 5}
NAME = {"id": "c1", "kind": "name", "names": ["Tamsole"], "hours": None}
TRAIN = {"id": "c2", "kind": "travel", "names": ["Kolvihar"], "hours": 9}


class FakeAI:
    ready = True

    def __init__(self, *answers):
        self.answers, self.calls = list(answers), 0

    def ask(self, *arguments, **options):
        self.calls += 1
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def start(tmp_path):
    def make(ai=None, quota=None, load=small.engine, outcome=None, wait=10.0):
        results = tmp_path / "results.json"
        if outcome:
            results.write_text(json.dumps({"claim": {"outcome": outcome}}), encoding="utf-8")
        app = create_app(Holder(load, wait), ai or FakeAI(), quota or Quota(MemoryCounter()), pages=tmp_path / "dist",
                         results=results, ai_settings=tmp_path / "ai.json")
        return TestClient(app, raise_server_exceptions=False)

    return make


def test_typed_clues_are_ranked_without_any_ai(start):
    ai = FakeAI()
    body = start(ai).post("/api/rank", json={"clues": [NAME, TRAIN]}).json()
    assert body["lines"][0]["place"]["name"].startswith("Tamsol") and body["searched"] == 14
    assert [item["clue_id"] for item in body["lines"][0]["evidence"]] == ["c1", "c2"]
    assert "weights" not in body and ai.calls == 0


def test_a_station_search_returns_one_weight_for_each_station(start):
    client = start()
    body = client.post("/api/rank", json={"clues": [NAME], "scope": "stations"}).json()
    stations = client.get("/api/stations").json()
    assert body["searched"] == len(body["weights"]) == len(stations["names"]) == len(stations["lat"]) == 4
    assert stations["codes"][0] == "TML"


def test_notes_become_clues_and_use_up_one_call(start):
    ai = FakeAI(FOUND)
    body = start(ai).post("/api/read-notes", json={"notes": NOTES}).json()
    assert [clue["id"] for clue in body["clues"]] == ["c1", "c2"]
    assert body["left_today"] == 299 and body["dropped"] == 0 and ai.calls == 1


def test_the_ai_guess_is_added_only_when_the_published_result_says_so(start):
    assert len(start(FakeAI(FOUND), outcome="ranking_ahead").post("/api/read-notes", json={"notes": NOTES}).json()["clues"]) == 2
    body = start(FakeAI(FOUND, GUESSED), outcome="level").post("/api/read-notes", json={"notes": NOTES}).json()
    guess = body["clues"][-1]
    assert (guess["kind"], guess["names"], body["left_today"]) == ("guess", ["Neelgaon, Eastdist, Upland"] * 3, 298)
    failed = start(FakeAI(FOUND, AIUnavailable("network")), outcome="ai_ahead").post("/api/read-notes", json={"notes": NOTES})
    assert failed.status_code == 200 and len(failed.json()["clues"]) == 2


@pytest.mark.parametrize(("ai", "quota", "status", "code"), [
    (FakeAI(AIUnavailable("http-500")), None, 503, "ai_unavailable"),
    (FakeAI(), Quota(MemoryCounter(), limit=0), 429, "daily_limit"),
])
def test_when_ai_reading_stops_typed_clues_still_work(start, ai, quota, status, code):
    client = start(ai, quota)
    reply = client.post("/api/read-notes", json={"notes": NOTES})
    assert (reply.status_code, reply.json()["error"]["code"]) == (status, code)
    assert "type clues by hand" in reply.json()["error"]["message"]
    assert client.post("/api/rank", json={"clues": [NAME]}).status_code == 200


def test_a_broken_counter_or_a_missing_key_stops_ai_calls(start):
    class Broken(MemoryCounter):
        def add(self, day):
            raise CounterDown

    ai = FakeAI(FOUND)
    assert start(ai, Quota(Broken())).post("/api/read-notes", json={"notes": NOTES}).status_code == 503
    ai.ready = False
    client = start(ai)
    assert client.post("/api/read-notes", json={"notes": NOTES}).status_code == 503
    assert client.get("/api/health").json()["ai"] is False and ai.calls == 0


@pytest.mark.parametrize("body", [
    {"clues": [{**NAME, "names": ["Zebedee" * 40]}]}, {"clues": [{**NAME, "note": "Zebedee"}]},
    {"clues": [{**TRAIN, "hours": None, "names": ["Zebedee"]}]}, {"clues": [NAME, {**NAME, "names": ["Zebedee"]}]},
    {"clues": [{**NAME, "kind": "Zebedee"}]}, {"clues": [NAME], "scope": "Zebedee"}, {"clues": [{**NAME, "id": f"c{number}"} for number in range(26)]},
])
def test_error_messages_never_repeat_what_was_typed(start, body):
    reply = start().post("/api/rank", json=body)
    assert reply.status_code == 422 and reply.json()["error"]["code"] == "invalid" and "Zebedee" not in reply.text


def test_long_notes_are_refused_before_any_call(start):
    ai = FakeAI()
    client = start(ai)
    for notes in ("x" * (MAX_NOTES + 1), "x" * 50_000):
        reply = client.post("/api/read-notes", json={"notes": notes})
        assert (reply.status_code, reply.json()["error"]["code"]) == (413, "too_long")
    assert client.post("/api/read-notes", content=iter([b"{}"])).status_code == 413  # no stated length
    assert client.post("/api/read-notes", json={"notes": "  "}).status_code == 422 and ai.calls == 0


def test_nothing_typed_reaches_the_logs(start, caplog):
    caplog.set_level(logging.DEBUG)
    client = start(FakeAI(AIUnavailable("http-500"), RuntimeError(NOTES)))
    assert client.post("/api/read-notes", json={"notes": NOTES}).status_code == 503
    assert client.post("/api/read-notes", json={"notes": NOTES}).status_code == 500
    client.post("/api/rank", json={"clues": [{**NAME, "names": ["Zebedee"]}]})
    own = [record.getMessage() for record in caplog.records]
    assert any("RuntimeError at /api/read-notes" in line for line in own)
    assert not any("Zebedee" in line or "Tamsole" in line for line in own) and "Zebedee" not in caplog.text


def test_it_says_when_the_data_is_still_loading(start):
    def fail():
        raise OSError("no data")

    client = start(load=fail, wait=0.2)
    assert client.get("/api/health").json()["ready"] is False
    reply = client.post("/api/rank", json={"clues": [NAME]})
    assert (reply.status_code, reply.json()["error"]["code"]) == (503, "loading")


def test_story_examples_and_results(start, tmp_path):
    client = start()
    story = client.get("/api/story").json()
    assert len(story["steps"]) == 3 and "8,697 railway stations" in story["searching"]
    assert "not endorsed" in story["credit"]["text"]
    assert len(client.get("/api/examples").json()) == 3
    assert client.get("/api/results").json()["error"]["code"] == "no_results"
    (tmp_path / "results.json").write_text('{"claim": {"outcome": "level"}}', encoding="utf-8")
    assert client.get("/api/results").json()["claim"]["outcome"] == "level"


@pytest.mark.parametrize("path", ["\\\\host\\share", "/host/share", "C:/Windows/win.ini", "a\0b", ""])
def test_odd_addresses_never_reach_the_disk(path, tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "resolve", lambda self: pytest.fail("the disk was used"))
    assert page_file(tmp_path, path) is None


def test_pages_are_served_with_a_fallback_and_nothing_outside_the_folder(start, tmp_path):
    client = start()
    assert "not built yet" in client.get("/").text
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist/index.html").write_text("the page", encoding="utf-8")
    (tmp_path / "dist/app.js").write_text("the script", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    assert client.get("/story").text == "the page" and client.get("/app.js").text == "the script"
    assert "secret" not in client.get("/%2e%2e/secret.txt").text
    assert client.get("/api/nothing").status_code == 404
    assert client.get("/%5C%5Chost%5Cshare").text == "the page"
    reply = client.get("/api/health")
    assert reply.headers["cache-control"] == "no-store" and reply.headers["referrer-policy"] == "no-referrer"
