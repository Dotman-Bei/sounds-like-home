# Submission draft: ForgeHacks December 2026

Every field that Devpost asks for, ready to paste. Requirements come from the event page on Devpost.

**Closes:** December 27, 2026, 12:00 PM ET (17:00 UTC, 18:00 GMT+1).

## Title

Sounds Like Home

## Short description

A lost child half-remembers a place name, and an exact search finds nothing. Sounds Like Home turns a misheard name, a train ride and a river into a ranked shortlist of Indian villages and stations to call, with the evidence for each.

On Devpost, cut to its 200 characters: A lost child half-remembers a place name. Sounds Like Home turns a misheard name, a train ride and a river into a ranked shortlist of Indian places to call, with the evidence for each.

## Track (exactly one)

AI for Social Good

## Links

- Demo video (required, 3 minutes or less, public): https://youtu.be/Gt_X121eK2g
- Repository (required): https://github.com/Dotman-Bei/sounds-like-home
- Repository access: public
- Live app (recommended): https://sounds-like-home.vercel.app

## Written description

### The problem and who it is for

Children and adults who are lost in India often remember very little: a name that sounds slightly wrong, a train ride, a river near home. A caseworker or anti-trafficking officer then has to guess spellings and search maps by hand. An exact search for a misheard name finds nothing, and a filter on one wrong detail can remove the right place for good.

### What it does

The caseworker pastes interview notes or types clues. The app ranks 1,562,607 place records, 8,697 of them railway stations and the rest villages, towns and neighbourhoods, and shows up to ten places to call. Each place comes with the clues for and against it. The app then suggests the one question whose answer would help most.

It gives a shortlist, not an answer. Whether to make contact stays with the authorised caseworker and the Child Welfare Committee, because some children ran from home. It never says anything about nationality.

### Technical approach and use of AI

- **Reading notes:** a language model hosted on Adaption turns notes in English, Hindi or Bengali into clues, each with the exact words it came from. Code drops any clue whose quote is not in the notes.
- **A sound-alike model of our own:** it learned what each letter swap costs from about 10,500 pairs of spellings in GeoNames. The fit works out by itself which pairs are respellings and which are unrelated names.
- **Ranking:** every place gets a score for the name, nearby places, hours by train, and district or state. The score allows for each clue being wrong, so a wrong clue can lower a place but never remove it.
- **One labelled guess:** the model that reads the notes also gives its own guess of the place, which counts as one weak clue.
- **Works without AI:** typed clues are ranked by ordinary code, on a laptop, with no internet connection.

### How we tested it

We listed 18 published cases, with their clues and confirmed homes, and locked every setting in a commit before running any of them. We compared our ranking with ordinary fuzzy search and with a large AI model on its own. Saroo Brierley's case ran last. It was not a blind test, because we knew two facts about it before we chose the travel and distance settings.

On 18 new cases, our ranking did about the same as the AI model on its own: 12 against 11 in the first ten. Our ranking shows its evidence and works without AI.

The Results page shows every case, including the misses.

### Real-world impact

A caseworker no longer has to guess spellings one at a time. One search covers about 790,000 different names in about a second, and the evidence shows why each place is on the list. That makes it easier to decide which police station or village head to call first. Everything it needs is open data, and it runs on an ordinary laptop.

### What was built during the event

Everything in the repository. The open data, the published cases and the software packages come from others and are credited in the README. Nothing is reused from an earlier project.

### Built with

Python 3.12, FastAPI, NumPy, TypeScript, React, Vite, Adaption (hosted open models), Vercel, Upstash. Data: datameet/railways, GeoNames, Local Government Directory, OpenStreetMap.

### What we learned and what is next

Our sound-alike model beat ordinary fuzzy search on other spellings of a name: it put the right one first for 310 of 1,000, against 183, and for 47 of 100 mishearings written by an AI model, against 27. On 18 real cases that lead disappeared, with 12 in the first ten against 13, and because we had locked the settings first, we published that instead of tuning it away. Saroo Brierley remembered about 14 hours on a train that the timetable puts at 29.8, so a strict filter would have deleted the right place. Next, we want to try it with caseworkers and have Hindi and Bengali speakers check the example notes.

## Special prizes

- **Adaption:** hosted open models read the notes, act as the AI-only opponent in the test, and write the test mishearings.
- **Vixentio (several AI coding agents working together):** the README section "Which AI agents did what" lists the agents, taken from `docs/gates/dispatch-record.md` and the commits.

## Pictures (recommended)

- Story page after the third clue (the home station is number 25 of 8,697): `docs/screenshots/story-third-clue.png`
- A shortlist with one line open, made from the invented English example notes: `docs/screenshots/shortlist-line-open.png`
- Results page: `docs/screenshots/results.png`
- Architecture diagram: `docs/screenshots/architecture.png`

## Team

- Heisbei (solo builder)

## Check before pressing Submit

- [x] The video is public and no longer than 3 minutes.
- [x] The repository is public.
- [x] Every field above is filled in.
- [x] The claim sentence matches `eval/results/results.json` word for word.
- [x] The builder is eligible: they confirmed on 2026-12-23 that they are a current student.
