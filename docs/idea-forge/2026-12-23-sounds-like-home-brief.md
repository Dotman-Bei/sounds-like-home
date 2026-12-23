# Idea Forge Brief — Sounds Like Home: from half-remembered clues to a shortlist of places to call

> The name is provisional; the builder may change it. This brief is the single source of truth for the
> architect (Step 1). It fixes *what* and *why*, not *how*.

## Event + constraints

- **Date written:** 2026-12-23
- **Hackathon:** ForgeHacks December 2026 — https://forgehacks-december-2026.devpost.com/rules. Event
  facts and submission fields are in `docs/resources/2026-12-23-forgehacks-december-2026/event.md`.
- **Hard deadline (calendar fact; idea-forge does not gate on it):** **2026-12-27 12:00 PM ET =
  17:00 UTC = 18:00 GMT+1.** The runsheet sets a feature freeze on the evening of Dec 26.
- **Team:** the builder plus the build pipeline (architect → executor pool → reviewer).
- **Risk posture:** safe-feasible.
- **Must be fully demonstrable in a web browser.** Native desktop recording is unavailable.
- **No blockchain.** The event has no such requirement and the product does not need one.

## Problem

Shelters, police units and volunteers in India care for lost children and adults who cannot say where
home is. What they have is fragments: a misheard village name, a rough train ride, a river. Staff turn
these into a place by hand, with web searches and phone calls, and a wrong guess is costly. One woman
was granted bail in 2018 but was still in a West Bengal jail in December 2024, because police had
recorded her as coming from the wrong state.

**Who the demo is for:** a caseworker or anti-trafficking officer with a page of interview notes.

**Evidence, each read at the source:**
- A Mumbai foundation reunited 1,442 people with their families in 2025, about four a day.
- A Haryana police officer has reunited over 900 people since 2016. A retired official in Chandigarh
  has traced over 2,400 families since 2018. Both work from clues like these.
- In September 2026, West Bengal authorities were asking a volunteer radio club for this help.

**Not confirmed:** "56,198 children in Indian care homes have no parental contact" (2018). It appears
only in a secondary paper, and the ministry report could not be opened. Keep it out of the video until
someone finds it in the report.

## Solution (one line)

Sounds Like Home turns the few things a lost child or adult remembers, such as a misheard place name or a train ride, into a ranked shortlist of Indian villages and stations to call, with the evidence for each.

## Must-have demo features (the minimum that makes the money shot land)

1. **Fragments in, places out.** Paste interview notes in any language. A language model pulls out each
   clue and quotes the exact words it came from; the caseworker can correct or type clues by hand. Code,
   not the model, then ranks every place and shows which clues support it and which count against it.
   **No single clue can rule a place out.** The real cases below show why.
2. **Ask this next.** The tool suggests the one question that would best separate the places still in
   the running.
3. **Does it work?** A results page covering real published cases and held-out names, compared with
   ordinary fuzzy search and with the AI model answering on its own. Misses are shown.

The AI goes beyond a wrapper in three places: reading notes into quoted clues, a sound-alike model
fitted to real spelling variants, and probabilistic scoring that allows for wrong clues and picks the
next question.

## Target sponsor track(s)

- **AI for Social Good** (the one track entered). Fits "resources for underserved groups" and
  supporting communities. Every project also competes for the overall places.
- **Adaption** (two $100 prizes, criteria unpublished): its hosted models read the notes, provide the
  "AI on its own" comparison, and write test mishearings. No model training on Adaption.
- **Vixentio** ($100, several AI agents): evidence comes from the build pipeline, per the runsheet. It
  does not affect scope.

## Judging criteria (published)

Five criteria, **all weighted equally** (about 20% each, derived):

| Criterion | What this project must show |
|---|---|
| Real-World Impact & Relevance (must fit the track) | a named kind of user, documented cases, a job done by hand today |
| Technical Implementation & AI Use (more than a wrapper) | the three AI parts above, measured against two baselines |
| Innovation & Creativity | memories to a place, with no matching record needed |
| Execution & Completeness | a working browser app, tests, and a results page that shows misses |
| Presentation & Communication | the money shot, a clear README, limits stated plainly |

## Why it wins

**White space.** The tools found for missing people compare one record with another, so someone must
already have filed a matching record. This one needs only a map.

