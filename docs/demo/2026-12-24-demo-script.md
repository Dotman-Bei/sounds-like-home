<!-- demo-script-schema: v2 -->
# Sounds Like Home — demo script

## 0 — Production card

| field | value |
|---|---|
| Project | Sounds Like Home |
| Event | ForgeHacks December 2026 |
| Target length | 2:50 |
| Resolution / fps | 1920×1080 @ 30 |
| Voice | Kokoro |
| Music | off |
| Wallet on camera | N/A (no blockchain) |
| Upload target | manual: the builder uploads to YouTube as Public |
| Layout | framed · 1600×900 |
| Assembly | compose |
| Schema | v2 |

The finished file must be 3:00 or shorter. The viewport is 1600×900 so that the footage fills the framed box pixel for pixel.

## 1 — Story & time budget

Prove: from a few half-remembered clues, the app gives places to call with the evidence for each, and it says plainly how well it does.
Money shot: scene S1.

| criterion | weight | seconds |
|---|---|---|
| Real-World Impact & Relevance | 20% | 34 |
| Technical Implementation & AI Use | 20% | 34 |
| Innovation & Creativity | 20% | 34 |
| Execution & Completeness | 20% | 34 |
| Presentation & Communication | 20% | 34 |

`event.md` weights all five criteria equally. Most scenes serve more than one. Impact: S0 and the safety lines in S4. Technical and AI use: S3, S4 and the tests in S5. Innovation: the Story (S1). Execution: S2 to S4, run live. Presentation: the whole cut, with S6.

## 2 — Pre-flight — set up before recording

| # | item | how to verify | ✓ |
|---|---|---|---|
| 1 | App running — `uv run python -m slh`, pages built from today's source | http://127.0.0.1:8000 answers, and `/api/health` says `"ready": true` | ✓ |
| 2 | Demo data — the committed place data, the three invented examples, the committed results file, `ADAPTION_API_KEY` set | `/api/health` says `"ai": true`; `/results` shows the 18-case sentence | ✓ |
| 3 | Wallet state — N/A, the project has no blockchain | N/A | N/A |
| 4 | Browser hygiene — headless, fresh, history-free browser at 1600×900, no login state | `node browser.mjs` in `demo/` exits 0 | ✓ |
| 5 | Desktop hygiene — headless recording, so no desktop, terminal or notification can appear | only the app's pages and two cards are recorded | ✓ |
| 6 | Capture toolchain — tollgate card green | `docs/tollgate/2026-12-23-tollgate.md`, Step 2.5 card | ✓ |
| 7 | Assets — title card, outro card with the live address as text and QR; music N/A | cards drawn by `showCard` | ✓ |

## 3 — Shot list

| id | title | seconds | visual (route/action/window) | narration cue | driver | wallet verbs | gate assertion | retakes | take |
|---|---|---|---|---|---|---|---|---|---|
| S0 | The problem | 23 | four cards on the recording page, one for each spoken line, using only words and figures from the narration | S0 "A lost child…" | recorder | — | each card visible as its line is spoken | 1 | 1 |
| S1 | One story, searched live | 55 | /story: six right-arrow presses, timed to the sentences | S1 "In 1986, a…" | recorder | — | ranks on screen equal `eval/results/results.json`; the 29.8-hour line is showing; the home station is not first | 3 | 1 |
| S2 | Interview notes (invented example) | 9 | /: load the English example, press Read the notes | S2 "Now the everyday…" | recorder | — | the invented-example label and the outside-AI warning are visible | 3 | 1 |
| S3 | Clues, each with its words | 12 | /: the clues and their quotes, scrolled to the AI guess (waiting time cut before this scene) | S3 "Each clue comes…" | recorder | — | at least three clues show a quote; the AI guess is labelled | 3 | 1 |
| S4 | A shortlist, with evidence | 30 | /: open a line with evidence for and against, answer Ask this next with the invented answer Bareilly and add it, then the contact rule | S4 "Ordinary code then…" | recorder | — | ten lines; the open line shows both FOR and AGAINST; the question asks for a town; after Bareilly is added the first line has at least twice the share of the second; the contact rule is visible | 3 | 1 |
| S5 | What we measured | 34 | /results: claim sentence, 12 / 13 / 11, spelling tests | S5 "Does it work?…" | recorder | — | counts read 12, 13, 11; spelling tables show 31% and 18%, and 47% and 27% | 3 | 1 |
| S6 | Try it | 6 | showCard outro: live address and QR, code address, data credit | S6 "It is live…" | recorder | — | outro card visible with the live address | 1 | 1 |

## 4 — Narration script

