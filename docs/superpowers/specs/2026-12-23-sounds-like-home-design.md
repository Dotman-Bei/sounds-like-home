# Sounds Like Home: design spec

- **Date:** 2026-12-23
- **Status:** approved by the builder on 2026-12-23. Section 13 lists what changed afterwards, while the plans were written and tested.
- **Brief:** `docs/idea-forge/2026-12-23-sounds-like-home-brief.md`
- **Event facts:** `docs/resources/2026-12-23-forgehacks-december-2026/event.md`

## 1. What we are building

Sounds Like Home turns the few things a lost child or adult remembers, such as a misheard place name or a train ride, into a ranked shortlist of Indian villages and stations to call, with the evidence for each.

**Who uses it:** a caseworker or anti-trafficking officer in India with a page of interview notes.

**What they get:** up to ten places to call, the clues for and against each one, and one good question to ask next.

### Constraints (from the kickoff, verbatim)

> web app, no blockchain; TypeScript/React (Node 22.23.4, npm 10.9.9) and Python 3.12;
> hard deadline 2026-12-27 12:00 PM ET (17:00 UTC, 18:00 GMT+1), feature freeze the evening of Dec 26;
> team = solo + AI. Target track(s): AI for Social Good. Must be fully demonstrable in a web browser.
> Must land the demo money shot. UI look and feel is decided at Step 1.5. Keep every safety rule in
> the brief. Out of scope: photos, face recognition or matching missing-person records; storing names,
> photos or case files; user accounts; contacting families or publishing anything about a person; any
> output about nationality; accent or dialect detection from voice; countries other than India; live
> train data; mobile app; model training on Adaption; blockchain.
> - Honest demo: fix all scoring settings from spelling data and non-Lion cases before running the
>   Lion case; never tune on it. The video shows the live result, whatever it is.
> - Privacy: notes are sent to a third-party model API. The UI says so and asks for no names; pasted
>   notes are never stored or logged.
> - Order: first task compares the AI model on its own with the ranking on the real cases, with a
>   written rule for what we claim in each outcome. Then ranking, money shot and results page, then
>   "ask this next". The API key is ADAPTION_API_KEY (user env var; never in the repo).

### Success looks like

1. The Story page runs the three-clue sequence live, on the laptop, with no internet connection.
2. The Results page shows every test, including misses, and when the settings were locked.
3. Find turns pasted notes into a shortlist with evidence, and still works with typed clues when the AI is unavailable.
4. A judge who clones the repo can run it from the README without a data download step.

## 2. Safety rules (non-negotiable)

These come from the brief and apply to every task.

1. **No clue is ever a hard filter.** The loss from any one clue is capped, so a wrong clue cannot remove a place.
2. **Never output nationality or citizenship.** Spoken language is not scored at all. It is shown as "not used".
3. **Do not collect or show a child's name, photo or school.** Test cases hold place clues, a confirmed place and a link. They never hold a person's name. If a link's address contains a name, the page shows the publisher and date as the link text.
4. **The tool stops at places to call.** The interface says that whether to make contact is for the authorised caseworker and the Child Welfare Committee, because some children ran from home.
5. **Draw no borders.** No map tiles, coastlines or state lines. The station dots draw the country by themselves.
6. **Credit Saroo Brierley and the sources.** No film stills, book text or photos, and no hint of endorsement.
7. **The AI is never asked where Saroo Brierley is from.** His case never goes to the AI, in any form.
8. **A shortlist is not an answer.** The interface says so wherever a share of the weight is shown.

## 3. Architecture

One Python 3.12 server (FastAPI) serves both the built React pages and the API. The ranking is ordinary code over in-memory arrays, with no database.

```
sources (public files) --build once--> data/processed/*.npz (committed, 23 MB)
                                              |
notes --> AI reads clues --> code checks quotes --> clues --> ranking --> shortlist + evidence
          (Adaption)                                 ^                          |
typed clues -----------------------------------------+                next question (code)
```

| Part | Responsibility | Depends on |
|---|---|---|
| **Engine** (Python) | place data, sound-alike model, scoring, folding, next question | nothing external at run time |
| **Evaluation** (Python) | test sets, baselines, settings lock, results file | engine, Adaption |
| **Server** (Python) | API, notes reading, daily limit, privacy rules, serving the pages | engine, Adaption, Upstash when hosted |
| **Frontend data** (TypeScript) | types, API client, hooks and page state | server API |
| **Frontend UI** (TypeScript/React) | written at Step 1.5, not in this spec | frontend data |
| **Deploy and docs** | test deploy, full deploy, README | everything above |

