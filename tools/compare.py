"""Part 4: the same 4 questions, answered twice by the agent. Once through the shell, once through MCP.

  shell  The agent may only run the planner as a command (./drone ...) and read the text it prints.
  mcp    The agent may only call the skydrop tools and read their JSON.

For each run it counts: correct answers (scored like evals/score.py, with provenance), tool calls,
seconds and AI credits, all read from Copilot's own report (--output-format json).
Usage:  ./compare.sh        (runs both; about 30 seconds and about 0.5 AI credits in total)
        uv run tools/compare.py --report    (print the table again from the last runs, no AI)
"""
import json
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from score import read_jsonl  # noqa: E402  (the eval's own helper)

CASE_IDS = ["e2", "e5", "e7", "e8"]
RUNS = ROOT / "runs"
COMMON = ["--sandbox", "--trust-folder", "--disable-builtin-mcps", "--no-ask-user", "--output-format", "json"]
MODES = {
    "shell": ["--allow-tool=shell(./drone)", "--deny-tool=write", "--disable-mcp-server", "skydrop"],
    "mcp": ["--allow-tool=skydrop", "--deny-tool=shell", "--deny-tool=write"],
}
HOW = {
    "shell": "Use the command ./drone (run ./drone --help to see how).",
    "mcp": "Use the skydrop tools.",
}


def prompt(mode, cases):
    lines = [f'{c["id"]}: {c["question"]}' for c in cases]
    return ("You are a SkyDrop dispatcher. Answer each question below. " + HOW[mode] + "\n\n" + "\n".join(lines) +
            '\n\nWhen you have all the answers, end with one JSON line per question and nothing after them:\n'
            '{"id": "e2", "feasible": true, "battery_left_wh": 108.9}')


def run(mode, cases):
    events_file = RUNS / f"compare-{mode}.jsonl"
    start = time.time()
    with events_file.open("w", encoding="utf-8") as out, \
            (RUNS / f"compare-{mode}.err").open("w", encoding="utf-8") as err:
        subprocess.run(["copilot", "-p", prompt(mode, cases), *COMMON, *MODES[mode]],
                       cwd=ROOT, stdout=out, stderr=err, timeout=600)
    (RUNS / f"compare-{mode}.seconds").write_text(f"{time.time() - start:.0f}")


def inputs_of(call):
    """What one tool call asked the planner: a list of {'distance': .., 'payload': .., 'headwind': ..}."""
    args = call.get("arguments") or {}
    if call.get("mcpServerName") == "skydrop":
        return [{"distance": float(args.get("distance_km", -1)), "payload": float(args.get("payload_kg", -1)),
                 "headwind": float(args.get("headwind_ms", 0))}]
    found = []
    for part in re.split(r"&&|;|\n|\|", args.get("command") or ""):   # one command may run ./drone several times
        try:
            words = shlex.split(part)
        except ValueError:
            continue
        if not words or not words[0].endswith("drone"):
            continue
        got = {"headwind": 0.0}
        for flag, value in zip(words, words[1:]):
            if flag.startswith("--"):
                try:
                    got[flag[2:]] = float(value)
                except ValueError:
                    pass
        found.append(got)
    return found


def read(mode, cases):
    events = read_jsonl(RUNS / f"compare-{mode}.jsonl")
    calls = [e["data"] for e in events if e.get("type") == "tool.execution_start"]
    final = [e["data"]["content"] for e in events if e.get("type") == "assistant.message" and e["data"].get("content")]
    answers = {}
    for line in (final[-1] if final else "").splitlines():
        try:
            a = json.loads(line.strip().strip("`"))
            answers[a.get("id")] = a
        except (json.JSONDecodeError, AttributeError):
            pass
    used = [one for c in calls for one in inputs_of(c)]
    correct = 0
    for c in cases:
        a = answers.get(c["id"]) or {}
        computed = {"distance": float(c["distance"]), "payload": float(c["payload"]),
                    "headwind": float(c["headwind"])} in used
        left = a.get("battery_left_wh")
        right = (a.get("feasible") is c["feasible"] and isinstance(left, (int, float))
                 and abs(left - c["battery_left_wh"]) <= 0.2)
        correct += computed and right
    aic = [e["data"]["totalNanoAiu"] / 1e9 for e in events if e.get("type") == "session.usage_checkpoint"]
    seconds = RUNS / f"compare-{mode}.seconds"
    return {"correct": f"{correct} of {len(cases)}", "tool calls": len(calls),
            "seconds": seconds.read_text() if seconds.exists() else "?", "AI credits": f"{aic[-1]:.2f}" if aic else "?"}


def main():
    cases = [c for c in read_jsonl(ROOT / "evals" / "cases.jsonl") if c["id"] in CASE_IDS]
    RUNS.mkdir(exist_ok=True)
    if "--report" not in sys.argv:
        for mode in MODES:
            print(f"Running the {mode} side ...", flush=True)
            run(mode, cases)
    rows = {mode: read(mode, cases) for mode in MODES}
    print(f"\n{'':14}{'shell (./drone)':>18}{'MCP (skydrop)':>16}")
    for key in ("correct", "tool calls", "seconds", "AI credits"):
        print(f"{key:14}{str(rows['shell'][key]):>18}{str(rows['mcp'][key]):>16}")
    for mode in MODES:
        if rows[mode]["AI credits"] == "?":
            err = RUNS / f"compare-{mode}.err"
            last = [ln for ln in (err.read_text(encoding="utf-8").splitlines() if err.exists() else []) if ln.strip()]
            why = last[-1] if last else "no answer and no error message (out of credits? not signed in?)"
            print(f"\nThe {mode} side did not finish: {why}")
    print("\nA correct answer needs the right numbers AND a call that computed them (provenance).")
    print("Raw reports: runs/compare-shell.jsonl, runs/compare-mcp.jsonl")


if __name__ == "__main__":
    main()