- **ReUnite** (China, May 2026, won a public-good award) matches a parent's memories with a child's.
- **ReunifyAI** (GitHub, September 2026) ranks pairs of registry records, using invented places.
- **India's TrackChild portal** matches missing-child police reports with its own database.
- **Aadhaar fingerprint matches** work only for people enrolled before they went missing.
- **SayWhere and ResQOS** are closest in method: they locate an emergency caller from landmarks inside one
  city. They do not handle misheard names, old memories or a whole country. (Known from search results
  only; their pages did not open.)

Searches of GitHub, Devpost, Devfolio and lablab, plus English and Chinese web searches, found nothing
that goes from old memories to a home town. That is not proof that none exists.

**Head-to-head with October's overall winner, Prakira** (household climate-hazard actions; 43 tests, 15
held-out cities):

| Criterion | Verdict | Reason |
|---|---|---|
| Impact | tie | Prakira reaches more households; here each success returns someone to their family |
| Technical & AI | win, **only if the results page ships** | a ranking over about 600,000 distinct names, tested against two baselines |
| Innovation | win | no comparable tool found; climate advice is a crowded area |
| Execution | tie, to be earned | needs the same discipline: tests, held-out cases, stated limits |
| Presentation | win | a true story, and one visible moment that explains the product |

## Demo money shot (~15 seconds)

Black screen. 8,697 railway stations appear as dots and draw the shape of India. *In 1986, a
five-year-old was lost on a train.* Three things he remembered go in, one at a time:

1. **"Bramapour… Berampur."** The brightest dot is Brahmapur, the wrong city.
2. **"About 14 hours on the train to Kolkata."** Dots dim. None is deleted.
3. **"Near a place called Ginestlay."** One dot takes the lead: **Burhanpur**, an hour by train from
   **Ganesh Talai**, the neighbourhood he was looking for.

*It took him 25 years.*

**The line that follows:** the 2016 timetable gives 29.8 hours for the direct train, not 14. An ordinary
filter would have deleted his home.

The ranking must run live from code. The language model must never be asked where he is from: it has very
likely read his story.

## Out of scope (explicit — keeps the build focused on the money shot)

- Photos, face recognition, fingerprints, or matching against missing-person records.
- Storing names, photos or case files; user accounts.
- Contacting families, or publishing anything about a person. The tool stops at places to call.
- **Any output about nationality or citizenship**, and any detection of accent or dialect from voice.
- Countries other than India; live train data; a mobile app; model training on Adaption; blockchain.

## Feasibility notes for the architect (primitives, not design)

### Already tried on real data (2026-12-23)

A throwaway probe used generic sound-alike rules that were fixed before any case was run and never
tuned. It is not in this repo; build the real thing from scratch.

| Published case | What was remembered | Result |
|---|---|---|
| Saroo Brierley, lost 1986 | "Bramapour" or "Berampur"; about 14 hours; near "Ginestlay" | Burhanpur 4th–5th of 8,697 stations by name; **1st with all three clues**, holding about 30% of the total weight |
| Boy, Noida 2021 | "Manni Kheda", in the **wrong district** | **1st** of 558,037 places |
| Woman, Bharatpur 2026 | "Akampur", Unnao | **1st** of 558,037 |
| Boy, Panchkula 2019 | "Sadhugarh", Bhagalpur | Sadhupur, **3rd** of 558,037 |
| Woman, Chandigarh 2026 | "Khuni Nangla" beside "Kaval" | right sub-district **9th** of 6,905 |
| Woman, found in Bangladesh 2025 | one word, "Sagar" | **weak:** the right town is about 90th, listed under its old spelling "Saugor" |
| Boy, Rajpura 2023 | one word, "dalghar" | **miss:** closest name in the right district is about 530th |

- Outside the first row, a place counted as correct if its name matched within 30–50 km of the reported
  town, or inside the reported sub-district. The exact village was not confirmed.
- Of 100 alternative spellings sampled from GeoNames, 57 were clearly the same name spelled differently.
  On those, the right name was in the top 10 for 79%, against 67% for plain edit distance, out of 317,514
  distinct names. The sample is too small to claim a win.
- One-word cases are weak. The tool should say when there is too little to go on, and ask for another clue.
- 30% is a shortlist, not an answer. The interface should say so.

### Data (all open, no key or approval)

