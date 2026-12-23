# Deploy and docs Implementation Plan

**Goal:** Put the app online without ever delaying the main build, and write the README that judges read.
**Architecture:** A short test deploy checks size, memory and speed early. The full deploy comes after the pages, with a fixed cut-off. The app always runs fully on a laptop, so nothing depends on the public link.
**Tech Stack:** Python 3.12, uv 0.11.16, Node 22.23.4, npm 10.9.9, Vercel CLI 69.10.0 (run through npx)
**Source spec:** docs/superpowers/specs/2026-12-23-sounds-like-home-design.md

Task numbers run on across all five plans, so "Task 9" means the same task everywhere. All code here was written and tested together before it was put in the plan. Copy it as it is.

- Task 35 may run as soon as the server works. It must not hold up any other task.
- **Tasks 36 and 37 come after the frontend-ui tasks.** Both begin by checking that the pages build.

---

### Task 34: Hosting files and a site check

**Files:**
- Create: `tools/check_site.py`
- Create: `.vercelignore`
- Create: `vercel.json`
- Test: `tests/test_check_site.py`

**Depends on:** Task 1
**Effort:** medium
**Provides:** `tools/check_site.py`
**Requires:** `pyproject.toml`

Tells Vercel which files to upload and not to deploy on every push to GitHub, and adds a check that can be pointed at any running copy of the app.

From earlier tasks, ready to use:

```text
pyproject.toml
```

- [ ] **Step 1: Write the failing test**

Create `tests/test_check_site.py`:

```python
import httpx
import pytest

from tools.check_site import STATIONS, check, main

LINE = {"place": {}}


def site(**changes):
    """A stand-in for the hosted app. `changes` replaces the answer for one address."""
    answers = {
        "/api/stations": httpx.Response(200, json={"names": ["x"] * STATIONS}),
        "/api/rank": httpx.Response(200, json={"lines": [LINE] * 10}),
        "/api/health": httpx.Response(200, json={"ai": True}),
        "/api/results": httpx.Response(200, json={}),
        "/api/examples": httpx.Response(200, json=[{"text": "notes"}]),
        "/api/read-notes": httpx.Response(200, json={"clues": [1, 2]}),
        **changes,
    }
    page = httpx.Response(200, text="<!doctype html><html></html>")
    return httpx.Client(base_url="https://site.example",
                        transport=httpx.MockTransport(lambda request: answers.get(request.url.path, page)))


def test_a_working_site_passes():
    assert check(site(), pages=True, ai=True)["ai"] is True


@pytest.mark.parametrize(("path", "answer", "problem"), [
    ("/api/stations", httpx.Response(503, json={}), "stations answered 503"),
    ("/api/stations", httpx.Response(200, json={"names": ["x"]}), "number of stations"),
    ("/api/rank", httpx.Response(200, json={"lines": []}), "ten lines"),
    ("/api/health", httpx.Response(200, json={"ai": False}), "AI reading is off"),
    ("/api/results", httpx.Response(404, json={}), "results are missing"),
    ("/story", httpx.Response(200, text="The pages are not built yet."), "page /story is missing"),
])
def test_each_fault_is_named(path, answer, problem):
    with pytest.raises(SystemExit, match=problem):
        check(site(**{path: answer}), pages=True, ai=True)


def test_an_error_message_that_repeats_typed_text_is_a_fault():
    ten = httpx.Response(200, json={"lines": [LINE] * 10, "typed": "Rampoor"})
    with pytest.raises(SystemExit, match="repeats what was typed"):
        check(site(**{"/api/rank": ten}), pages=False, ai=False)


def test_a_deployment_that_was_given_up_needs_a_reason(tmp_path, monkeypatch, capsys):
    record = tmp_path / "record.json"
    monkeypatch.setattr("sys.argv", ["check_site", str(record)])
    record.write_text('{"url": null, "problem": "The bundle was over the size limit."}', encoding="utf-8")
    main()
    assert "PASS: recorded as not deployed" in capsys.readouterr().out
    record.write_text('{"url": null}', encoding="utf-8")
    with pytest.raises(SystemExit, match="write down why"):
        main()
```

