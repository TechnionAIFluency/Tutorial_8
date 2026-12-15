# Evals: how often is the agent right?

A **test** checks the code: same input, same output, pass or fail.
An **eval** checks the agent: it asks the same kind of question many times and gives a **score**.
The agent is not exact, so one run proves little. We ask for a pass rate, here 80%.

| File | What it is |
| --- | --- |
| `cases.jsonl` | 8 questions a dispatcher might ask, with the right answers (computed with `drone.py`). |
| `answers-example.jsonl` | Answers from an agent run last week. Score it and read why some are wrong. |
| `score.py` | Compares answers to cases and prints the score. |

## Answer format

One line per case, JSON:

```json
{"id": "e1", "feasible": true, "battery_left_wh": 322.2, "command": "uv run drone.py --distance 10 --payload 2"}
```

`command` is required: it is the **provenance** of the number. No command, no point, even if the number happens to
be right.

## Run it

```bash
uv run evals/score.py evals/answers-example.jsonl
```

To make your own answers, ask the agent to answer every question in `evals/cases.jsonl` by **running** `drone.py`,
and to write the results to `evals/answers.jsonl` in the format above.

The eval is not part of CI: an eval is slow, and an agent costs money. In Tutorial 8, `./compare.sh` (Part 4) uses
four of these cases (e2, e5, e7, e8) to compare the shell with the MCP server.