The first four and the last each get a plan. Step 1.5 writes the UI plan.

**Measured on the builder's laptop with the tested plan code (2026-12-23):** about 210 MB of memory in use and 280 MB at the peak, about 4 to 6 s to load the data and build the search index, and 0.15 to 1.2 s for a full ranking.

**Targets:** a ranking finishes within 1.5 s on the laptop, and the server uses at most 400 MB of memory.

## 4. Place data

### Sources

| Source | Used for | Licence |
|---|---|---|
| datameet/railways `stations.json` | 8,697 stations with coordinates (of 8,990) | CC0 |
| datameet/railways `trains.json` | routes and total hours for 5,208 trains | CC0 |
| GeoNames `IN.zip` | 558,037 populated places; rivers, hills and other natural features as "nearby" anchors only | CC BY 4.0 |
| GeoNames `alternatenames/IN.zip` | spelling pairs for fitting and testing | CC BY 4.0 |
| Local Government Directory mirror | 689,682 official village rows | GODL-India |
| OpenStreetMap populated places (HDX export) | villages, towns and hamlets; state, district and sub-district for every point | ODbL |
| OpenStreetMap named localities (Overpass) | 26,063 suburbs, neighbourhoods, quarters and localities | ODbL |

**The HDX export does not contain Ganesh Talai.** It has almost no neighbourhoods. The Overpass download fills that gap for the whole country, not just for one place. The exact query, download time and checksum are in `data/sources/osm-localities/SOURCE.md`, next to the file itself.

### Rules

- **OpenStreetMap data stays separate.** It goes in its own processed file under ODbL, together with anything worked out from it, including the sub-district centres. Other processed files hold no OpenStreetMap data. The server combines them only in memory. Every source is credited on the About page and in the README.
- **Official villages have no coordinates.** They are placed at the centre of their sub-district, found by matching state, district and sub-district names to the labelled OpenStreetMap points. The finished data places 96.1% of villages this way. In the median sub-district, 90% of points lie within 11 km of the centre. Another 1.7% can be placed only by district, and 2.2% not at all.
- **Location quality is kept.** Each place records whether its position is exact, sub-district, district or unknown. A place with unknown position gets a neutral score from location clues, not a penalty. The evidence says the position is approximate.
- **Trains:** hours between two stations on a train are estimated from the share of the route's length between them, times the train's total hours. Every route point in the file matches a known station.
- **No station is dropped.** All 8,697 are searchable, including those with very long names.
- **Names:** accents are removed and letters lower-cased for matching, and the original spelling is kept for display. Names typed in Devanagari, Bengali, Gurmukhi, Gujarati, Odia, Tamil, Telugu, Kannada or Malayalam are converted to Latin letters by code, without the AI.

### Size and delivery

The processed data is **about 23 MB** in total. The largest file is about 9 MB. **It is committed to the repo.**

| Destination | How it gets there |
|---|---|
| Builder's laptop | the first data task downloads the sources and builds it there |
| Someone cloning the repo | it arrives with the clone; no setup command |
| Vercel | it is part of the deployment upload, inside the 100 MB free-plan limit |

- Raw downloads (about 147 MB) go in `data/raw/`, which git ignores.
- One command, documented in the README, rebuilds the processed data from the sources. Nobody needs it to run the app.
- Processed files are committed once they are final, because every new version adds about 23 MB to the repo's history.
- No file may exceed 50 MB, where GitHub starts to warn.

## 5. Ranking

### Clues

| Kind | Example | Scored? |
|---|---|---|
| `name` | "the place sounded like Akampur"; may hold several remembered versions | yes |
| `near` | "near a place, river or hill called X", with an optional travel time | yes |
| `travel` | "about N hours by train to Y" | yes |
| `region` | "Unnao district", "Uttar Pradesh" | yes; a name we do not recognise as a district or state is treated as a nearby place |
| `guess` | the AI's own guesses, only if section 6 allows it | yes, as a weak clue |
| `other` | language, food, a temple, a family trade | no; shown as "not used" |

### Score

For place *h* and clue *c*, let *f* be how well the place fits the clue, from 0 to 1. The clue adds:

> log( (1 − ε) · f + ε · f̄ )

ε is the chance that this kind of clue is simply wrong, and f̄ is the average fit over all the places being searched. Even a place that does not fit at all keeps ε · f̄, which is the cap that makes rule 1 true. A place with unknown position gets f̄, so it is neither helped nor harmed. A place's score is the sum over its clues. All places start equal.

