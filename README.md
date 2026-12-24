<!-- readme-schema: R1-web-app v1 -->
# Sounds Like Home

A lost child half-remembers a place name. We turn it into a ranked list of villages and stations to call.

## Demo

- Video: https://youtu.be/Gt_X121eK2g
- Live app: https://sounds-like-home.vercel.app
- Screenshots: the Story page, a shortlist and the Results page

![The Story page after the third clue. The home station, Burhanpur, is number 25 of 8,697 stations.](docs/screenshots/story-third-clue.png)

![A shortlist made from the invented English example notes, with the first line open to show its evidence.](docs/screenshots/shortlist-line-open.png)

![The Results page: on 18 new cases, 12 for our ranking, 13 for ordinary fuzzy search and 11 for the AI model on its own, in the first ten.](docs/screenshots/results.png)

## What it does

Children and adults who are lost in India often remember only a few things: a name that sounds a bit wrong, a train ride, a river. Caseworkers then search for that name by hand, and an exact search finds nothing.

Sounds Like Home takes those clues and ranks 1,562,607 place records by how well they fit: 8,697 railway stations, and villages, towns and neighbourhoods from three sources. A village that more than one source lists has more than one record. It shows up to ten places to call, with the evidence for and against each one, and suggests one good question to ask next. No clue is a filter: a wrong clue can lower a place, but never remove it.

**This is a shortlist, not an answer.** Whether to make contact is for the authorised caseworker and the Child Welfare Committee, because some children ran from home. The app never says anything about nationality and stores nothing that is typed.

On 18 new cases, our ranking did about the same as the AI model on its own: 12 against 11 in the first ten. Our ranking shows its evidence and works without AI.

The Results page shows every test, including the misses.

## Quickstart

You need [uv](https://docs.astral.sh/uv/) and Node 22 (22.22.2 or later).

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

| Agent | Model | Work |
|---|---|---|
| Guide | Claude Sonnet 5.5 and 5.6 | kept the plan of the whole campaign and checked each step |
| Tollgate | Claude Opus 5.6 | checked that every tool and account was ready |
| Resource extractor | Claude Opus 5.6 | read the event rules and sponsor pages |
| Idea forge | Claude Opus 5.6 | compared ideas and wrote the brief |
| Architect | Claude Opus 5.6 | wrote the spec and the five plans, found the published cases, tried out the code before planning it, and had each plan checked by a separate reviewer agent |
| Frontend designer (Step 1.5) | Claude Opus 5.6 | chose the design reference and wrote the plan for the pages |
| Orchestrator | Claude Opus 5.6 | gave each build task to a fresh agent, ran every check again itself, reviewed and committed the work, and fixed small faults |
| Executors | Claude Sonnet 5.6 (39 tasks) and Claude Opus 5.6 (3 tasks) | built 42 tasks, each with a fresh agent; `docs/gates/dispatch-record.md` lists them |
| Demo studio | Claude Sonnet 5.6 | wrote the script and recorded the demo video |
| Gate concierge | Claude Opus 5.6 | prepared the submission |

A person chose the idea, set the safety rules and the rules for a fair test, and approved the spec and every step that used an account, a key or a deployment.

## How it works

![How the parts fit together: an AI model reads the notes, code checks its quotes, and ordinary code ranks every place and picks the next question.](docs/screenshots/architecture.png)

1. **Notes become clues.** A language model on Adaption reads the notes and returns clues, each with the exact words it came from. Code drops any clue whose quote is not in the notes. Clues can also be typed. The model also gives its own guess of the place, which counts as one weak clue and is labelled as an AI guess.
2. **Names are compared by sound.** The cost of confusing each pair of letters was learned from spelling pairs in GeoNames, so "Rampoor" is close to "Rampur". Names in nine Indian scripts are converted to Latin letters by code.
3. **Every place is scored on every clue:** the name, places nearby, hours by train, and district or state. The score allows for each clue being wrong.
4. **Close, similar names share one line.** A line's score is its best place's score, never a sum.
5. **One question comes next.** Code picks, from a fixed list, the question whose answer would best separate the leading places.

The ranking is ordinary code and runs without any AI service.

### How we tested it

- We chose and committed all settings before running any new case. `settings/lock.json` records them.
- 18 published cases were listed, with their clues and confirmed homes, before any was run. Cases left out are listed with reasons in `eval/cases/README.md`.
- We compared the ranking with ordinary fuzzy search and with a large AI model on its own.
- On the new cases, ordinary fuzzy search had the right place in the first ten in 13 of 18 cases, one more than our ranking.
- On names alone, our sound model did better than fuzzy search. It put the right name first for 310 of 1,000 held-out spellings, against 183, and for 47 of 100 mishearings written by an AI model, against 27.
- Saroo Brierley's case ran last and was never sent to an AI model. It was not a blind test: we knew two facts about it before we chose the travel and distance settings. With his three clues, the right station came 25th of 8,697.
- The tests measure the ranking without the AI guess that the app adds after reading notes.
- All numbers are in `eval/results/results.json`.

### Limits

- Case numbers are small, and clues in news reports may be tidier than real ones.
- Most official villages have no published position. They are placed at the centre of their sub-district, and the app says so.
- Train times are estimates from route length, not a live timetable.
- The Hindi and Bengali example notes were written by an AI model and have not been checked by a speaker.

### Privacy

Notes go to an outside AI model only when you press the button that reads them, so please leave out people's names. Notes and clues are never stored or logged by this app. There are no accounts, cookies or saved searches. AI use is limited to 300 calls a day, and reading one set of notes takes up to two; typed clues keep working after that.

## Tech stack

- **Server:** Python 3.12, FastAPI, NumPy. No database.
- **Pages:** TypeScript, React, Vite.
- **AI:** open models hosted on Adaption, for four things: reading notes, one labelled guess of the place, the "AI on its own" comparison, and writing test mishearings.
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
| Rebuild the place data (optional, downloads about 146 MB) | `uv run python -X utf8 -m tools.build_data` |

| Environment variable | Purpose |
|---|---|
| `ADAPTION_API_KEY` | optional; turns on reading notes with AI |
| `KV_REST_API_URL`, `KV_REST_API_TOKEN` | only when hosted; the shared daily counter |

The processed place data is about 23 MB and is committed in `data/processed/`.

## License

The code is under the MIT licence (see `LICENSE`). The data keeps its own licences, listed above. `data/processed/osm.npz` and `data/sources/osm-localities/` come from OpenStreetMap and are under the ODbL. The fonts, Newsreader and Courier Prime Sans, are under the SIL Open Font License.

Saroo Brierley's story is told in his book *A Long Way Home*. He and his publishers have no connection with this project and have not endorsed it.