**S0** · words: 50 · planned: 23s @ ~2.4 w/s · tone: plain, unhurried · gloss: none
1. A lost child or adult may remember very little: a name, a train, a river.
2. The name often sounds a bit wrong, so an exact search fails.
3. In 2025, one Mumbai foundation reunited 1,442 mentally ill people with their families.
4. Sounds Like Home turns such clues into places to call.

**S1** · words: 130 · planned: 55s @ ~2.4 w/s · tone: storytelling, then matter-of-fact · gloss: Saroo → suh-ROO · Burhanpur → bur-HAAN-poor · Ginestlay → jin-EST-lay
1. In 1986, a five-year-old was lost on a train.
2. This is Saroo Brierley's story. He has not endorsed this project.
3. Each dot is one of 8,697 railway stations, ranked live.
4. First clue: a station that sounded like Bramapour, or Berampur.
5. His real station, Burhanpur, comes in at number 23.
6. Second clue: about 14 hours on the train to Kolkata.
7. Burhanpur slips to number 25.
8. Third: home was about an hour away, near Ginestlay.
9. Burhanpur stays at number 25, and another station leads.
10. We did not find it first, and the page shows that.
11. He needed 25 years to find home.
12. The timetable gives 29.8 hours for that train, not 14.
13. A travel-time filter would have deleted his home.
14. Here, a wrong clue can lower a place, but never remove it.

**S2** · words: 19 · planned: 9s @ ~2.4 w/s · tone: practical · gloss: Adaption → uh-DAP-shun
1. Now the everyday job, with invented interview notes.
2. An AI model on Adaption reads them, so leave out names.

**S3** · words: 30 · planned: 12s @ ~2.4 w/s · tone: practical · gloss: none
1. Each clue comes back with the exact words it came from.
2. Code drops any clue whose quote is not in the notes.
3. The model's own guess counts only as weak.

**S4** · words: 70 · planned: 30s @ ~2.4 w/s · tone: careful · gloss: GeoNames → JEE-oh-names · Bareilly → buh-RAY-lee
1. Ordinary code then ranks over 1.5 million place records.
2. Names are compared by sound, learned from GeoNames spelling pairs.
3. Open a line to see the evidence, for and against.
4. The app also suggests what to ask next.
5. Say the boy answers, Bareilly.
6. One village moves well ahead.
7. It gives a shortlist, not an answer.
8. Some children ran from home.
9. So contact is for the caseworker and the Child Welfare Committee.

**S5** · words: 81 · planned: 34s @ ~2.4 w/s · tone: flat and honest, no selling · gloss: none
1. Does it work? We locked every setting, then ran 18 new cases.
2. In the first ten, our ranking had the right area 12 times.
3. Ordinary fuzzy search did better, with 13.
4. The AI model on its own had 11.
5. On 1,000 held-out spellings, we put the right name first 310 times.
6. Fuzzy search managed 183.
7. On 100 mishearings written by an AI model, we put it first 47 times, fuzzy search 27.
8. Every case is on this page, including our misses.

**S6** · words: 15 · planned: 6s @ ~2.4 w/s · tone: warm, brief · gloss: none
1. It is live now, at the address on screen.
2. A shortlist to start calling from.

## 5 — Assembly plan

Order: S0 (title card) → S1 → S2 → S3 → S4 → S5 → S6 (outro card). Transitions: hard cuts. Captions: on, sentence-timed (compose), white under the footage, scene title above it. Music: off. Finish: `finish.py`, −14 LUFS. Export: 1080p h264, `exports/demo-final.mp4`. Mechanics: `references/demo-stack.md`.

The wait while the AI reads the notes (about 12 seconds in rehearsal) falls between S2 and S3 and is cut. Nothing is sped up.

## 6 — QC record

| check | scene(s) | pass/fail | note |
|---|---|---|---|
| money shot visible | S1 | pass | ranks 23, 25, 25, the leading station and the 29.8-hour line are on screen |
| text legible at 1080p | all | pass | the smallest text (map labels, table notes) is small but readable |
| captions present + synced | all | pass | 42 captions; a frame read for each one |
| no capture yellow border | — | N/A | no gfxcapture scene |
| no secret / no address that shouldn't be on screen | all | pass | only the app's pages and two cards; the notes are the invented English example |
| per-scene duration within budget | all | pass | each within 0.3 s of its seconds |
| total duration within ±10% | all | pass | 171.7 s against 170 s; under the 180 s limit |
| audio present, loudness sane | all | pass | -14.6 LUFS, true peak -0.7 dBFS; Kokoro full model; checked by measurement, not by ear |
| pointer visible at every click | S2, S4 | pass | |
| title and captions clear of the product | all | pass | framed layout |
| narration matches the recorded result | all | pass | S4 opened line 1: three entries for, one against |
| page errors reviewed (each listed with a verdict) | all | pass | none; no failed takes, no blocked scenes |
| residual: pointer | S5 | note | during the first sentence the pointer partly covers the "12" in the page headline |
| residual: still card | S0 | note | the title card does not move for 23 s |
| second take: every spoken line against its frame | all | pass | 42 captions; narration matches what is on screen |
| second take: opening cards | S0 | pass | four cards, one for each line, words and figures from the narration only |
| second take: answer and result in step | S4 | pass | a first recording showed the new list about 1 s late and was recorded again; now it appears about 0.4 s into "One village moves well ahead" and stays about 3 s; first line 34%, second 12% |
| second take: pointer off the headline and the figures | S5 | pass | |
| second take: total duration | all | pass | 170.7 s, under the 180 s limit |
| second take: audio | all | pass | -14.6 LUFS, true peak -0.7 dBFS; checked by measurement, not by ear |
| second take: no secret on screen | all | pass | the notes and the typed answer are invented |
| second take: page errors | all | pass | none; no failed takes, no blocked scenes |

