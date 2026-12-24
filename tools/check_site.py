"""Check a running copy of the app, on this computer or online.

uv run python -X utf8 -m tools.check_site docs/gates/test-deploy.json
uv run python -X utf8 -m tools.check_site docs/gates/deployment.json --pages --ai

The file holds {"url": "https://..."}, or {"url": null, "problem": "why"} if the deployment was given up.
Prints PASS, or stops with what went wrong. --ai uses up one AI call.
"""

import json
import sys
import time
from pathlib import Path

import httpx

CLUES = [{"id": "a", "kind": "name", "names": ["Rampoor", "Rampura"], "hours": None},
         {"id": "b", "kind": "travel", "names": ["Delhi"], "hours": 10}]
STATIONS = 8697
SLOWEST = 5.0  # seconds for one ranking, sent over the network
PAGES = ("/", "/story", "/results", "/about")


def expect(ok: bool, problem: str) -> None:
    if not ok:
        raise SystemExit(f"FAIL: {problem}")


def check(client: httpx.Client, pages: bool, ai: bool) -> dict:
    found = {}
    started = time.perf_counter()
    stations = client.get("/api/stations")
    found["first_answer_seconds"] = round(time.perf_counter() - started, 1)
    expect(stations.status_code == 200, f"stations answered {stations.status_code}")
    expect(len(stations.json()["names"]) == STATIONS, "the number of stations is wrong")
    started = time.perf_counter()
    ranked = client.post("/api/rank", json={"clues": CLUES})
    found["rank_seconds"] = round(time.perf_counter() - started, 2)
    expect(ranked.status_code == 200 and len(ranked.json()["lines"]) == 10, "the ranking did not return ten lines")
    expect(found["rank_seconds"] <= SLOWEST, f"one ranking took {found['rank_seconds']} seconds")
    expect("Rampoor" not in client.post("/api/rank", json={"clues": [{"names": ["Rampoor"]}]}).text,
           "an error message repeats what was typed")
    health = client.get("/api/health").json()
    found["ai"] = health["ai"]
    if pages:
        for path in PAGES:
            page = client.get(path)
            expect(page.status_code == 200 and "<html" in page.text.lower(), f"the page {path} is missing")
        expect(client.get("/api/results").status_code == 200, "the results are missing")
    if ai:
        expect(health["ai"], "AI reading is off: check the key and the counter")
        notes = client.get("/api/examples").json()[0]["text"]
        read = client.post("/api/read-notes", json={"notes": notes})
        expect(read.status_code == 200 and len(read.json()["clues"]) >= 2, "the example notes were not read")
    return found


def main() -> None:
    options = set(sys.argv[2:])
    if len(sys.argv) < 2 or options - {"--pages", "--ai"}:
        raise SystemExit(__doc__)
    record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if record["url"] is None:  # a deployment that was given up is written down, and does not stop the build
        expect(len(record.get("problem", "")) >= 20, "write down why there is no deployment")
        print("PASS: recorded as not deployed")
        return
    with httpx.Client(base_url=record["url"], timeout=70, follow_redirects=True) as client:
        print(json.dumps(check(client, "--pages" in options, "--ai" in options)))
    print("PASS")


if __name__ == "__main__":
    main()