- **Name:** *f* falls as the learned sound distance grows. With several remembered versions, the closest one counts.
- **Near:** the best-sounding match among places, stations and natural features around *h*, reduced smoothly with distance. If a travel time is given, the expected reach is that time multiplied by the median train speed in the timetable data, up to 150 km. Otherwise the reach is a fixed short distance.
- **Travel:** compares the remembered hours with the estimated hours on direct trains between a station near *h* and any station near the named city, on a ratio scale. Stations without a direct train use an estimate from distance and are marked as such.
- **Region:** 1 inside the named district or state, whichever source a place comes from, falling smoothly with distance outside it.

### Sound-alike model

Letter-swap, insertion and deletion costs are learned from GeoNames spelling pairs. There are 15,466 pairs of differing Latin spellings, but many are really two different names: the brief's hand check found 57 of 100 genuine. The fit therefore treats each pair as either a respelling or an unrelated name, and learns only from the first kind.

- **The pairs are split before fitting:** 70% to fit, 10% to choose settings, 20% held out. The split is by place, so no place appears on both sides. No spelling appears both in the held-out part and in the other two: held-out pairs that share one are dropped.
- **Fast search:** a letter-pair index picks candidate names, then the learned model scores them. Its size is set using the fitting pairs only, and it must keep at least 98% of the full search's top 10.
- **Disclosure:** during design, three of six names in a speed test came from the Lion case, and the fast search handled one of them ("Ginestlay") poorly. No ranking was seen. That is why the size may be set only from spelling data.

### Shortlist lines and folding

- Places fold into one line only when they are **both** within 10 km of the lead place **and** similar in name by the learned distance. Two villages known only by sub-district count as close when they share one.
- **A line's score is its best member's score, never the sum.**
- Folded places can be opened, and each shows its own evidence.
- The shortlist has up to ten lines. Each shows its share of the total weight, with the note that this is a shortlist and not an answer.
- **"Too little to go on"** appears when there is only one scored clue, or when the ten lines together hold less than a set share of the weight. It asks for another clue.

### Ask this next

A fixed list of open, non-leading questions is written in advance, and each is tied to something the data knows: state, district, nearest large town, nearest named river or hill, or train hours to where the person was found. Code picks the question whose likely answers would best separate the leading lines. It skips what has already been asked or answered. The AI does not write or choose questions.

## 6. Evaluation

### Order (each step is committed before the next begins)

1. Split the spelling pairs, then fit the sound model.
2. Commit the list of **new cases**, with their clues and confirmed places, before any of them is run.
3. Choose the remaining settings using the fitting and settings pairs and the six tuning cases.
4. **Lock** all settings in one file, together with the AI-alone model and prompt. Commit it.
5. Run the ranking, ordinary fuzzy search and the AI alone on the new cases.
6. Run the held-out spelling pairs and the AI-written mishearings.
7. Run the Lion case last. The Story page runs this case live, so it is not built or opened before this point.

The runner enforces this. It refuses to run new cases without a committed, unchanged lock file, and refuses the Lion case until the new-case results are committed. Each result records the commit that locked the settings. If a real bug forces a change after the lock, the page says what changed and shows both results.

### Test sets

| Set | Contents | Counted in the claim? |
|---|---|---|
| Tuning cases | the six non-Lion cases already in the brief | no; reported separately and labelled as tuning cases |
| **New cases** | published cases found during planning, at least six wanted | **yes, only these** |
| Lion case | Saroo Brierley | no; reported on its own |
| Held-out spellings | a fixed sample of 1,000 from the held-out 20% of the GeoNames pairs | no; reported on its own |
| AI-written mishearings | place names sampled with a fixed seed, misheard by a language model with a fixed prompt | no; reported on its own |

**Rules for new cases**
- Clues are only what the person remembered **before** being reunited.
- The searches used to find cases are recorded with the list.
- **Every case found that has a place clue and a confirmed home goes in, including ones that look hard.** Any case left out is listed with its reason. Both lists are committed before anything is run.
- No case is dropped or swapped after seeing a result.
- If fewer than six are found, we report that number. Tuning cases are not moved over.

**Rule for mishearings:** they are written by a language model, never by our own matching rules, and are committed before scoring. Lion-case names are excluded from the sample.

### What counts as a hit

