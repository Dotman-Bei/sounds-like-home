# Runsheet — ForgeHacks December 2026

Guide session started 2026-12-23. Guide seat: `claude-sonnet-5-5` at open, `claude-sonnet-5-6` from the Step 0a review (user switched); tier standard, effort high (user-attested).

## Event
- **Name / URLs:** ForgeHacks December 2026 — https://forgehacks-december-2026.devpost.com/ (rules, submission) · https://www.forgehacks.dev/
- **Pack (source of truth for event facts):** `docs/resources/2026-12-23-forgehacks-december-2026/` — start at `INDEX.md`.
- **Format:** free, online. **Current students only.** 13+ (under 18 needs guardian permission). Teams of 1–4. Excluded: Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia.
- **Deadline:** **2026-12-27 12:00 PM ET = 17:00 UTC = 18:00 GMT+1.** Judging Dec 28 – Jan 2; winners Jan 3.
- **Judging:** five equally weighted criteria — Real-World Impact & Relevance (must fit the track) · Technical Implementation & AI Use (not just a wrapper) · Innovation & Creativity · Execution & Completeness · Presentation & Communication.
- **Required to be judged:** demo video ≤3 min, public on YouTube/Vimeo or similar · GitHub repo (public, or private and shared with team@forgehacks.dev) · written description (problem + users, technical approach + AI use, impact) · one track. Screenshots, architecture diagram and deployment link recommended.
- **Tracks (pick ONE):** AI + Education · **AI for Social Good** · AI + Cybersecurity · Open Innovation. Every project also competes for overall 1st/2nd/3rd.
- **Prizes:** overall 1st $93 cash + ~$11.8k non-cash; 2nd/3rd non-cash. Track prize = certificate + recognition + perks TBA, goes to the best track project **outside the overall top 3**. Special: Vixentio $100 + Team month (several AI agents — team-built or in-product) · Best Use of Adaption $100 and The Adaption Prize $100 (no criteria published) · Best Prelint Catch $100 + $2,000 credits (needs PRs during the build + public X/LinkedIn post before deadline) · Tin $300 credits (first 100).
- **Special prizes stack with overall/track: YES** (relayed by the user 2026-12-23; no written organizer statement on file. Keep the written reply if there is one). October had applied one prize per project.

## Project repo
- `Dotman-Bei/sounds-like-home` — private; renamed by idea-forge 2026-12-23 from `forgehacks-december-2026` (created by the guide). Local clone keeps the old folder name: `C:\Users\bamig\Documents\VIBE CODE\Hackathons\forgehacks-december-2026`.
- Use `REPO: Dotman-Bei/sounds-like-home` in every kickoff.
- **Kit checkout:** `C:\Users\bamig\Documents\VIBE CODE\Hackathons\build-system` on branch `seesaw-frontend` (only checkout with Step 1.5). Do NOT use `build-system-main`.

## Tollgate
- Report: `docs/tollgate/2026-12-23-tollgate.md`
- Verdicts: 0a CLEAR · 0 CLEAR · 1 CLEAR · 1.5 CLEAR · 2 CLEAR pending architect stack rows · 2.5 CLEAR for browser scenes, **BLOCKED for native desktop scenes (row 6, computer-use not granted)** · 3 CLEAR (closing).
- Session-scoped rows (5, 6, 7, 12, 13) re-probed by each session that needs them.