- [ ] **Step 2: Run it to see it fail**

Run: `uv run python -X utf8 -m pytest tests/test_check_site.py`
Expected: FAIL. The message contains `No module named 'tools.check_site'`.

- [ ] **Step 3: Write `tools/check_site.py`**

Create `tools/check_site.py`:

```python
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
```

- [ ] **Step 4: Write `.vercelignore`**

Create `.vercelignore`:

```text
# Only what the running app needs is uploaded: app.py, slh/, settings/, data/processed/, web/dist/ and
# eval/results/results.json. This file replaces .gitignore for uploads, so web/dist is included.
.git
.venv
.vercel
.env*
.claude
.pytest_cache
__pycache__
node_modules
docs
tests
tools
data/raw
data/sources
eval/*.py
eval/cases
eval/spellings
web/src
web/public
```

- [ ] **Step 5: Write `vercel.json`**

Create `vercel.json`:

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "git": { "deploymentEnabled": false },
  "functions": {
    "app.py": { "maxDuration": 60 }
  }
}
```

- [ ] **Step 6: The gate**

Run: `uv run python -X utf8 -m pytest tests/test_check_site.py`
Expected: PASS

- [ ] **Step 7: Commit (the kernel does this; no agent runs git)**

Message: `feat(deploy): hosting files and a site check`

### Task 35: Test deploy of the server and data (needs the builder)

**Files:**
- Create: `docs/gates/test-deploy.json`
- Modify: `.gitignore`

**Depends on:** Task 7, Task 15, Task 28, Task 34
**Effort:** medium
**Model tier:** top
**Provides:** `docs/gates/test-deploy.json`
**Requires:** `settings/ranking.json`, `settings/sound.json`, `app.py`, `tools/check_site.py`
**Human gate:** yes (deploy). A person must approve this task before it starts.

A short trial with the server and the data only. It shows early whether the size, memory and speed fit the free plan. A failure is written down and does not stop the build.

- Run this task in the main checkout, not in a separate worktree: the link to the Vercel project lives in `.vercel/`, which git ignores. The Vercel program may add a line to `.gitignore`; that is fine.

From earlier tasks, ready to use:

```text
settings/ranking.json
settings/sound.json
app.py
tools/check_site.py
```

- [ ] **Step 1: Ask the builder and start the clock**

Tell the builder, and wait for a clear yes:

- This puts the server and the place data on Vercel, without pages and without any key.
- **The first deployment of a new Vercel project is always public.**
- The builder signs in or creates the free account; the agent never handles a password or a code.

The limit is **60 minutes** in total. When it is over, go to the step "Write the record" and note the problem.

- [ ] **Step 2: See the check fail**

Run: `uv run python -X utf8 -m tools.check_site docs/gates/test-deploy.json`
Expected: FAIL, because the record does not exist yet.

- [ ] **Step 3: Sign in**

The builder runs this and finishes it in the browser.

Run: `npx --yes vercel@69.10.0 login`
Expected: the CLI says that you are signed in.

- [ ] **Step 4: Create and link the project**

Check first that `.vercelignore` exists and that `vercel.json` holds `"deploymentEnabled": false`. The program connects the GitHub repository by itself, and that line stops it from deploying on every push. Run this from the repo folder.

Run: `npx --yes vercel@69.10.0 link --yes --project sounds-like-home`
Expected: it says that the folder is linked to `sounds-like-home`.

If the account has more than one team, add `--scope` with the name that the builder gives, here and in the next step.

- [ ] **Step 5: Deploy**

No environment variable may be set for the project yet.

Run: `npx --yes vercel@69.10.0 deploy --yes`
Expected: it prints an address. The upload is about 23 MB, and the limit is 100 MB.

- [ ] **Step 6: Measure**

The builder opens the project in the Vercel dashboard and reads out the size of the function and its peak memory. Use the project's production address, which ends in `.vercel.app`. It may differ from the example below if the name was taken. The longer address of a single deployment may ask for a login.

- [ ] **Step 7: Write the record**

Create `docs/gates/test-deploy.json` with the real values:

```json
{
 "url": "https://sounds-like-home.vercel.app",
 "date": "2026-12-24",
 "bundle_mb": "from the dashboard",
 "memory_mb": "from the dashboard",
 "notes": "what was slow or surprising"
}
```

If the deployment did not work within the 60 minutes, or it answers but the check still fails, write this instead. The build goes on without it.

```json
{
 "url": null,
 "problem": "what failed, in one or two sentences"
}
```

- [ ] **Step 8: Add the times**

Run the check once. The first call after a quiet spell shows the start-up time, so do this at least 15 minutes after the last visit if the limit allows it.

Run: `uv run python -X utf8 -m tools.check_site docs/gates/test-deploy.json`
Expected: one line of JSON, then `PASS`.

Copy `first_answer_seconds` and `rank_seconds` from that line into the record. Skip this step if there is no address.

- [ ] **Step 9: The gate**

Run: `uv run python -X utf8 -m tools.check_site docs/gates/test-deploy.json`
Expected: PASS

- [ ] **Step 10: Commit (the kernel does this; no agent runs git)**

Message: `docs(deploy): record the test deploy`

### Task 36: README and licence

**Files:**
- Create: `LICENSE`
- Modify: `README.md`

**Depends on:** Task 5, Task 25, Task 28
**Effort:** medium
**Provides:** `README.md with the line '- Live app: TBD-post-build:live link'`
**Requires:** `eval/results/results.json`, `app.py`, `tools/build_data.py`

The README is the first thing a judge reads. Its headings follow a fixed schema, and the gate checks them. The part on which AI agents did what is the evidence for the Vixentio prize, so it holds only what the records show.

From earlier tasks, ready to use:

```text
eval/results/results.json
app.py
tools/build_data.py
```

- [ ] **Step 1: Check that the pages are ready**

This task comes after the frontend-ui tasks.

Run: `npm --prefix web run build`
Expected: `web/dist/index.html` is written.

If `web/node_modules` is missing, first run `npm --prefix web ci`. If `web/index.html` does not exist, stop and return BLOCKED: the frontend-ui tasks are not done.

- [ ] **Step 2: Run the check to see it fail**

The gate in the last step but one compares the headings of `README.md` with the fixed list. Run it now in PowerShell.

Expected: FAIL, because `README.md` is still the short stub.

- [ ] **Step 3: Add the licence**

Create `LICENSE`:

```text
MIT License

