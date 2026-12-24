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
| Step 3 | Closing pass only. **Preflight skipped:** the one gate left is a free Vercel account, which the user creates. | The Adaption key is done; Upstash is added from the Vercel dashboard in Task 37. |
| Frontend | seesaw reference at Step 1.5; superstate ineligible (last-3 rule) | User's directive. |

**Calendar fit (guide's call):** ~94 h left at 2026-12-23 19:00 UTC. Tight single-flow MVP only. Budget: Step 0 tonight → 1 + 1.5 Dec 24 AM → Step 2 Dec 24 PM – Dec 26 → demo video Dec 26 night → submit Dec 27 by ~08:00 UTC. Feature freeze Dec 26 evening. Any model training must finish before the freeze.

## Step status
| Step | Status | Artifact / result | Seat settings |
|---|---|---|---|
| 0a | **done, verified** | pack commit `5a1b272`, tollgate `3d0a840`. Guide spot-checked the live rules page 2026-12-23: eligibility, equal weights, dates, repo rule match. Prize/video facts come from the Devpost overview via the pack (not re-checked). | `claude-opus-5-6`; effort high per kickoff |
| 0 | **done, verified** | `docs/idea-forge/2026-12-23-sounds-like-home-brief.md` (`ef37f17`). Guide checked: pushed, rename in place, must-haves + feasibility notes + accounts present. The pasted architect block omitted the Stack-requirements deliverable and the Stage-1 line; guide's kickoff restores them. | top tier per kickoff; model id not reported to guide |
| 1 | **done, verified** | spec, five plans (37 tasks), manifest, submission draft, stack rows (`9f8c079`). Guide checked 2026-12-24: manifest matches the plans (files, deps, effort, gate, commit), no cycles, every `requires` provided upstream; spec approval changes applied; safety rules unchanged; no page markup in plans; 18 new cases + Lion committed before any run (`ddb183e`). Guide did not re-run any task gate. | `claude-opus-5-6` per tollgate routing |
| 1.5 | **done, verified** | Reference: Frank Chimero; `docs/design/frontend-reference.md`, `2026-12-24-frontend-ui.md` (Tasks 38-46), `7cc1f20`. Guide checked: not among the last 3 references, manifest matches the plans at 46 tasks, page tasks wait for Task 22, spec and other plans unchanged. Guide did not re-run the page tests. | `claude-opus-5-6` (reported) |
| 2 | **done, verified** | 46 tasks; live at https://sounds-like-home.vercel.app (`594d308`). Guide checked 2026-12-24: four pages and health answer 200, record and README link present, locked-evaluation claims as reported. Test suites were run by the orchestrator, not re-run by the guide. | `claude-opus-5-6` orchestrator |
| 2.5 | **done, verified** | Video public: https://youtu.be/Gt_X121eK2g (script, recorder, screenshots committed, last `23c41a5`). Guide checked 2026-12-25: file 2:51, 1080p, -14.6 LUFS, captions and frames match the script; YouTube lists it publicly on the builder's channel. The guide did not listen to the audio. Two takes: take 2 adds the follow-up question (top village 3% to 34%). | tier standard · effort high |
| 3 | next | closing pass; kickoff handed over 2026-12-25 | tier top · effort high |

## Next action
User chooses repository access (public, or private and shared with team@forgehacks.dev). Then Step 3 closing in a fresh session (`/model opus`, `/effort high`) with the guide's kickoff. Submit on Dec 25 or 26; the deadline is Dec 27 17:00 UTC.

## Open blockers
1. ~~Eligibility~~ — resolved 2026-12-23: user confirms they are a current student.
2. **Unanswered by organizers:** Adaption prize criteria · Vixentio evidence + access tier. One email to team@forgehacks.dev covers them; user sends.
3. **Kit divergence.** `seesaw-frontend` is 6 ahead / 18 behind `origin/main`, with an uncommitted `frontend-history.md` edit. **Merge `origin/main` before Step 2.5** (user's call).
4. **Discord #participant-perks** codes — user to fetch (or ask team@forgehacks.dev).
5. ~~Adaption key~~ — resolved 2026-12-23: `ADAPTION_API_KEY` set, 500 credits claimed, a chat call replied. New sessions see it after a VS Code restart.
6. **Devpost security check** — the idea-forge session ran ~130 searches in the user's Chrome and a security check appeared. User confirms the site loads before Dec 27. Later seats: no bulk Devpost browsing.

## Step 1 notes (2026-12-24)
- **Human stops in Step 2:** Tasks 19 and 22 (use the key), 35 and 37 (deploy, need a Vercel account).
- **Disclosed mistake:** the held-out spelling sample was scored once during planning; spec §13 and the Results page text say so.
- **Case `new-02`:** PressReader shows only the first paragraph without payment. Search excerpts of it (checked by the guide) say the girl gave "Salarpur", then that her brother studied in Dadri, and police found the Jarcha-area Salarpur. Matches the case as coded; full page still unread.
- **Licence:** MIT for code (architect's choice; user may change before Task 36).
- **Downloads:** `data/raw/` added to `.git/info/exclude`, because `.gitignore` only arrives with Task 1.

## Step 1.5 notes (2026-12-24)
- **Reference screenshots:** kept on disk only (`docs/design/ref/`, in `.git/info/exclude`). Removed from the latest commit and force-pushed with the user's approval, before any settings lock. The links to them in the design record work only on this machine.
- **API key:** visible to new sessions after the VS Code restart on Dec 24.

## Step 2 and 2.5 notes (2026-12-24)
- **Measured:** new cases, first ten: ours 12/18, fuzzy search 13/18, AI alone 11/18. Held-out names first place: 310/1,000 against 183. Saroo Brierley's station: rank 25 of 8,697. The video must show these as they are.
- **Video rule:** 3 minutes or less and **public** (not unlisted), per `event.md`.
- **Counter:** shares Truva's Upstash database (user approved). Truva's code has no `ai-calls` key and no flush.
- **README review claim:** confirmed from the architect session log (one reviewer agent per architect plan).
- **Video kit:** `build-system-demo` (worktree at `origin/main` 5c8eb43); no merge of the kit branch needed.
- **Open for Step 3:** repo public or shared (check what a public repo exposes first, including commit author email and the guide/tollgate docs); Devpost username; lessons paragraph; open the live site before judging (slow first load).

## Design fixes (2026-12-24)
- The user asked whether the app matched the reference. Guide compared the live pages: label font, bar alignment, late fonts and underline colour differed. Fixed, reviewed from screenshots by the guide, deployed (`7d6d04f`, record `838d029`). Guide checked: pushed, five URLs answer 200, new font in the live stylesheet.

## Calendar fit after Step 0
Fits, tight. Riskiest: the AI-alone baseline may match the ranking (day-1 check); data downloads on a slow connection; search speed over ~614k names. Sequence money shot + results page before polish. Do not hand-trim the brief.
