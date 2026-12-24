"""The page types in web/src/data/types.ts must have exactly the keys that the server sends."""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from eval import publish
from slh.quota import MemoryCounter, Quota
from slh.server import Holder, create_app
from tests import small
from tests.test_publish import results  # noqa: F401  (a fixture with invented results)
from tests.test_server import FOUND, NAME, NOTES, FakeAI

TYPES = (Path(__file__).resolve().parent.parent / "web/src/data/types.ts").read_text(encoding="utf-8")


def keys(interface: str) -> set[str]:
    """The top-level keys of one exported interface, without the optional ones."""
    body = re.search(rf"export interface {interface} \{{\n(.*?)\n\}}", TYPES, re.S)
    assert body, f"no interface called {interface}"
    return set(re.findall(r"^  (\w+):", body.group(1), re.M))


@pytest.fixture(scope="module")
def client():
    folder = Path(__file__).resolve().parent
    app = create_app(Holder(small.engine), FakeAI(FOUND), Quota(MemoryCounter()), results=folder / "none.json",
                     ai_settings=folder / "none.json")
    return TestClient(app)


def test_the_shortlist_matches_the_page_types(client):
    body = client.post("/api/rank", json={"clues": [{**NAME, "names": ["Nilgaon"]}]}).json()
    assert set(body) == keys("Shortlist")
    line = body["lines"][0]
    assert set(line) == keys("Line") and set(line["place"]) == keys("Place")
    assert set(line["evidence"][0]) == keys("Evidence")
    assert set(body["next_question"]) == keys("NextQuestion")
    folded = [place for line in body["lines"] for place in line["folded"]]
    assert folded and set(folded[0]) == keys("FoldedPlace")
    assert set(client.post("/api/rank", json={"clues": [NAME], "scope": "stations"}).json()) == keys("Shortlist") | {"weights"}


def test_the_other_answers_match_the_page_types(client):
    assert set(client.get("/api/stations").json()) == keys("Stations")
    assert set(client.get("/api/health").json()) == keys("Health")
    assert set(client.get("/api/story").json()) == keys("Story")
    assert set(client.get("/api/examples").json()[0]) == keys("Example")
    read = client.post("/api/read-notes", json={"notes": NOTES}).json()
    assert set(read) == keys("NotesReading") and set(read["clues"][0]) == keys("Clue")


def test_the_results_match_the_page_types(results):  # noqa: F811
    body = json.loads(json.dumps(publish.build()))
    assert set(body) == keys("Results")
    group = body["groups"][0]
    assert set(group) == keys("CaseGroup") and set(group["cases"][0]) == keys("CaseResult")
    assert set(group["cases"][0]["ranks"]["ranking"]) == keys("MethodRanks")
    assert set(group["totals"][0]) == keys("GroupTotal")
    assert set(body["spelling_tests"][0]) == keys("SpellingTest")