Copyright (c) 2026 The Sounds Like Home authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 4: Write the README**

Schema: `R1-web-app v1`, with no event overlay and no Roadmap. The headings, in this order:

- `# Sounds Like Home`
- `## Demo`
- `## What it does`
- `## Quickstart`
- `## Built at ForgeHacks December 2026`
- `## How it works`
- `## Tech stack`
- `## Run locally`
- `## License`

Replace all of `README.md` with this text. The three `TBD-post-build:` lines stay as they are; later steps fill them in.

````markdown
<!-- readme-schema: R1-web-app v1 -->
# Sounds Like Home

A lost child half-remembers a place name. We turn it into a ranked list of villages and stations to call.

## Demo

- Video: TBD-post-build:demo video URL
- Live app: TBD-post-build:live link
- Screenshot: TBD-post-build:screenshot

## What it does

Children and adults who are lost in India often remember only a few things: a name that sounds a bit wrong, a train ride, a river. Caseworkers then search for that name by hand, and an exact search finds nothing.

Sounds Like Home takes those clues and ranks 8,697 railway stations and about 1.5 million villages, towns and neighbourhoods by how well they fit. It shows up to ten places to call, with the evidence for and against each one, and suggests one good question to ask next. No clue is a filter: a wrong clue can lower a place, but never remove it.