A place is a hit when it is within 30 km of the reported town, or inside the reported sub-district. A folded line is judged by its lead place only. We report top 1, top 10 and top 50, plus the exact rank, **both with and without folding** (lines are folded from the best 2,000 places, so a worse place has only a rank without folding). For spelling tests, a hit is the right name, and names at the same distance share the middle rank.

### Baselines

- **Ordinary fuzzy search:** plain edit distance over the same place list, with the same clues where it can use them.
- **The AI alone:** the same clues, the same hit rule and 10 guesses, at high reasoning effort. It also gets the `other` clues, which our ranking cannot use. It uses `glm-5.2`, the most expensive model Adaption lists, so that we do not compare against a weak opponent. If that model cannot return valid JSON on the tuning cases, `qwen3.5-397b` replaces it. A technical fault, such as a lost connection, never counts as a reason. The choice is final once the settings are locked.
  - Each guess is a place name with its district and state. Code looks it up on our place list **inside the district the AI named**. If the village is not found there, the centre of that district is used.
  - **A guess also counts as a hit when its name (allowing spelling differences) and its district match the confirmed place, even if our list lookup fails.** The AI is never marked wrong because of a gap in our data.
- The Results page says the AI may already have read these published cases.

### What we claim

Top-10 hits on the **new cases only**, using folded lines for the ranking:

| Result | What we say |
|---|---|
| Fewer than four new cases | "Too few cases to compare." No comparison claim. |
| Ranking finds at least 2 more than the AI | the exact counts for these cases, with no claim beyond them |
| Within 1 of each other | "About the same as the AI alone", but ours shows its evidence and works without AI |
| AI finds at least 2 more | we say so on the results page and in the video, and do not claim better accuracy |

In the last two outcomes the AI's guesses become one more weak clue in Find, labelled as an AI guess. They are never used in the Lion case, and the published numbers do not include them.

### What the Results page must admit

- We already knew that the Lion case's 14 hours was about 29.8 in the timetable, and that the second place was about an hour away. The travel and distance settings cannot be called blind for that case.
- The Lion case is shown two ways: among 8,697 stations, as in the Story, and among all places.
- OpenStreetMap gained Ganesh Talai in February 2017, after the film.
- Case numbers are small. Hindi and Bengali example notes are machine-written and unchecked.
- The held-out spelling test was run once by mistake during planning (section 13).

## 7. Server

### Endpoints

All text travels in request bodies, never in the web address, because hosts log addresses.

| Endpoint | Does | Failure answers |
|---|---|---|
| `POST /api/read-notes` | notes in, clues with exact quotes out, plus readings left today | too long, daily limit reached, AI unavailable |
| `POST /api/rank` | clues in; lines, evidence, unused clues, "too little" flag and next question out. Scope is `places` or `stations` | invalid clues |
| `GET /api/stations` | station names and positions for the dots | none |
| `GET /api/story` | the Lion case's three clues and fixed captions | none |
| `GET /api/examples` | the three example notes with their labels | none |
| `GET /api/results` | the committed results file | results not produced yet |
| `GET /api/health` | ready, or still loading | none |

For the `stations` scope, `rank` also returns one weight per station, so every dot can be drawn from the live result.

### Reading notes

- Model: the first of `gemma-4-31b-it`, `qwen4-35b-a3b` and `glm-5.3-flash` that returns valid strict JSON for the English, Hindi and Bengali example notes.
- The AI returns clues, each with the exact words it came from and Latin spellings of any names of places. It is told to leave out people's names. It is not asked where the person is from.
- **Code drops any clue whose quote does not appear in the notes**, and tells the user how many were dropped.
- Notes are limited to 4,000 characters.
- Text inside the notes is treated as data. Instructions written in the notes cannot change what the reader returns, because only the clue format is accepted.

### Daily limit

- 300 AI calls a day across all visitors, resetting at 00:00 UTC. At listed prices one reading costs roughly a thousandth of a credit, so this protects against abuse more than cost.
- Hosted: a free Upstash counter holds only a date and a number. If it cannot be reached, AI reading stops and typed clues keep working.
- Laptop: the counter is kept in memory, with no Upstash account needed.

### Privacy

- No database of notes, no accounts, no cookies, nothing saved in the browser.
- The server's request log is off. Errors are logged by type and endpoint only.
- Error messages never repeat what was typed, including the framework's automatic validation errors.
- Adaption is called with `store: false`. Its docs say responses are not stored unless asked. What else it logs is not confirmed, so the interface says only that notes go to an outside AI model.
- `ADAPTION_API_KEY` is read on the server and never sent to the browser or written to the repo.

