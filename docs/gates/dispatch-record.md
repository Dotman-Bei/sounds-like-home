# Dispatch record

One row per task of the Step 2 build, written by the orchestrator (`claude-opus-5-6`, effort high) as each task finishes.
Each task goes to a fresh Claude Code subagent. The orchestrator then runs the gate again, checks which files changed,
reads the diff and commits.

- **Model** is the model the task was sent to, as resolved by the boot probe.
- **Effort** is the plan's effort, raised to the tier's floor (`top` medium, `standard` high).
- **Agent type:** the first tasks went to `general-purpose`, because the `executor-*` types were installed at boot and
  only loaded a few minutes later. Model and effort were set on every spawn, so only the agent's name and tools differ.
- Tasks 36 and 37 also wait for Task 46, on the builder's instruction. The manifest does not say so.

| Task | Agent type | Model | Effort | Result |
|---|---|---|---|---|
| 1. Project setup and names in ten scripts | general-purpose | `claude-sonnet-5-6` | high | gate passed first time, 17 tests; builder approved the diff; commit `179d49c` |
| 3. Download the place data | general-purpose | `claude-sonnet-5-6` | high | gate passed first time, 3 tests; the six files were already downloaded; commit `1cb3515` |
| 2. Packed texts and distances | general-purpose | `claude-sonnet-5-6` | high | gate passed first time, 4 tests; commit `1169a1c` |
| 12. Client for the AI service | general-purpose | `claude-opus-5-6` | medium | gate passed first time, 11 tests; commit `c758dbc` |
| 26. Daily limit on AI calls | general-purpose | `claude-opus-5-6` | medium | gate passed first time, 6 tests; commit `8f9cce4` |
| 34. Hosting files and a site check | general-purpose | `claude-sonnet-5-6` | high | gate passed first time, 9 tests; commit `abc519c` |
| 29. Web project, types and API client | general-purpose | `claude-sonnet-5-6` | high | gate passed first time, 4 tests and the type check; commit `dc0ae77` |
| 4. Build towns, natural features, stations and trains | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 3 tests; 558,037 places, 8,697 stations, 5,183 trains; commit `6f09b25` |
| 30. Rules for clues and short texts | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 12 tests; commit `c309cd7` |
| 5. Build official villages and OpenStreetMap places | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 2 tests; 687,552 official villages, 96.1% placed by sub-district; commit `a665f8d` |
| 31. State of the Find page | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 8 tests; commit `f3e4039` |
| 32. State of the Story page | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 2 tests; commit `8e3757c` |
| 7. Sound-alike model, learned from spelling pairs | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 5 tests; 10,572 fitting, 1,596 settings and 2,458 held-out pairs; commit `def8236` |
| 6. Load every place into memory | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 5 tests; commit `12fc6be` |
| 8. Fast search by letter pairs | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 5 tests; search size 5,000; commit `bf0b436` |
| 9. Score every place on one clue | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 19 tests, including the rule that no clue can remove a place; commit `14bb35f` |
| 10. Choose the next question | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 7 tests; commit `c0c99be` |
| 14. Cases and the rule for a hit | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 8 tests; commit `5fd2054` |
| 11. Shortlist, evidence and the whole engine | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 24 tests; commit `a38d6d7` |
| 13. Read notes into clues, and ask an AI for guesses | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 7 tests; no real AI call; commit `5b631e7` |
| 27. Web server | executor-high | `claude-opus-5-6` | high | gate passed first time, 24 tests; commit `1536557` |
| 28. One command to run everything | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 4 tests; commit `ffc6f25` |
| 15. Ordinary fuzzy search, measuring and tuning | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 10 tests; settings chosen on the six tuning cases only; commit `0a74bd8` |
| 16. Lock and run order | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 5 tests; the six tuning cases were run; commit `bc3f366` |
| 18. The claim rule and the results file | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 10 tests; claim rule fixed before any new case is run; commit `18a96cf` |
| 17. Steps that call the AI models | executor-high | `claude-sonnet-5-6` | high | gate passed first time, 9 tests; no real AI call; commit `06e4003` |
| 33. Check that page types match the server | executor-high | `claude-sonnet-5-6` | high | gate passed first time: the full Python suite; commit `f706196` |
| 12, follow-up. Malformed AI replies | none: orchestrator, by hand | `claude-opus-5-6` | high | one-word fix and its test, approved by the builder before the settings lock; 12 tests; commit `5cffa82` |
| 19. Choose the AI models (uses the key) | none: the builder ran it | `no agent` | n/a | gate passed; `gemma-4-31b-it` reads notes, `glm-5.2` guesses alone; commit `d3322f0` |
| 20. Lock the settings | executor-high | `claude-sonnet-5-6` | high | gate passed; 34 files locked before any new case was run; commit `b0992ea` |
| 21. Run the new cases | executor-high | `claude-sonnet-5-6` | high | gate passed; the 18 new cases were run once; commit `c754755` |
| 22, extra script. Mishearings with a longer answer limit | none: orchestrator, by hand | `claude-opus-5-6` | high | approved by the builder after a repeated `too-long` fault; 4 tests; no locked file changed; commit `afb0161` |
| 22. Run the AI alone on the new cases (uses the key) | none: the builder ran it | `no agent` | n/a | gate passed; `glm-5.2` answered all 18 cases, `glm-5.3-flash` wrote the mishearings with the separate script; commit `b6760ad` |
| 26, follow-up. Empty answers from the counter | none: orchestrator, by hand | `claude-opus-5-6` | high | small fix and its tests, approved by the builder; 8 tests; commit `a2f1e04` |
| 23. Score held-out spellings and mishearings | executor-high | `claude-sonnet-5-6` | high | gate passed first time; each test run once; commit `55add22` |
| 24. Run the Lion case last | executor-high | `claude-sonnet-5-6` | high | gate passed first time; run once; commit `6712081` |
| 25. Publish the results file | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `4b82873` |
| 38. Design tokens, fonts and shared styles | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `65e9764` |
| 39. Page frame, router and the About page | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `efc2eaf` |
| 43. Notes and clues for the Find page | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `f7c18ab` |
| 40. The field of station dots | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `1663dc0` |
| 41. The Story page | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `03cb6f4` |
| 42. The Results page | executor-high | `claude-sonnet-5-6` | high | gate passed first time; the orchestrator fixed one wording ("1 hours") that the agent reported; commit `b3d41b9` |
| 44. The shortlist and the Find page | executor-high | `claude-sonnet-5-6` | high | gate passed first time; the orchestrator fixed two small faults that the agent reported; commit `7458095` |
| 45. Ask this next | executor-high | `claude-sonnet-5-6` | high | gate passed first time; commit `4cf2fe4` |
| 46. Look at every page in a real browser | executor-high | `claude-sonnet-5-6` | high | gate passed first time, but the agent found five differences from the design in the pictures and reported BLOCKED; the orchestrator fixed them (commit `602b11d`), then the gate passed again; commit `7251024` |
| 36. README and licence | executor-high | `claude-sonnet-5-6` | high | gate passed first time; the agent corrected several facts in the planned text; commit `7a8a420` |
| 35. Test deploy of the server and data (needs the builder) | none: the builder deployed, the orchestrator checked and wrote the record | `claude-opus-5-6` | high | gate passed first time; size and memory not read; commit `4d61514` |
| 37. Full deploy (needs the builder) | none: the builder deployed, the orchestrator checked and wrote the record | `claude-opus-5-6` | high | gate passed first time, with one AI reading; every live page also passed in a real browser, after two loading failures on a slow connection; the daily counter shares another project's database, approved by the builder; commit `ab9a4e9` |