## 7 — Publish block

| field | value |
|---|---|
| Upload target + account | manual: the builder's own YouTube account |
| Title | Sounds Like Home: from half-remembered clues to places to call |
| Description | the block below this table; music attribution: none, there is no music |
| Tags | ForgeHacks, AI for Social Good, missing children, India, fuzzy matching, open data |
| Disclosures | The example notes are invented and were written by an AI model; The follow-up answer typed in the video is invented; The narration is a synthetic voice (Kokoro, af_heart); The wait while the AI model reads the notes is cut; Recorded on a laptop running the same build as the live site; The AI model's guess varies between runs, so a new run can order the shortlist differently |
| Visibility | public |
| URL | TBD |
| Verified logged-out | TBD |
| Resolves | submission-draft demo video URL |

Description:

```
A lost child or adult half-remembers a place name, and an exact search finds nothing. Sounds Like Home turns a misheard name, a train ride and a river into a ranked shortlist of Indian villages and stations to call, with the evidence for each.

It gives a shortlist, not an answer. Whether to make contact is for the authorised caseworker and the Child Welfare Committee, because some children ran from home.

What we measured
- 18 new cases, right area in the first ten: our ranking 12, ordinary fuzzy search 13, the AI model on its own 11.
- 1,000 held-out spellings, right name first: our sound model 310, ordinary fuzzy search 183.
- 100 mishearings written by an AI model, right name first: our sound model 47, ordinary fuzzy search 27.
- Saroo Brierley's station ranks 25th of 8,697 stations, not first.

Live app: https://sounds-like-home.vercel.app
Code: https://github.com/Dotman-Bei/sounds-like-home
Built for ForgeHacks December 2026, AI for Social Good track.

Saroo Brierley's story is told in his book A Long Way Home. He and his publishers have no connection with this project and have not endorsed it.
Sources: BBC News Magazine https://www.bbc.com/news/magazine-17693816 and Penguin Books Australia https://www.penguin.com.au/books/a-long-way-home-9780143786504/extracts/1158-lio
In 2025, one Mumbai foundation reunited 1,442 mentally ill destitute people with their families: https://www.freepressjournal.in/mumbai/mumbai-sharaddha-rehabilitation-foundation-reunites-1442-mentally-ill-destitutes-with-families-in-2025

Data: © OpenStreetMap contributors (ODbL), GeoNames (CC BY 4.0), datameet/railways (CC0), Local Government Directory (GODL-India).

About this video: the example notes are invented and were written by an AI model, and the follow-up answer typed in the video (Bareilly) is invented too. The narration is a synthetic voice (Kokoro). The wait while the AI model reads the notes is cut. It was recorded on a laptop running the same build as the live app.
```

## 8 — Status ledger

| date | event | by |
|---|---|---|
| 2026-12-24 | scripted | demo-studio |
| 2026-12-24 | approved, with four changes: S0 lines 1 and 3, S1 line 11, the mishearing line in S5 and the description; scene seconds then refitted to the measured voice (2:50) | builder |
| 2026-12-24 | pre-flight verified | demo-studio |
| 2026-12-24 | recorded (7/7 scenes) · narrated (kokoro-onnx full, af_heart) · assembled · finished (I=-14.6 LUFS) · QC passed [residuals: pointer over the headline in S5; still title card in S0] | demo-studio |
| 2026-12-24 | superseded-edit (the builder asked for one more take: moving title card, the question loop in S4, two S3/S4 lines cut, pointer off the headline, description) | builder |
| 2026-12-24 | approved for that take; the builder said no new script approval is needed | builder |
| 2026-12-25 | recorded (7/7 scenes) · narrated (kokoro-onnx full, af_heart) · assembled · finished (I=-14.6 LUFS) · QC passed (second take) | demo-studio |
