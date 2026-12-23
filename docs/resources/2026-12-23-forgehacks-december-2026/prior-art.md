# Prior art

Fetched 2026-12-23 through Chrome.

## Read this first: most "Winner" badges are not wins
October's gallery (https://forgehacks-2026.devpost.com/project-gallery, 756 projects) shows a Winner badge on all 24 entries on its first page. On Sahaya Kit's page the badge comes from "All Participants" and "All Teams" awards, not a placing. **Only the projects named by the organizers are real winners.**

## ForgeHacks Online 2026 (Oct 3–10) — named winners
Sources: https://forgehacks-2026.devpost.com/updates/46942-meet-the-winners and the later correction at https://forgehacks-2026.devpost.com/updates

| Award | Project | Link |
|---|---|---|
| **1st overall** | Prakira | https://devpost.com/software/prakira |
| **2nd overall** | AquaPulse | https://devpost.com/software/aquapulse-tdjf6w |
| **3rd overall** | PayZen: Payment Proof Verifier | https://devpost.com/software/payzen-i7q5es |
| AI + Climate | ReefSense | https://devpost.com/software/reefresilence |
| AI + Healthcare | Vaxchecks | not found in Devpost search |
| AI + Cybersecurity | SecondLook | not opened |
| AI + Business | Lead Time | not opened |
| AI + Creativity | IdeaForge | not opened |
| AI + Education | Mock Interview Sandbox | not opened |

October used the same five criteria. It had six tracks; Healthcare and Climate have since been folded into **AI for Social Good**. After the results, organizers said they were reviewing concerns about whether some winners met the requirements; the outcome was not found. Late entries got a three-hour grace period to fix missing items; do not count on that again.

### Prakira — 1st (climate, health safety)
- **Problem:** forecasts give numbers, not what a specific household should do.
- **Does:** turns a 72-hour heat, rain, air and UV forecast into a few actions for the people in the home. English and Indonesian, no account.
- **How:** fixed rules set hazard levels; a small Mistral model writes only the action text; code screens every output and supplies every number; fixed notices fill gaps; an audit trail shows removed AI output.
- **Evidence:** 43 offline tests; live evaluation on 15 held-out cities, with keep rates and reading grade reported; states openly that no user study or medical review was done.
- **Stack:** Node.js without dependencies, one HTML page, free data APIs, live demo, public repo.

### AquaPulse — 2nd (water pollution, Vietnam)
- Citizen photo and answers → model analysis → map → human verification → clean-up missions.
- FastAPI, PostgreSQL/PostGIS, locally run models (YOLO11n), Kimi API, on EC2. Shows training and evaluation. Built around the maker's own city.

### PayZen — 3rd (payment fraud)
- Checks payment screenshots against the user's own bank statement; explains each verdict with evidence; drafts replies in English, Hindi and Telugu. Built in sponsor Agentboxd's email screening.

### ReefSense — Climate track winner
- Coral bleaching risk for 3,780 surveyed reefs. Reports that the standard heat alert (4 DHW) was reached in only about 26% of bleaching events across 23,186 surveys. Names its users and the decisions they make, and shows where its model does not beat the existing alert. Built in 7 days by two students.

## Other October entries near Social Good (no placing claimed)
| Project | Idea | Link |
|---|---|---|
| Verifica | checks immigration-help messages against official US records, in Spanish and English; the AI reads, code decides | https://devpost.com/software/verifica-7z3g4j |
| WildFireWatch | wildfire evidence review with a local smoke detector and a human decision | https://devpost.com/software/wildfirewatch-9rz8dp |
| HitaBloom | multilingual, game-like health education with a clinician portal | https://devpost.com/software/hitabloom |
| Sahaya Kit | low-cost classroom device: captions for deaf students, read-aloud for blind students | https://devpost.com/software/sahaya-kit-vwckgj |
| CropDoc | plant disease from leaf photos, multilingual | https://devpost.com/software/cropdoc-ai-plant-disease-diagnosis-assistant |
| OmniSalus | symptom risk assessment and doctor recommendations | https://devpost.com/software/omnisulus |

## Comparable winners elsewhere on Devpost
From the search `is:winner social good AI` (https://devpost.com/software/search?query=is%3Awinner+social+good+AI). Search listing only: **pages not opened, and the event and award were not checked**, so the badge caveat above applies.
- **Mamdani** — report potholes by phone and voice; AI-ranked work orders
- **Day Zero: Chennai Water Crisis** — city water-supply simulation
- **PledgeCheck** — remote pregnancy-test approval with fraud checks and an audit trail
- **IMPhotogenic** — photo pose guidance with speech and haptics, usable without seeing the screen

Also: GitLab AI Hackathon 2026's grand prize went to LORE, an eight-agent system with 43 tests; judges scored technical work, design, impact and idea (https://about.gitlab.com/blog/gitlab-ai-hackathon-2026-meet-the-winners/).

## Patterns (our reading, from the four October winners opened)
1. **The AI has a narrow job.** Prakira and PayZen base results on data or rules and show the evidence; Verifica takes the same approach.
2. **A specific person and place**, often the maker's own community.
3. **Measured results, with limits admitted** (Prakira, ReefSense).
4. **Real public datasets**, not mock data.
5. **Local languages** (Prakira, PayZen).

## Crowded areas
Household weather and heat advice, pollution photo reports, coral risk, payment and message scam checking, crop disease from photos, general symptom checkers.