**This is a shortlist, not an answer.** Whether to make contact is for the authorised caseworker and the Child Welfare Committee, because some children ran from home. The app never says anything about nationality and stores nothing that is typed.

RESULT-SENTENCE

The Results page shows every test, including the misses.

## Quickstart

You need [uv](https://docs.astral.sh/uv/) and Node 22.

```
git clone https://github.com/Dotman-Bei/sounds-like-home
cd sounds-like-home
uv run python -m slh
```

Then open http://127.0.0.1:8000/story. The first start installs the packages and builds the pages. The place data comes with the clone, so there is nothing else to download, and the Story page works without an internet connection after that. No API key is needed: without one, you type clues by hand.

## Built at ForgeHacks December 2026

- **Track:** AI for Social Good
- **Team:** one builder working with AI agents
- **Built during the event:** everything in this repository. The place data, the published cases and the packages listed below come from others and are credited.

### Which AI agents did what

AGENT-TABLE

A person chose the idea, set the safety rules and the rules for a fair test, and approved the spec and every step that used an account, a key or a deployment.

## How it works

1. **Notes become clues.** A language model on Adaption reads the notes and returns clues, each with the exact words it came from. Code drops any clue whose quote is not in the notes. Clues can also be typed.
2. **Names are compared by sound.** The cost of confusing each pair of letters was learned from spelling pairs in GeoNames, so "Rampoor" is close to "Rampur". Names in nine Indian scripts are converted to Latin letters by code.
3. **Every place is scored on every clue:** the name, places nearby, hours by train, and district or state. The score allows for each clue being wrong.
4. **Close, similar names share one line.** A line's score is its best place's score, never a sum.
5. **One question comes next.** Code picks, from a fixed list, the question whose answer would best separate the leading places.

The ranking is ordinary code and runs without any AI service.

### How we tested it

- We chose and committed all settings before running any new case. `settings/lock.json` records them.
- 18 published cases were listed, with their clues and confirmed homes, before any was run. Cases left out are listed with reasons in `eval/cases/README.md`.
- We compared the ranking with ordinary fuzzy search and with a large AI model on its own.
- Saroo Brierley's case ran last. It was never used to choose a setting and was never sent to an AI model.
- All numbers are in `eval/results/results.json`.

### Limits

- Case numbers are small, and clues in news reports may be tidier than real ones.
- Most official villages have no published position. They are placed at the centre of their sub-district, and the app says so.
- Train times are estimates from route length, not a live timetable.
- The Hindi and Bengali example notes were written by an AI model and have not been checked by a speaker.

### Privacy

Notes go to an outside AI model only when you press the button that reads them, so please leave out people's names. Notes and clues are never stored or logged by this app. There are no accounts, cookies or saved searches. AI reading is limited to 300 calls a day; typed clues keep working after that.

## Tech stack

- **Server:** Python 3.12, FastAPI, NumPy. No database.
- **Pages:** TypeScript, React, Vite.
- **AI:** open models hosted on Adaption, for three things: reading notes, the "AI on its own" comparison, and writing test mishearings.
- **Hosting:** Vercel, with an Upstash counter that holds only a date and a number.

| Data | Used for | Licence |
|---|---|---|
| datameet/railways | stations, trains and their routes | CC0 |
| GeoNames | towns, villages, rivers, hills, and spelling pairs | CC BY 4.0 |
| Local Government Directory, through planemad/india-local-government-directory | official village names | GODL-India |
| © OpenStreetMap contributors, through the Humanitarian Data Exchange and Overpass | villages, neighbourhoods and sub-district positions | ODbL |

## Run locally

| Task | Command |
|---|---|
| Run the app | `uv run python -m slh` |
| Test the server and ranking | `uv run python -X utf8 -m pytest` |
| Test the page code | `npm --prefix web ci`, then `npm --prefix web test` |
| Rebuild the place data (optional, downloads about 147 MB) | `uv run python -X utf8 -m tools.build_data` |

| Environment variable | Purpose |
|---|---|
| `ADAPTION_API_KEY` | optional; turns on reading notes with AI |
| `KV_REST_API_URL`, `KV_REST_API_TOKEN` | only when hosted; the shared daily counter |

The processed place data is about 23 MB and is committed in `data/processed/`.

## License

The code is under the MIT licence (see `LICENSE`). The data keeps its own licences, listed above. `data/processed/osm.npz` and `data/sources/osm-localities/` come from OpenStreetMap and are under the ODbL.

Saroo Brierley's story is told in his book *A Long Way Home*. He and his publishers have no connection with this project and have not endorsed it.
````

- [ ] **Step 5: Put in the measured result**

Run: `uv run python -X utf8 -c "import json; print(json.load(open('eval/results/results.json', encoding='utf-8'))['claim']['text'])"`
Expected: one or two sentences.

Replace the line `RESULT-SENTENCE` with that text, word for word, whichever way the comparison went.

Run: `uv run python -X utf8 -c "import json; print(json.load(open('eval/results/results.json', encoding='utf-8'))['claim']['outcome'])"`
Expected: one word.

Only if the word is `level` or `ai_ahead`, the app also adds the AI model's own guess as one weak clue. Then make two changes. At the end of point 1 under "How it works", add: `The model also gives its own guess of the place, which counts as one weak clue and is labelled as an AI guess.` Under "Tech stack", change `for three things: reading notes,` to `for four things: reading notes, one labelled guess of the place,`.

- [ ] **Step 6: Put in the record of agents**

Replace the line `AGENT-TABLE` with this table, then add one row for each later agent that did real work: the Step 1.5 agent, the orchestrator, and the executors.

```markdown
| Agent | Model | Work |
|---|---|---|
| Guide | Claude Sonnet 5.5 and 5.6 | kept the plan of the whole campaign and checked each step |
| Tollgate | Claude Opus 5.6 | checked that every tool and account was ready |
| Resource extractor | Claude Opus 5.6 | read the event rules and sponsor pages |
| Idea forge | Claude Opus 5.6 | compared ideas and wrote the brief |
| Architect | Claude Opus 5.6 | wrote the spec and the five plans, found the published cases, tried out the code before planning it, and had each plan checked by a separate reviewer agent |
```

Run: `git log --reverse --date=short --format="%h %ad %s"`
Expected: every commit so far.

Take each row from `docs/gates/dispatch-record.md`, which the orchestrator keeps, and from this log. If that file is missing, return BLOCKED and ask for it. For the executors, give the number of tasks and the models that ran them. If the record does not say something, leave it out. Never guess.

- [ ] **Step 7: Check the facts**

`README.md` must no longer contain `RESULT-SENTENCE` or `AGENT-TABLE`. If a number in it differs from the repo (stations, places, cases, data size), correct the README.

- [ ] **Step 8: The gate**

Run it in PowerShell.

Run: ````$want = @('# Sounds Like Home','## Demo','## What it does','## Quickstart','## Built at ForgeHacks December 2026','## How it works','## Tech stack','## Run locally','## License'); $stamp = '<!-- readme-schema: R1-web-app v1 -->'; $lines = Get-Content README.md -Encoding UTF8; $inFence = $false; $got = foreach ($l in $lines) { if ($l -match '^```') { $inFence = -not $inFence } elseif (-not $inFence -and $l -cmatch '^#{1,2} ') { $l } }; $ok = ($got.Count -eq $want.Count); if ($ok) { for ($i = 0; $i -lt $want.Count; $i++) { if ($got[$i] -cne $want[$i]) { $ok = $false } } }; if ($ok -and ($lines[0] -ceq $stamp)) { 'PASS' } else { 'FAIL' }````
Expected: PASS

- [ ] **Step 9: Commit (the kernel does this; no agent runs git)**

Message: `docs: README and licence`

### Task 37: Full deploy (needs the builder)

**Files:**
- Create: `docs/gates/deployment.json`
- Modify: `README.md`
- Modify: `.gitignore`

**Depends on:** Task 25, Task 34, Task 35, Task 36
**Effort:** medium
**Model tier:** top
**Requires:** `docs/gates/test-deploy.json`, `eval/results/results.json`, `README.md with the line '- Live app: TBD-post-build:live link'`, `tools/check_site.py`
**Human gate:** yes (deploy). A person must approve this task before it starts.

Puts the finished app online with its daily counter and key. The video and the main demo never depend on this link.

- Run this task in the main checkout, not in a separate worktree: the link to the Vercel project lives in `.vercel/`, which git ignores. The Vercel program may add a line to `.gitignore`; that is fine.

From earlier tasks, ready to use:

```text
docs/gates/test-deploy.json
eval/results/results.json
README.md with the line '- Live app: TBD-post-build:live link'
tools/check_site.py
```

- [ ] **Step 1: Check the time and ask the builder**

The cut-off is **December 26, 12:00 GMT+1 (11:00 UTC)**. If the link does not work by then, we ship without one: go to the step "Write the record". Also stop if the Story or Results page is not finished.

Tell the builder, and wait for a clear yes: this makes the app public, adds a free counter from Upstash, and stores the Adaption key on Vercel.

- [ ] **Step 2: Check that the pages are ready**

This task comes after the frontend-ui tasks.

Run: `npm --prefix web run build`
Expected: `web/dist/index.html` is written.

If `web/node_modules` is missing, first run `npm --prefix web ci`. If `web/index.html` does not exist, stop and return BLOCKED: the frontend-ui tasks are not done.

- [ ] **Step 3: See the check fail**

Run: `uv run python -X utf8 -m tools.check_site docs/gates/deployment.json --pages --ai`
Expected: FAIL, because the record does not exist yet.

- [ ] **Step 4: Check the link to the project**

If `.vercel/project.json` exists, go on. If not, the test deploy was given up. Then the builder signs in with `npx --yes vercel@69.10.0 login`, and you link the folder:

Run: `npx --yes vercel@69.10.0 link --yes --project sounds-like-home`
Expected: it says that the folder is linked to `sounds-like-home`.

- [ ] **Step 5: Add the counter**

The builder does this in the Vercel dashboard: open the project, then Storage, then Upstash for Redis, choose the free plan, and connect it to the project's production environment.

Run: `npx --yes vercel@69.10.0 env ls production`
Expected: `KV_REST_API_URL` and `KV_REST_API_TOKEN` are listed. Only names are shown, never values.

- [ ] **Step 6: Add the key**

The builder runs this in their own terminal and pastes the key there. It never goes into the chat, a file or a command line.

Run: `npx --yes vercel@69.10.0 env add ADAPTION_API_KEY production`
Expected: the CLI says that the variable was added.

- [ ] **Step 7: Deploy**

Run: `npx --yes vercel@69.10.0 deploy --prod --yes`
Expected: it prints an address.

- [ ] **Step 8: Write the record**

Create `docs/gates/deployment.json` with the project's production address:

```json
{
 "url": "https://sounds-like-home.vercel.app",
 "date": "2026-12-26"
}
```

If there is no working link at the cut-off, write this instead:

```json
{
 "url": null,
 "problem": "what failed, in one or two sentences"
}
```

- [ ] **Step 9: Put the link in the README**

In `README.md`, replace `TBD-post-build:live link` with the address. If there is no link, delete the line that starts with `- Live app:`, and the line about hosting under "Tech stack".

- [ ] **Step 10: The gate**

Run: `uv run python -X utf8 -m tools.check_site docs/gates/deployment.json --pages --ai`
Expected: PASS

- [ ] **Step 11: Commit (the kernel does this; no agent runs git)**

Message: `docs(deploy): record the live link`
