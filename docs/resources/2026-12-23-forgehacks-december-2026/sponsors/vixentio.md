# Vixentio — DEEP

Fetched 2026-12-23. Site https://vixentio.ai · docs https://vixentio.ai/docs · index https://vixentio.ai/llms.txt · full text https://vixentio.ai/llms-full.txt

## What they reward
**The Vixentio Prize:** $100 cash plus 1 month of Vixentio Team for the winning team (up to 5 seats). For the best use of several AI coding agents working together. **Either route counts:** the team built with several agents, or the project itself coordinates them. Source: Devpost overview.

**Evidence required: not published.** Using Vixentio itself is also **not stated as a requirement**.

## What it is
A browser workspace where a team runs coding agents in parallel (Claude Code, Codex, Gemini CLI, OpenCode, Hermes), steers them live, reviews the result and opens a pull request.

## Multi-agent mechanics
- **Plan:** one task split across 2 to 8 agents, each with a role (Implement, Test, Review, Docs, Investigate), its own copy of the project, and dependencies on other agents.
- **Integrate agent:** added when two or more agents write code; it combines the changes into one result.
- **Race:** the same task on 2 to 4 agents; you pick one. Cloud only.
- **Coordinator:** drafts the plan; writes no code and never merges.
- Cloud limit: 3 agents at once per team, up to 2 hours each.

## Evidence we could keep (our suggestion, not their requirement)
- Pull requests: Vixentio writes the description from the task, plan, agents, checks and sign-offs, on a `vixentio/…` branch.
- Screenshots of the Agents page and the approved plan.
- For building with other tools: per-agent branches, commit attribution, dispatch logs, and a README section on who did what.

## Access and cost
| Plan | Price / month | Notes |
|---|---|---|
| Free | $0 | one cloud run, once; 3 drafted plans a day; **starting a multi-agent plan needs a paid plan** |
| Pro | $29.99 | 1,300 Vix |
| Max | $79.99 | 4,200 Vix |
| Team | $39.99 per editor | 1,800 Vix per seat; first trial 14 days, needs a payment method |

50 Vix = $1. Participants get free access through #participant-perks. **Which plan that is, and how many Vix it includes, is not published.** Confirm it covers multi-agent plans before relying on it.

## Gotchas
- **No Windows app.** The web app and cloud agents work in any browser; the desktop app is Mac only.
- Needs the Vixentio GitHub App installed on the repo (a user action).
- A code change needs a Technical sign-off, unless the owner waives it or nobody else can give one. A solo owner can therefore proceed.
- Agents send the code they read to their model provider.
