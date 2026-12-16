"""Show the server's record of calls, one short line per call (no AI).

The server (made from templates/my_server.py) writes every tool call to runs/calls.jsonl. Run through ask.sh
(no shell, no file edits), the agent cannot change that file, so it is the record to check the agent's story against.

    uv run tools/show_calls.py          # every call in the record
    uv run tools/show_calls.py --last 8 # only the last 8
"""
import argparse
import json
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "runs" / "calls.jsonl"
UNITS = {"payload_kg": "kg", "headwind_ms": "m/s", "distance_km": "km"}


def short(line):
    """One call as one line: time, inputs -> the part of the answer that matters."""
    call = json.loads(line)
    inputs = ", ".join(f"{v:g} {UNITS[k]}" if k in UNITS and isinstance(v, (int, float)) else f"{k}={v}"
                       for k, v in call["inputs"].items())
    answer = call["answer"]
    if "error" in answer:
        result = f"error: {answer['error']}"
    elif isinstance(answer.get("max_distance_km"), (int, float)):
        result = f"at most {answer['max_distance_km']:.2f} km"
    else:
        result = json.dumps(answer)
    return f"{call['time']}  ({inputs})  ->  {result}"


def main():
    parser = argparse.ArgumentParser(description="Show the server's record of calls, one line per call.")
    parser.add_argument("--last", type=int, default=0, help="show only the last N calls")
    args = parser.parse_args()
    if not LOG.exists():
        print("No calls yet: runs/calls.jsonl does not exist. The server writes it when an agent calls a tool.")
        return
    lines = LOG.read_text(encoding="utf-8").splitlines()
    for line in lines[-args.last:] if args.last else lines:
        print(short(line))
    print(f"({len(lines)} call(s) in runs/calls.jsonl)")


if __name__ == "__main__":
    main()
