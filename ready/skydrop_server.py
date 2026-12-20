"""The skydrop MCP server: one tool, max_distance_km, in front of the planner (drone.py).

It is ready to use. In class (Tutorial 8, Part 2) you copy it from ready/ into the project folder, read its four
parts (PART 1 to 4 below) and connect it to Copilot. For your own project (M4) you start from
templates/my_server.py: the same file, with the same four places marked CHANGE 1 to 4 for you to fill in.

Three rules (docs/spec.md, SC7):
  1. send the limits back with the numbers;
  2. a refused input comes back as text, not a crash;
  3. no tool searches or optimises: one call = one run of the planner. The search is the agent's job.

Every call is written to runs/calls.jsonl, so you can check the agent's story against what really happened:
    uv run tools/show_calls.py
"""
import json
import os
import time
from pathlib import Path

from mcp.server import MCPServer

import drone             # PART 1 · the kitchen: the tested planner. The server computes nothing itself.

mcp = MCPServer("skydrop")            # PART 2 · the server and its name: the same name as the key in .mcp.json
LOG = Path(os.environ.get("CALL_LOG") or Path(__file__).parent / "runs" / "calls.jsonl")


def reply(inputs, answer):
    """Write one line to the record (runs/calls.jsonl), then send the answer back as JSON."""
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as record:
        record.write(json.dumps({"time": time.strftime("%H:%M:%S"), "inputs": inputs, "answer": answer}) + "\n")
    return json.dumps(answer)


@mcp.tool()                            # PART 3 · the menu entry: the agent sees its name, inputs and description
def max_distance_km(payload_kg: float, headwind_ms: float = 0.0) -> str:
    """How far away can a customer be, at most, for this parcel and this wind? One way, in km.

    Args:
        payload_kg: the parcel, in kg (0 to 3.0).
        headwind_ms: wind against the drone on the way out, in m/s (0 up to, not including, 15).
    """
    # PART 4 · the work: one call to the planner; the number goes back with the limits.
    inputs = {"payload_kg": payload_kg, "headwind_ms": headwind_ms}
    try:
        km = drone.max_distance_km(payload_kg, headwind_ms)
    except ValueError as err:                   # a refused input comes back as text
        return reply(inputs, {"error": str(err)})
    limits = {"max_payload_kg": drone.MAX_PAYLOAD_KG, "headwind_below_ms": drone.AIRSPEED_MS}
    return reply(inputs, {"max_distance_km": km, "limits": limits})


if __name__ == "__main__":
    mcp.run()          # wait for an agent, and answer it (over stdin and stdout)
