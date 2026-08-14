# Demo · autoresearch-goal-workflow

**Negative-close slice**: workspace → terminal CandidateBundle handoff →
status branch → honest closeout.

## What this exercises

| Step | Required behavior |
| --- | --- |
| 1 | A Goal workspace names `GOAL.md`, `DATASETS.md`, `inputs/`, and `outputs/`. |
| 2 | The CandidateBundle fixture and manifest agree on schema label and exact `terminal_status`. |
| 3 | `closed_no_candidate` stops before artifacts, Society, reward, or launch. |
| 4 | The client Goal is `complete` while the persisted outer loop remains `DISCOVERING`; runtime, artifact availability, and science remain separate. |

## Fixture boundary

`expected_output/` is a synthetic, sanitized workflow fixture. It is not a
copied MCP schema, captured response, runtime record, independent contract
oracle, or scientific evidence. The eval checks only internal fixture
consistency. `candidate_bundle.json` exercises `closed_no_candidate` without
asserting a candidate or output artifact.

A real client must call `server_info`, then use `tool_search` and `tool_get` to
discover the loop-profile reader and lifecycle operations. Only then may it
read `codex_autoresearch_v1` and use live schemas for state-changing calls.

## Run

```bash
bash run.sh
```
