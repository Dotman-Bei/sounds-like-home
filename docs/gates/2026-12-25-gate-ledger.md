# Gate ledger: ForgeHacks December 2026

Closing pass, opened 2026-12-25 by the gate concierge (`claude-opus-5-6`, tier top, effort high as set by the builder). No earlier ledger exists: the preflight pass was skipped. Nothing below runs until the builder names it.

**Deadline:** 2026-12-27, 17:00 UTC (18:00 GMT+1).

## Session card

| Row | Result | Evidence, 2026-12-25 |
|---|---|---|
| 2. `gh` | PASS | signed in as `Dotman-Bei`, admin of the repository |
| 5. Chrome | PASS | the event page loaded with no security check |
| Devpost identity | PASS | signed in as `Heisbei`, registered for the event; no project started yet |
| 6. Computer use | not granted | no gate needs it |
| 7, 8, 15. Inbox, wallet, key store | N-A | no signup, wallet or new key |

## Gates already closed

| Gate | Status | Evidence |
|---|---|---|
| Tasks 19 and 22: AI models (key) | done | `docs/gates/dispatch-record.md` |
| Tasks 35 and 37: deploys | done | `docs/gates/deployment.json`; five pages and `/api/health` answered 200 on 2026-12-25 |
| Demo video (Step 2.5) | done | https://youtu.be/Gt_X121eK2g is public, not unlisted, 171 seconds |

## Open gates

| # | Gate | Tier | Pass | Tools | Human moment | Risk | Status |
|---|---|---|---|---|---|---|---|
| 1 | Finish the texts: video link in the README and draft; live link, claim sentence, AI-guess line, lessons, diagram and username in the draft; commit and push | A | closing | file edits, `git` | approve the lessons and the diagram | low; no locked file is touched | done: commit `c46c17d`; all server and page tests pass |
| 2 | Repository access: make it public, and add the live link to its GitHub page | A | closing | `gh repo edit` | choose public or shared | anything copied while public stays copied | done: public since 2026-12-25; opened and cloned without signing in; live link added |
| 3 | Start the Devpost project, fill in every field, add the pictures, opt in to the Adaption and Vixentio prizes if offered, save as a draft | A | closing | Chrome | answer any personal question the form asks; add the pictures if the upload tool refuses them | low; not submitted | done: saved as a draft, preview read back; the student and age declaration is left for the builder; the form offers no prize opt-in |
| 4 | Press Submit, including any rules or terms box on that page | A | closing | Chrome | a separate go, after seeing the filled form | visible to the organizers | done: submitted by the builder; Devpost shows "Submitted" at https://devpost.com/software/sounds-like-home |

**Order:** 1, 2, 3, 4. Gate 3 needs 1 and 2, because the form links to the repository and copies the draft.

## Log

- 2026-12-25: ledger written. Lessons and diagram drafted, waiting for approval.
- 2026-12-25: the builder approved the diagram and the lessons (with a new first sentence) and gates 1, 2 and 3. Submit stays a separate go.
- 2026-12-25: the builder solved the CAPTCHA that Devpost showed when the project was started. The agent filled in and saved the draft as `Heisbei`. The short description was cut to Devpost's 200 characters. Not submitted.
- 2026-12-25: the builder ticked the student and age declaration, accepted the rules and terms, and submitted. The agent then checked the status on Devpost. The thumbnail was set before that, at the builder's request. All gates are closed.
