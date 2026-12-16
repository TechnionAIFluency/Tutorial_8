"""Your project's MCP server (M4: one real engineering tool connected and in use).

Copy this file into your project repo, with mcp.json renamed to .mcp.json next to it. Then change the four places
marked CHANGE. Keep the three rules from SkyDrop (Tutorial_8, docs/spec.md, SC7):
  1. send the limits back with the numbers;
  2. a refused input comes back as text, not a crash;
  3. no tool searches or optimises: one call = one run of your ground. The search is the agent's job.

What your project needs once:
  uv add "mcp>=2.3,<3"                     the MCP library (version 2: MCPServer, not the older FastMCP)
  uv add --dev pytest pytest-asyncio       for the boundary test (templates/test_my_server.py)
  in pytest.ini, under [pytest]:  asyncio_mode = auto  and  pythonpath = .   (so tests/ can import my_server)

Check it without AI, from ~/Tutorial_8:   uv run tools/check_server.py ~/ai-fluency-project

Your ground is a program, not a Python module? Call it inside the tool instead of my_ground.run(), for example
    out = subprocess.run(["./my_solver", str(x), str(y)], capture_output=True, text=True, timeout=60)
and return the numbers you read from out.stdout as JSON.
"""
import json

from mcp.server import MCPServer

import my_ground          # CHANGE 1: import your ground (your solver, simulator or evaluator)

mcp = MCPServer("my-ground")          # CHANGE 2: a short name; use the same name as the key in .mcp.json


@mcp.tool()
def run_once(x: float, y: float) -> str:            # CHANGE 3: the tool's name, your ground's inputs, the docstring
    """Run the ground ONCE for these inputs and return the result with its limits.

    Args:
        x: what x is, its unit, and its allowed range.
        y: what y is, its unit, and its allowed range.
    """
    # CHANGE 4: the body. Call your ground with these inputs; send back your inputs, the result and your limits.
    try:
        result = my_ground.run(x, y)
    except ValueError as err:
        return json.dumps({"error": str(err)})
    return json.dumps({"inputs": {"x": x, "y": y}, "result": result, "limits": my_ground.LIMITS})


if __name__ == "__main__":
    mcp.run()