## Frontend contract

Look and feel is decided at Step 1.5 from seesaw.website. This section says only what each page does. Screen text is in English.

### Pages

| Route | Page | Data |
|---|---|---|
| `/` | Find | `read-notes`, `rank`, `stations` |
| `/story` | Story | `story`, `stations`, `rank` with scope `stations` |
| `/results` | Results | `results` |
| `/about` | About | fixed text and data credits |

### Find

**Flow:** paste notes or load an example → read clues → correct, delete or add clues by hand → see the shortlist → open a line for its evidence → answer the next question, which adds a clue and ranks again.

**Shows**
- A notes box. **Beside it at all times: the notes go to an outside AI model, and please leave out people's names.**
- Example notes in English, Hindi and Bengali. The last two are labelled machine-written and unchecked.
- Clues, each with its kind and exact quote, and whether it is used in the ranking.
- Up to ten lines, each with name, district, state, share of the weight, and the clues for and against. Folded places open to their own evidence. Approximate positions are marked.
- The ten lead places, positioned among the station dots.
- The next question, or "too little to go on".
- The contact rule from section 2, and "a shortlist, not an answer".

**States:** nothing entered; reading notes; ranking; no clues found; some clues dropped; notes too long; daily limit reached; AI unavailable; server still starting; no connection. In every AI failure state, typing clues by hand stays available and the page says so.

### Story

**Flow:** the dots appear → "In 1986, a five-year-old was lost on a train." → three clues are added one at a time, each running a live ranking → the outcome → "It took him 25 years." → the 29.8-hour line.

- **The page says on screen that it is searching the 8,697 railway stations.**
- Clues: the names "Bramapour" and "Berampur"; about 14 hours by train to Kolkata; near a place called "Ginestlay", about an hour away.
- Dots change with the live weights. None disappears.
- After each clue, the page shows the leading station and Burhanpur's actual rank. **Captions describe the live result and never assume that Burhanpur wins.**
- Next, back and restart controls, usable from the keyboard, so the video can be recorded in one take.
- Credit to Saroo Brierley and the sources, with no hint of endorsement.
- Works with no internet connection when run on the laptop. Fonts and other assets are therefore served locally.

**States:** loading; ranking; server unavailable, with a retry.

### Results

Shows the claim sentence chosen by the rule in section 6; new cases, tuning cases and the Lion case in separate groups; every case with its clues, confirmed place, link, and rank with and without folding, for our ranking, fuzzy search and the AI alone; held-out spellings; AI-written mishearings; the hit rule; the lock commit and time; and the admissions from section 6. Misses are as visible as hits.

**States:** loading; results not produced yet.

### About

Limits, safety rules, privacy, data credits with licences (including "© OpenStreetMap contributors", ODbL), and credit to Saroo Brierley.

### For every page

- Works from 390 px wide to desktop. The Story is recorded at 1920 × 1080.
- Usable by keyboard and readable by a screen reader. Dot weights and ranks are also available as text. Motion is reduced when the system asks for it.
- No login, wallet or account.

## 8. Hosting

**Vercel's free plan**, checked on 2026-12-23: 2 GB memory, at least 1 CPU, 500 MB Python app size, 100 MB upload, 4 CPU-hours a month, personal or non-commercial use. Exceeding the monthly allowance can pause the app. Render's free plan is the backup: 512 MB, sleeps after 15 idle minutes, about a minute to wake. Hugging Face was ruled out because this kind of app now needs a paid plan there.

| Step | When | Rule |
|---|---|---|
| **Test deploy** (`human_gate`) | once ranking works | server and data only, no keys. At most 60 minutes. Checks size, memory, start-up time and one ranking. A failure is written down and does not stop the build. |
| **Full deploy** (`human_gate`) | after Story and Results are done | adds the pages, Upstash counter and key. Must not delay other work. |
| **Cut-off** | Dec 26, 12:00 GMT+1 (11:00 UTC) | if it is not working, we ship without a public link |

Creating accounts, adding secrets and deploying are all `human_gate`. The app runs fully on the laptop with one command, and **the video and money shot never depend on the deployment.**

## 9. Build order

