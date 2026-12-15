"""Boundary tests: call the MCP server the way an agent does (docs/spec.md, SC7).

A boundary test sits where the agent meets your code: the server's menu.
mcp.call_tool() is the same door Copilot uses, so a tool that is missing,
misnamed or answers badly fails HERE, before any agent is involved.

"async def" and "await": the server answers a call a little later, like a
reply to a message. "await" means: wait here for that reply.
"""
import json

import drone
from skydrop_server import mcp


async def call(name, args):
    """Helper (not a test): call one tool on the menu and read its JSON answer."""
    result = await mcp.call_tool(name, args)
    return json.loads(result.content[0].text)


async def test_sc7_plan_delivery_is_on_the_menu():
    names = {tool.name for tool in await mcp.list_tools()}
    assert "plan_delivery" in names


async def test_sc7_no_tool_searches():
    names = {tool.name for tool in await mcp.list_tools()}
    assert not [n for n in names if "best" in n or "max" in n], "searching is the agent's job"


async def test_sc7_answer_has_the_number_and_the_limit():
    out = await call("plan_delivery", {"distance_km": 23, "payload_kg": 2})
    assert out["battery_left_wh"] == 91.11                                  # SC2 table, 23 km
    assert out["reserve_wh"] == drone.RESERVE_FRACTION * drone.BATTERY_WH  # the limit comes with it
    assert out["feasible"] is False


async def test_sc7_refused_input_comes_back_as_text():
    out = await call("plan_delivery", {"distance_km": 10, "payload_kg": 3.5})   # SC3: over 3 kg
    assert "error" in out
