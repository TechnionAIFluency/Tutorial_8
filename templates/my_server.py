"""An MCP server for one function of your ground. Copy it, then change the four places marked CHANGE.

The class example is ready/skydrop_server.py (Tutorial 8, Part 2): this file with the four places filled in for the
drone planner. For your project (M4) you copy this file and wrap your own ground (your solver, simulator or evaluator).

Three rules (Tutorial_8, docs/spec.md, SC7):
  1. send the limits back with the numbers;
  2. a refused input comes back as text, not a crash;
  3. no tool searches or optimises: one call = one run of your ground. The search is the agent's job.

Every call is written to runs/calls.jsonl, so you can check the agent's story against what really happened:
    uv run tools/show_calls.py

What a new project needs once (Tutorial_8 has it already):
  uv add "mcp>=2.3,<3"                     the MCP library (version 2: MCPServer, not the older FastMCP)
  uv add --dev pytest pytest-asyncio       for the boundary test (templates/test_my_server.py)
  in pytest.ini, under [pytest]:  asyncio_mode = auto  and  pythonpath = .   (so tests/ can import your server)

Your ground is a program, not a Python module? Call it inside the tool instead of my_ground.run(), for example
    out = subprocess.run(["./my_solver", str(x), str(y)], capture_output=True, text=True, timeout=60)
and send back the numbers you read from out.stdout.
"""
import json
import os
import time
from pathlib import Path

from mcp.server import MCPServer

import my_ground          # CHANGE 1: import your ground

mcp = MCPServer("my-ground")          # CHANGE 2: a short name; use the same name as the key in .mcp.json
LOG = Path(os.environ.get("CALL_LOG") or Path(__file__).parent / "runs" / "calls.jsonl")


def reply(inputs, answer):
    """Write one line to the record (runs/calls.jsonl), then send the answer back as JSON. No need to change it."""
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as record:
        record.write(json.dumps({"time": time.strftime("%H:%M:%S"), "inputs": inputs, "answer": answer}) + "\n")
    return json.dumps(answer)


@mcp.tool()
def run_once(x: float, y: float) -> str:            # CHANGE 3: name, inputs and docstring
    """Run the ground ONCE for these inputs and return the result with its limits.

    Args:
        x: what x is, its unit, and its allowed range.
        y: what y is, its unit, and its allowed range.
    """
    # CHANGE 4: the body. Call your ground; send back the result and your limits.
    inputs = {"x": x, "y": y}
    try:
        result = my_ground.run(x, y)
    except ValueError as err:                   # a refused input comes back as text
        return reply(inputs, {"error": str(err)})
    return reply(inputs, {"result": result, "limits": my_ground.LIMITS})


if __name__ == "__main__":
    mcp.run()          # wait for an agent, and answer it (over stdin and stdout)