| When (GMT+1) | What |
|---|---|
| Dec 24 morning | Step 1.5 picks the look and writes the UI plan. The builder restarts VS Code so that sessions can see the key. |
| Dec 24 | Place data, sound model, ranking, settings lock, then the AI comparison. **No work on the pages before the comparison is done.** Server and frontend data tasks may run alongside the evaluation. Then the test deploy. |
| Dec 25 | Story and Results, then Find, then "ask this next" |
| Dec 26 until 12:00 | full deploy, or drop the public link; README |
| Dec 26, 20:00 | feature freeze, then the video |

**If time runs short, cut in this order:** the AI guess as a clue, the public link, then "ask this next". Never cut the safety rules, the settings lock, the Results page or the Story.

## 10. README and prize evidence

- The README uses the kit's `R1-web-app` schema. It covers the one run command, data size and delivery, the optional rebuild command, limits and licences.
- A short part on **which AI agents did what** sits under "Built at ForgeHacks December 2026", as evidence for the Vixentio prize. It is drawn from the real dispatch records and commits, never invented.
- Adaption's part is described plainly: reading notes, the AI-alone comparison and the test mishearings.

## 11. Testing the software

- Every task is test-first and ends in one gate command.
- Unit tests use small hand-made place lists, not the Lion case. **No test may assert where Burhanpur ranks.**
- Safety rules have their own tests: no clue can remove a place; notes never reach logs or error messages; clues with invented quotes are dropped; the Lion case cannot be sent to the AI.
- AI calls are replaced by recorded answers in tests. Live calls happen only in evaluation tasks.
- All Python commands force UTF-8, because this laptop's console otherwise crashes on Indian-script text.
- Data processing works in small pieces. The laptop had about 1.9 GB of free memory.

## 12. Decisions

| Question | Answer | Source |
|---|---|---|
| What can judges open? | the full public app, with six conditions | builder |
| Which host? | Vercel, with Upstash as the counter | measured, then approved by the builder |
| What is one line in the shortlist? | a place, with close and similar-sounding neighbours folded in | builder |
| Is spoken language scored? | no | builder |
| Which cases count towards the claim? | only new cases run after the lock | builder |
| Is there a Hindi or Bengali checker? | no; the notes are labelled machine-written and unchecked | builder |
| Is the processed data committed? | yes, about 23 MB | measured; this spec |
| Which model is the AI alone? | `glm-5.2`, the most expensive one listed | this spec |
| How is a folded line judged? | by its lead place only | this spec |
| When may work on the pages start? | after the AI comparison; server and frontend data tasks may run alongside it | builder |
| How does the sound model work? | learned letter costs, rather than a neural network or hand-written rules | approved in part 1 |

## 13. Changes made while planning (2026-12-23)

All the code in the plans was written and tested in a scratch folder first. That led to these changes. The text above already includes them.

| Change | Why |
|---|---|
| The floor of a clue's score is ε times the **average** fit, not ε alone | With a plain ε, 1.5 million unrelated places together outweighed a perfect match, and every share came out near 0%. No clue can remove a place under either formula. |
| A sixth clue kind, `guess` | It holds the AI's own guesses if the comparison ends "level" or "AI ahead". |
| An unrecognised `region` is treated as a nearby place | People may give a town when asked for a district. |
| The held-out spelling test uses a fixed sample of 1,000 pairs, with shared middle ranks | All pairs would take about five minutes. Middle ranks stop either method from gaining by ties. |
| The AI alone also gets the `other` clues and high reasoning effort | It should be as strong an opponent as we can make it. |
| Overlapping spelling pairs are dropped from the held-out part, not from the fitting part | The approved text removed them from fitting. Doing it the other way keeps the two parts just as separate and leaves the sound model as it was, which matters because of the mistake below. The held-out part has 2,458 pairs. |
| A "near" clue reaches at most 150 km | A place a day away is not near, and one such clue could use up the server's memory. |
| A deploy never starts from a push to GitHub | The Vercel program connects the repository by itself, and a push would replace the finished site with one without pages. |
| `uv` runs all Python commands | The same command works in every shell and folder. |
| Measured sizes, speed and memory replace the estimates | The finished data and code were measured. |

**18 new cases** were found and committed before anything was run (`eval/cases/`).

**A mistake to disclose.** A practice run of the evaluation used invented cases, but it scored the real held-out spelling sample once. The sound model had already been chosen and has not been changed since. About a quarter of the held-out pairs were dropped afterwards, because they shared a spelling with the fitting pairs; no score was looked at for that. The Results page says so.

**What was run while planning:** the six tuning cases, as the rules allow. The new cases and the Lion case have not been run through our ranking, fuzzy search or any AI model.