| Source | Provides | Size | Licence |
|---|---|---|---|
| [datameet/railways](https://github.com/datameet/railways) `stations.json` | 8,990 stations, 8,697 with coordinates | 1.9 MB | CC0 |
| same repo, `trains.json` | 5,208 trains: route points, total hours | 14.8 MB | CC0 |
| GeoNames [`IN.zip`](https://download.geonames.org/export/dump/IN.zip) | 558,037 populated places with coordinates | 15.8 MB | CC BY 4.0 |
| GeoNames [`alternatenames/IN.zip`](https://download.geonames.org/export/dump/alternatenames/IN.zip) | alternative spellings, for fitting and testing | 1.4 MB | CC BY 4.0 |
| [Local Government Directory mirror](https://github.com/planemad/india-local-government-directory) `village-directory.csv.zip` | 689,682 official village rows with sub-district, district, state | 10.3 MB | GODL-India |
| [OpenStreetMap places, HDX](https://data.humdata.org/dataset/hotosm_ind_populated_places) | towns, villages and suburbs | about 97 MB (GeoJSON zip) | ODbL |

- **All four place lists are needed.** GeoNames has no Jagannathpur in Mayurbhanj district; the official
  list has seven. Ganesh Talai was found only in OpenStreetMap (node 4708214301).
- `indic-places` (PyPI, MIT) does fuzzy lookup over similar data, so it could serve as the ordinary
  fuzzy-search baseline.
- The OpenStreetMap file was **not downloaded**. Confirm that it contains Ganesh Talai before relying on
  it; the fallback is the Geofabrik India extract.
- The official village list has no coordinates. The railway data dates from 2016, and some of its
  `state` values are empty.
- Keep OpenStreetMap rows in a separate file, because ODbL has share-alike terms. Credit every source.
- This machine's connection is slow per download (30–40 KB/s on some hosts). Fetching in parallel parts
  worked: 10 MB in 14 seconds. Commit only small processed files.
- One unoptimised NumPy search over 613,855 distinct names took about 5.5 seconds. Live use needs an
  index or pruning.

### Adaption (from its docs; not yet called)

- Base URL `https://api.prod.adaptionlabs.ai/api/v1`, header `Authorization: Bearer $ADAPTION_API_KEY`.
- `POST /chat/completions` is OpenAI-compatible and accepts `response_format` of type `json_schema` with
  `strict`. Also `POST /responses` and `GET /models`.
- Python: `pip install adaption` (0.21.0). There is no `adaption` package on npm, so call it over HTTP
  from TypeScript. The docs show no speech endpoint.
- Candidate models: `gemma-4-31b-it`, `qwen4-35b-a3b`, `glm-5.3-flash`. Test strict JSON and Hindi or
  Bengali notes on day 1. At listed prices, inference for the whole build should cost a few credits.

### The one external dependency to request on day 1

The builder creates an **Adaption account and API key** and asks how the 500 participant credits are
granted. Nothing else blocks the build. The app must still rank hand-typed clues if the API is down.

### What counts as evidence

- **The Saroo Brierley case illustrates the idea; it does not prove accuracy.** It is famous, and
  OpenStreetMap only gained Ganesh Talai in February 2017, after the film. The probe's 100 km search
  radius for the second name was also chosen knowing the answer. Report this case separately.
- Use three test sets: real published cases (seven run so far; aim for 12 or more), held-out spelling
  pairs, and mishearings written by a language model. Do not generate test errors from the matcher's own
  rules, or the test will only confirm itself.
- **Biggest risk: the AI model on its own may do just as well on the real cases.** This is untested.
  Check it on day 1, before interface work. If it does, report that, feed its guesses in as one more weak
  clue, and claim only what the numbers support.

### Safety rules the design must keep

- **No clue is ever a hard filter.** In three published cases the state or district on record, or the one
  the person gave, was wrong. Saroo Brierley's own time estimate was half the timetable's.
- **Never output nationality.** Rights groups report Bengali speakers in India being detained as suspected
  foreigners. A language clue may only nudge the ranking between Indian districts.
- **Do not collect or show a child's name, photo or school.** Section 74 of India's Juvenile Justice Act
  bars publishing details that identify a child. Test cases carry place clues and a link, never a name.
- Some children ran from home. The tool suggests places to call; whether to make contact is for the
  authorised caseworker and the Child Welfare Committee. Say this in the interface.
- **Draw no borders.** Publishing a map of India that differs from the official one can be an offence.
  The station dots draw the country by themselves, so no map tiles are needed.
- Credit Saroo Brierley and the sources. No film stills, book text or photos, and no hint of endorsement.

### Published cases for the test set

- Noida, wrong district: https://www.devdiscourse.com/article/law-order/1597795-noida-cops-google-maps-help-reunite-differently-abled-boy-with-family
- Panchkula, "Sadhugarh": https://www.tribuneindia.com/news/chandigarh/missing-boy-reunited-with-family-after-15-yrs-15608
- Rajpura, "dalghar"; first gave the wrong state: https://www.tribuneindia.com/news/haryana/10-years-on-police-reunite-lost-child-with-family-510935
- Chandigarh, renamed village: https://theindiapost.com/woman-reunites-with-family-after-13-years-following-chandigarh-social-workers-relentless-efforts/
- Bharatpur, Akampur: https://www.etvbharat.com/en/state/emotional-reunion-lost-for-25-years-mother-reunites-with-children-at-rajasthans-ashram-enn26060601216
- Not run; the article gives no district — Poonch, "Duj" in Uttar Pradesh: https://www.ibtimes.co.in/declared-dead-found-alive-missing-woman-reunited-family-after-11-years-poonch-899698
- "Sagar", plus other radio-club cases not yet run: https://www.newsgram.com/west-bengal/2026/01/19/amateur-radio-operators-west-bengal-track-missing-persons
- Saroo Brierley: https://www.bbc.com/news/magazine-17693816 (14 hours, 25 years) and
  https://www.penguin.com.au/books/a-long-way-home-9780143786504/extracts/1158-lio (both names, "about an hour away")

### Sources for the problem statement

- Wrong state, bail in 2018: https://www.tribuneindia.com/news/india/ham-radio-helps-locate-mentally-disturbed-jailed-womans-family-in-jharkhand
- 1,442 reunions: https://www.freepressjournal.in/mumbai/mumbai-sharaddha-rehabilitation-foundation-reunites-1442-mentally-ill-destitutes-with-families-in-2025
- Over 900 reunions: https://www.tribuneindia.com/news/haryana/a-father-to-the-lost-sub-inspectors-relentless-search-for-missing-persons
- Over 2,400 families: the Chandigarh link above
- September 2026 request: https://www.socialnews.xyz/2026/09/22/bengal-admin-seeks-ham-radio-help-to-reunite-lost-people-with-families
- 56,198 (unconfirmed): https://issuu.com/catalystsforsocialaction/docs/cncp-paper/s/11956233
- Language and detention: https://scroll.in/latest/1086052/clarify-if-there-is-bias-in-suspecting-bengali-speakers-to-be-foreigners-sc-tells-centre
- Rivals: https://www.stdaily.com/web/gdxw/2026-05/14/content_516509.html · https://github.com/anyasharma2407/reunifyai

## Accounts and API keys

| Needed for | What | Who |
|---|---|---|
| Build | Adaption account; key stored as `ADAPTION_API_KEY` | builder, day 1 |
| Submission | YouTube or Vimeo account for the public video | builder |
| Optional | a free web host; a deployment link is recommended, not required | builder |

No keys or secrets go in code, plans or this repo.

## Rubric mapping (why this won, for the record)

Weights follow the five equal criteria, with buildability kept highest and a five-point shift from
novelty to buildability for safe-feasible: **Buildability 35 · Fit 30 · WOW 20 · Novelty 15.** These six
were the finalists from a field of 46.

| Finalist | Build | Fit | WOW | Novelty | Total |
|---|:-:|:-:|:-:|:-:|:-:|
| **Sounds Like Home** | 5 | 5 | 5 | 4 | **485** |
| Audit every real public emergency alert | 5 | 5 | 4 | 3 | 450 |
| Crowd-crush check from an event flyer | 5 | 4 | 5 | 3 | 440 |
| Locate a caller who has no address, from landmarks | 5 | 5 | 4 | 2 | 435 |
| Rebuild unpaid hours from chat messages | 5 | 4 | 4 | 4 | 435 |
| Test health chatbots across languages | 5 | 4 | 3 | 4 | 415 |

The caller idea lost because two existing projects already do its core. The chatbot idea led until a
public pilot rated 197 of 200 answers to clear emergencies as safe across English, Yoruba and Hausa, so
its failure might not appear on camera.
