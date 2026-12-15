"""A template for YOUR project's MCP server (M4: one real engineering tool connected and in use).

Copy it to your project repo, then change the three places marked CHANGE.
Keep the three rules from SkyDrop (docs/spec.md, SC7):
  1. send the limits back with the numbers;
  2. a refused input comes back as text, not a crash;
  3. no tool searches or optimises: one call = one run of your ground. The search is the agent's job.

What your project needs once (as in Tutorial_8):
  uv add "mcp>=2.3,<3"                     the MCP library (version 2: MCPServer, not FastMCP)
  uv add --dev pytest pytest-asyncio       boundary tests are async
  in pytest.ini, under [pytest]:  asyncio_mode = auto

Run it from Copilot with a .mcp.json in your project:
  {"mcpServers": {"my-ground": {"type": "stdio", "command": "uv", "args": ["run", "--quiet", "my_server.py"]}}}

Test it the way Tutorial_8 does (tests/boundary/test_server.py): mcp.call_tool("run_once", {...}), red, then green.
"""
import json

from mcp.server import MCPServer

import my_ground          # CHANGE 1: the module of your ground (your solver, simulator or evaluator)

mcp = MCPServer("my-ground")          # CHANGE 2: a short name for your server


@mcp.tool()
def run_once(x: float, y: float) -> str:            # CHANGE 3: your ground's inputs, with their types and units
    """Run the ground ONCE for these inputs and return the result with its limits.

    Args:
        x: what x is, its unit, and its allowed range.
        y: what y is, its unit, and its allowed range.
    """
    try:
        result = my_ground.run(x, y)
    except ValueError as err:
        return json.dumps({"error": str(err)})
    return json.dumps({"inputs": {"x": x, "y": y}, "result": result, "limits": my_ground.LIMITS})


if __name__ == "__main__":
    mcp.run()
