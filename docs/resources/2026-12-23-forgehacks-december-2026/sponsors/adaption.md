# Adaption — DEEP

Fetched 2026-12-23. Site https://adaptionlabs.ai · docs https://docs.adaptionlabs.ai (index: `/llms.txt`, full text: `/llms-full.txt`)

## What they reward
Two $100 cash prizes: **Best Use of Adaption** and **The Adaption Prize**. **Neither has published criteria** on Devpost, the event site or the kickoff update, and a web search found none. Ask team@forgehacks.dev or check Discord.

Weak signal only: their Dec 21 workshop covered fine-tuning custom models with or without your own data. That points at Adaptive Data and AutoScientist, but it is not a stated criterion.

## Products
| Product | What it does |
|---|---|
| Adaptive Data | imports a dataset, improves it, can expand, translate or localize it, and can invent one from a description |
| AutoScientist | trains a model on your dataset, iterating on data and recipe; you can download the best checkpoint |
| Responses API / inference stacks | hosted open models with tools: file search with citations, web search, code execution, MCP connectors, memory |

## Setup
- `pip install adaption`; the Responses API needs SDK 0.17.0 or later.
- Env var: `ADAPTION_API_KEY`. Create the key in the app under Settings → API keys (needs an account; the user does this).
- Claude Code: `claude plugin marketplace add adaptionlabs/adaption-claude-plugin`, then `claude plugin install adaption@adaption`. MCP endpoint: `https://api.prod.adaptionlabs.ai/api/v1/mcp` (OAuth).

## Entry points (Python, `client = Adaption()`)
| Need | Call |
|---|---|
| Model response | `client.responses.create(model=..., input=..., instructions=..., tools=...)` → `.output_text` |
| List usable models | `client.models.list(type="hosted")` |
| Upload data | `client.datasets.upload_file(path)`; add `processing_mode="raw"` + `column_mapping` for training-ready data |
| Import from Hugging Face / Kaggle | `client.datasets.create(source={"url": ..., "files": [...]})` |
| Cost check | `client.datasets.adapt(..., estimate=True)` → `.estimated_credits_consumed` |
| Improve data | `client.datasets.adapt(dataset_id, column_mapping=..., job_specification={"max_rows": n})` |
| Wait / download | `client.datasets.wait_for_completion(id)` · `client.datasets.download(id, file_format=...)` |
| Search your data | `datasets.index` with `text_columns`, poll `datasets.get_retrieval_index`, then the `file_search` tool with `dataset_ids` |
| Train | `client.autoscientist.create(dataset_id=..., model=..., augmentation_domain_rows=..., augmentation_general_rows=...)` |
| Training result | `client.autoscientist.wait_for_completion(run.id)` → `.best_win_rate`, `.download_available` |

## Hosted models (credits per 1M tokens, input / output)
| Model ID | In | Out | Context | Images |
|---|---|---|---|---|
| `gemma-4-26b-a4b-it` | 0.077 | 0.26 | 256,000 | yes |
| `gemma-4-31b-it` | 0.09 | 0.34 | 256,000 | yes |
| `qwen4-35b-a3b` | 0.06 | 0.36 | 1,048,576 | yes |
| `glm-5.3-flash` | 0.15 | 0.50 | 1,048,576 | yes |
| `deepseek-v4.1-flash-1017` | 0.30 | 1.20 | 1,048,576 | yes |
| `qwen3.5-397b` | 0.55 | 3.50 | 131,072 | yes |
| `glm-5.2` | 1.40 | 4.40 | 786,432 | no |

Two SEA-LION models are also hosted. Source: https://docs.adaptionlabs.ai/inference-stacks/models/

## Limits and gotchas
- **500 participant credits.** At these rates inference is cheap. Training cost is **not published**; request an estimate where the tool supports one.
- **Training takes hours** per their runbook; the SDK wait defaults to a four-hour timeout. Plan for it before the feature freeze.
- Minimum effective rows (yours plus augmentation): 1,000 for some models (e.g. `Qwen/Qwen3.5-4B`, `openai/gpt-oss-20b`), 10,000 for others. They recommend 20,000 for quality.
- Expanding a dataset costs 1 credit per 100 rows per block, on top of adaptation.
- Inventing data is capped at 5,000 rows per request on the Free plan; translated rows are billed but do not count toward the cap.
- Multimodal datasets cannot be augmented.
- Parquet downloads arrive as a `.tar.gz` of shards. Binary downloads need SDK 0.9.0 or later.
- The API cannot attach datasets to a stack yet; that is done in the app.
- Synthetic health or safety data needs clear labelling in the submission (our note, not a rule).
