# Momen — DEEP

Fetched 2026-12-23. Site https://momen.app · docs https://docs.momen.app/docs/ · pricing https://momen.app/pricing/

## What they reward
No Momen prize. They supply credits: $100 per participant, and $2,000 per member for each top-3 team.

## What the credits are for
Momen is a no-code web app builder with a managed backend: PostgreSQL, server workflows (Actionflows), AI agents, sign-in, permissions, file storage and payments. **Exactly what the $100 can buy (plan, add-ons or AI points) and when it expires is not published.** The Dec 22 workshop has already taken place.

## Two ways to use it
1. **Whole app** in the visual editor.
2. **Backend only (headless):** keep your own React frontend and call Momen's GraphQL API.
   - HTTP: `https://villa.momen.app/zero/{projectExId}/api/graphql-v2`
   - WebSocket: `wss://villa.momen.app/zero/{projectExId}/api/graphql-subscription`
   - Copy the real URLs from Developer access in the editor.

Claude Code plugin: `claude plugin marketplace add momen-tech-org/momen-nocode-plugin`, then `claude plugin install momen-nocode@momen`. Docs: https://docs.momen.app/docs/build_with_ai/bring_your_own_agent/

## Plans
| Plan | Price | Key limits |
|---|---|---|
| Free | $0 | **preview access only**, 1 API, 1 Actionflow, 1 AI agent, 20 MB database, 100,000 AI points a month |
| Basic | $33 per project a month, billed annually | custom domain, unlimited agents, 1,000,000 AI points |
| Pro | $85 per project a month, billed annually | payments, SSO, 5,000,000 AI points |

The pricing page also lists 50% off for verified students.

## Claiming
Code in Discord #participant-perks (gated). Needs a Momen account, which the user creates.

## Gotchas
- The admin bearer token bypasses permissions. Never ship it in a client or commit it.
- Backend changes must be synced or published before the API schema updates.
- A no-code build may be harder to show in the required source repository (our note).