## Goal
Win the AI for Social Good track and qualify for first place overall (user's words).
**Guide's reading:** track prize excludes the overall top 3, so these are alternatives. Target = overall top 3; the track win is the floor.

## Strategy decisions
| Decision | Choice | Reason |
|---|---|---|
| Steps | 0a done → 0 → 1 → 1.5 → 2 → 2.5 → 3 | No idea yet; UI needed; video mandatory. |
| Mode | Guided | Approvals at idea choice matter. |
| Step 0 track | AI for Social Good only | User's goal; overall rubric is the same for all tracks. |
| Risk appetite | **safe-feasible** (confirmed) | Innovation ≈20%, under the 30% trigger; ~4 days. Execution + presentation reward a finished, measured demo. |
| Vixentio prize | Pursue (stacks): keep multi-agent evidence (dispatch logs, attribution, README section) | The pipeline is already multi-agent; near-zero cost. Evidence rules unpublished. |
| Adaption | Prefer for idea-forge where low-cost (e.g. hosted inference) and it genuinely helps the core; no model training unless the core needs it | Two $100 prizes that stack; criteria unpublished; training takes hours; needs an account/API key. |
| Prelint prize | **Skip** (guide's recommendation, user may override) | Stacks, but needs a PR-based build planned at Step 1 + a public post revealing the project before judging; time cost too high for ~94 h. |
| Kariaa challenge | Skip | Separate build. |
| Tin credits | User's call | Unrelated to judging. |
| Step 2 review | `checkpoint` for first 2–3 tasks, then `autonomous` (lean; confirm at Step 2 prep) | Time-boxed. |
| Step 2.5 | RUN, browser-recorded | Video required ≤3 min; design the demo to be browser-only. |
| Step 3 | Closing pass (repo share/flip, submission). **Add preflight if the brief needs an API key.** | No chain/deploy expected. |
| Frontend | seesaw reference at Step 1.5; superstate ineligible (last-3 rule) | User's directive. |

**Calendar fit (guide's call):** ~94 h left at 2026-12-23 19:00 UTC. Tight single-flow MVP only. Budget: Step 0 tonight → 1 + 1.5 Dec 24 AM → Step 2 Dec 24 PM – Dec 26 → demo video Dec 26 night → submit Dec 27 by ~08:00 UTC. Feature freeze Dec 26 evening. Any model training must finish before the freeze.

## Step status
| Step | Status | Artifact / result | Seat settings |
|---|---|---|---|
| 0a | **done, verified** | pack commit `5a1b272`, tollgate `3d0a840`. Guide spot-checked the live rules page 2026-12-23: eligibility, equal weights, dates, repo rule match. Prize/video facts come from the Devpost overview via the pack (not re-checked). | `claude-opus-5-6`; effort high per kickoff |
| 0 | **done, verified** | `docs/idea-forge/2026-12-23-sounds-like-home-brief.md` (`ef37f17`). Guide checked: pushed, rename in place, must-haves + feasibility notes + accounts present. The pasted architect block omitted the Stack-requirements deliverable and the Stage-1 line; guide's kickoff restores them. | top tier per kickoff; model id not reported to guide |
| 1 | pending | — | — |
| 1.5 | pending | — | — |
| 2 | pending | — | — |
| 2.5 | pending | — | — |
| 3 | pending | — | — |

## Next action
User pastes the guide's Step 1 (architect) kickoff into a fresh session at tier `top` (opus) / effort `xhigh`; in parallel creates the Adaption account + `ADAPTION_API_KEY` and checks Devpost loads normally in Chrome.

## Open blockers
1. ~~Eligibility~~ — resolved 2026-12-23: user confirms they are a current student.
2. **Unanswered by organizers:** Adaption prize criteria · Vixentio evidence + access tier. One email to team@forgehacks.dev covers them; user sends.
3. **Kit divergence.** `seesaw-frontend` is 6 ahead / 18 behind `origin/main`, with an uncommitted `frontend-history.md` edit. **Merge `origin/main` before Step 2.5** (user's call).
4. **Discord #participant-perks** codes — user to fetch (or ask team@forgehacks.dev).
5. **Adaption key** (`ADAPTION_API_KEY`, user env var) — needed by the day-1 baseline check. User creates it; never in chat or repo.
6. **Devpost security check** — the idea-forge session ran ~130 searches in the user's Chrome and a security check appeared. User confirms the site loads before Dec 27. Later seats: no bulk Devpost browsing.

## Calendar fit after Step 0 (2026-12-23 20:10 UTC, ~93 h left)
Fits, tight. Riskiest: the AI-alone baseline may match the ranking (day-1 check); data downloads on a slow connection; search speed over ~614k names. Sequence money shot + results page before polish. Do not hand-trim the brief.
