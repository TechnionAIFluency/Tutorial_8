"""The SkyDrop MCP server: the tool menu that lets an agent use drone.py.

MCP (Model Context Protocol) is a standard way for an agent to call a tool.
This file is the menu. Each function marked @mcp.tool() is one dish on it:
  - its NAME and DOCSTRING tell the agent what it does and when to use it;
  - its TYPED INPUTS (distance_km: float, ...) become the form the agent fills in;
  - its ANSWER is JSON text the agent reads.
The kitchen is drone.py: the server never computes a number itself.

Rules (docs/spec.md, SC7):
  1. Send the limit back with the number (reserve_wh), so the agent never has to remember it.
  2. A refused input comes back as text the agent can read, not a crash.
  3. No tool searches. Finding the best answer is the agent's job.

Every plan_delivery call is written to runs/calls.jsonl, one line per call. Run through ask.sh (no shell, no file
edits), the agent cannot change that record, so you can check its story against it.

Copilot starts this file by itself (see .mcp.json). To check it by hand:
    uv run tools/check_server.py
"""
import json
import os
import time
from pathlib import Path

from mcp.server import MCPServer

import drone

mcp = MCPServer("skydrop")
LOG = Path(os.environ.get("SKYDROP_LOG") or Path(__file__).parent / "runs" / "calls.jsonl")


def log_call(tool, inputs, answer):
    """Add one line to the call log: when, which tool, what went in, what came out."""
    LOG.parent.mkdir(parents=True, exist_ok=True)
    line = {"time": time.strftime("%H:%M:%S"), "tool": tool, "inputs": inputs, "answer": json.loads(answer)}
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")
    return answer


@mcp.tool()
def plan_delivery(distance_km: float, payload_kg: float, headwind_ms: float = 0.0) -> str:
    """Plan ONE delivery: out with the parcel, back empty. Can the drone do it?

    Args:
        distance_km: one way, in km (more than 0).
        payload_kg: the parcel, in kg (0 to 3.0).
        headwind_ms: wind against the drone on the way out, in m/s (0 up to, not including, 15).

    Returns JSON: the energy used, the battery left at landing, the reserve it must keep, and feasible (true/false).
    """
    inputs = {"distance_km": distance_km, "payload_kg": payload_kg, "headwind_ms": headwind_ms}
    try:
        plan = drone.plan_delivery(distance_km, payload_kg, headwind_ms)
    except ValueError as err:                      # SC3, SC4: a refused input comes back as text
        return log_call("plan_delivery", inputs, json.dumps({"error": str(err)}))
    return log_call("plan_delivery", inputs, json.dumps({
        "distance_km": plan.distance_km,
        "payload_kg": plan.payload_kg,
        "headwind_ms": plan.headwind_ms,
        "energy_used_wh": round(plan.energy_used_wh, 2),
        "battery_left_wh": round(plan.battery_left_wh, 2),
        "reserve_wh": drone.RESERVE_FRACTION * drone.BATTERY_WH,   # the limit, sent with the number
        "feasible": plan.feasible,
    }))


# Part 2 · your turn: add the second tool here, drone_limits().


if __name__ == "__main__":
    mcp.run()          # wait for an agent, and answer it (over stdin and stdout)
