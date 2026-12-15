#!/usr/bin/env python3
"""Score an agent's answers against evals/cases.jsonl.

A test asks: does the CODE give the right answer? (pass or fail)
An eval asks: how OFTEN does the AGENT give the right answer? (a score)

An answer is correct only if all three are true:
  1. `feasible` is right;
  2. `battery_left_wh` is within 0.2 Wh of the right number;
  3. `command` is the drone.py command that computed it, for this case's inputs.
     No command means we cannot tell if the number was computed or generated.

Usage:
  uv run evals/score.py evals/answers-example.jsonl
"""
import json
import shlex
import sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases.jsonl"
PASS_RATE = 0.8   # the eval passes if at least 80% of the answers are correct
TOLERANCE_WH = 0.2


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def command_inputs(command):
    """'uv run drone.py --distance 10 --payload 2' -> {'distance': 10.0, 'payload': 2.0, 'headwind': 0.0}"""
    words = shlex.split(command or "")
    if not any(w.endswith("drone.py") for w in words):
        return None
    found = {"headwind": 0.0}
    for flag, value in zip(words, words[1:]):
        if flag.startswith("--"):
            try:
                found[flag[2:]] = float(value)
            except ValueError:
                return None
    return found


def problem_with(case, answer):
    """Return None if the answer is correct, else a short reason."""
    if answer is None:
        return "no answer"
    inputs = command_inputs(answer.get("command"))
    if inputs is None:
        return "no drone.py command: was this number computed, or generated?"
    for key in ("distance", "payload", "headwind"):
        if inputs.get(key) != float(case[key]):
            return f"the command used {key} = {inputs.get(key)}, the question says {case[key]}"
    if answer.get("feasible") is not case["feasible"]:
        return f"feasible should be {case['feasible']}"
    left = answer.get("battery_left_wh")
    if not isinstance(left, (int, float)) or abs(left - case["battery_left_wh"]) > TOLERANCE_WH:
        return f"battery left should be {case['battery_left_wh']} Wh, not {left}"
    return None


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    cases = read_jsonl(CASES)
    answers = {a.get("id"): a for a in read_jsonl(argv[0])}
    correct = 0
    for case in cases:
        problem = problem_with(case, answers.get(case["id"]))
        if problem is None:
            correct += 1
            print(f"  ok    {case['id']}")
        else:
            print(f"  WRONG {case['id']}: {problem}")
    rate = correct / len(cases)
    verdict = "PASS" if rate >= PASS_RATE else "FAIL"
    print(f"\n{correct} of {len(cases)} correct = {rate:.0%} (needs {PASS_RATE:.0%}): {verdict}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
