# Runsheet — ForgeHacks December 2026

Guide session started 2026-12-23. Guide seat ran as `claude-sonnet-5-5`, tier standard, effort high (user-attested).

## Event
- **Name / URLs:** ForgeHacks December 2026 — https://forgehacks-december-2026.devpost.com/ (rules, submission) · https://www.forgehacks.dev/ (single-page site)
- **Format:** free, fully online AI hackathon **for students**, solo or team. Building opened 2026-12-20 (12:00 PM ET); registration/kickoff 2026-12-19.
- **Deadline:** **2026-12-27 12:00 PM ET = 17:00 UTC = 18:00 GMT+1** — Devpost submission closes (forgehacks.dev lists ET only; the GMT+1 conversion is the guide's and matches the user's calendar line).
- **Judging:** Dec 28 – Jan 2. Winners Jan 3 3:00 PM ET. Prizes delivered by Jan 15.
- **Published judging criteria / weights:** UNKNOWN — Devpost returned HTTP 403 to plain fetch; forgehacks.dev gives none. Step 0a must read them via Chrome.
- **Tracks (pick ONE per project; every project also competes for overall 1st/2nd/3rd):** AI + Education · **AI for Social Good** ("improve health, protect the climate, or support communities"; no sponsor named, perks "to be announced") · AI + Cybersecurity · Open Innovation.
- **Prize shape (forgehacks.dev, unverified against Devpost):** overall 1st $93 cash + ~$11.8k non-cash perks (Momen credits, CodeCrafters, DevSwarm, OxCode, ProjectAAL, NordVPN); 2nd/3rd non-cash. Track prizes = certificate + recognition + sponsor perks, **go to the top project in the track excluding the overall top 3**. Special: Vixentio Prize ($100, "best use of several AI coding agents working together"), Best Use of Adaption ($100), The Adaption Prize ($100), Tin Computer credits (first 100 to claim).
- **Sponsors listed (no SDKs/APIs documented on the site):** Vishnu Murthy Foundation, Adaption, Vixentio, Star, Prelint, Momen, CodeCrafters, DevSwarm, Kariaa, Fulminare, ProjectAAL, Tin Computer, OxCode, NordVPN, CleanShot, Linear. Perks released in Discord #participant-perks (https://discord.gg/RXENwZ5nc4) — login-gated.

## Project repo
- `Dotman-Bei/forgehacks-december-2026` — private, created by the guide per `repo-bootstrap.md` on 2026-12-23. Local clone: `C:\Users\bamig\Documents\VIBE CODE\Hackathons\forgehacks-december-2026`.
- Rename to the project slug happens at idea-forge Step 4 (pipeline-created repo, so renaming is allowed). Update this line then.
- **Kit checkout for this build:** `C:\Users\bamig\Documents\VIBE CODE\Hackathons\build-system` on branch `seesaw-frontend` — the ONLY checkout that has Step 1.5 frontend-taste. Do NOT use `build-system-main` (detached, no frontend-taste). See Open blockers #3.

## Tollgate
- Report: none yet — Step 0a Stage 0 creates `docs/tollgate/<date>-tollgate.md`.
- Known by the guide so far (read-only, not a substitute for the report): git identity OK; `gh` logged in as Dotman-Bei (scopes repo/workflow/delete_repo/read:org/gist); node + npx + python 3.12 on PATH; WebFetch to Devpost = 403 (row 14 degraded → Chrome needed).
- Verdicts: pending Stage 0.

## Goal
Win the AI for Social Good track and qualify for first place overall (user's words).
**Guide's reading of the structure:** the track prize goes to the best track project *excluding* the overall top 3, so "win the track" and "place top-3 overall" are alternatives, not a stack. Target = overall top 3 (which also beats the track prize); the Social Good track win is the floor if it lands just outside the top 3. The stackable extras are the special prizes (Vixentio, Adaption ×2, Tin credits).

## Strategy decisions
| Decision | Choice | Reason |
|---|---|---|
| Step 0a | RUN (light-medium) | Judging weights, eligibility, submission format and the Adaption/Vixentio prize terms are all unknown; Devpost needs Chrome. Sponsor SDK depth is low — no SDKs documented. |
| Step 0 | RUN, 1 track = AI for Social Good | User has no idea yet. |
| Step 1 | RUN | |
| Step 1.5 | RUN (a demo-able UI is certain) | seesaw.website reference per user's FRONTEND directive; `frontend-history.md` last-3 rule applies — superstate used 3× recently, so it is ineligible. |
| Step 2 | RUN, `checkpoint` on first 2–3 tasks then `autonomous` is the guide's lean; decide at Step 2 prep | ~4 days total; gate-diff review is costly. |
| Step 2.5 | RUN if Devpost requires a video (typical — confirm in pack) | Demo-judged online event. |
| Step 3 | Closing pass only (repo-public flip, Devpost submission); preflight only if a provider key is needed | No chain/deploy expected; keys only if the brief needs an API. |
| Mode | Guided | Time is short but this is a track win — approvals at track/idea choice matter. Autopilot only on the user's explicit ask. |
| Track shortlist | 1) AI for Social Good (primary) · 2) AI + Cybersecurity (fallback — scam/phishing protection for vulnerable groups can read as social good) · 3) Open Innovation (safety net) | Skills: Python/ML + TS/React fit all three; Solidity/DeFi skill is not leverage here. |
| Risk appetite | **safe-feasible** (provisional — revisit when the pack's judging weights land; flip to novel-wow if innovation is weighted ≥ 30%) | ≤4 days runway; student field; a polished, working, measurable-impact demo beats an ambitious half-built one. |
| Sponsor depth (0a) | DEEP: Adaption, Vixentio (prize terms + what "several coding agents" must be shown as), ProjectAAL & Momen (what the credits are for). SHALLOW: rest. | They carry the stackable prizes. |

**Calendar fit (guide's call, ~4 days to 2026-12-27 17:00 UTC):** feasible only for a tight single-flow MVP. Suggested budget: 0a+0 today (≤3h) → Step 1 + 1.5 tomorrow AM → Step 2 build Dec 24 PM–Dec 26 → demo video Dec 26 night → submit by Dec 27 ~08:00 UTC (9h buffer before 17:00 UTC). Feature freeze Dec 26 evening.

## Step status
| Step | Status | Artifact / result | Seat settings |
|---|---|---|---|
| 0a | pending | — | — |
| 0 | pending | — | — |
| 1 | pending | — | — |
| 1.5 | pending | — | — |
| 2 | pending | — | — |
| 2.5 | pending | — | — |
| 3 | pending | — | — |

## Next action
User pastes the Step 0a kickoff (prepared in the guide session) into a fresh session at tier `top` / effort `high`, Chrome extension connected.

## Open blockers
1. **Eligibility — "for students".** Site says a free online AI hackathon for students. User must confirm they are eligible (Devpost rules page, read in 0a) before sinking the build; if not, prizes/placement are at risk.
2. **Judging criteria unknown** until 0a reads Devpost via Chrome.
3. **Kit divergence.** `build-system` (`seesaw-frontend`) is 6 ahead / 18 behind `origin/main` (Codex routing + demo-studio speed/Kokoro-fallback fixes); has an uncommitted `frontend-history.md` edit (4 history rows from earlier builds). Doesn't block 0a/0/1/1.5/2. **Before Step 2.5** merge `origin/main` into `seesaw-frontend` in the kit (user's call; conflicts possible in shared docs).
4. **Discord #participant-perks** is login-gated — user to paste perk details into the pack as a recorded gap-fill.
