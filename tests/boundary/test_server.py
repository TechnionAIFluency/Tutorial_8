"""Boundary tests: call the MCP server the way an agent does (docs/spec.md, SC7).

They are red until Part 2, because skydrop_server.py is not in the project folder yet: you copy it from ready/.
The tests call the tool through the same door Copilot uses, so a tool that is missing, misnamed or answers
badly fails HERE, before any agent is involved.

"async def" and "await": the server answers a call a little later, like a reply to a message.
"await" means: wait here for that reply.
"""
import importlib
import json

import pytest


def server():
    """Helper (not a test): the server's menu, or a clear message if skydrop_server.py is not ready yet."""
    try:
        return importlib.import_module("skydrop_server").mcp
    except ModuleNotFoundError as err:
        missing = err.name                       # fail below, outside "except", so the message stays short
    if missing == "skydrop_server":
        pytest.fail("no skydrop_server.py yet: Part 2 copies it from ready/", pytrace=False)
    pytest.fail(f"skydrop_server.py imports {missing}, which does not exist: copy it again from ready/", pytrace=False)


async def call(args):
    """Helper (not a test): call max_distance_km on the menu and read its JSON answer."""
    result = await server().call_tool("max_distance_km", args)
    return json.loads(result.content[0].text)


async def test_sc7_max_distance_km_is_on_the_menu():
    names = {tool.name for tool in await server().list_tools()}
    assert "max_distance_km" in names, f"the menu has {sorted(names)}: copy the server again from ready/"


async def test_sc7_the_answer_is_the_planners_number():
    out = await call({"payload_kg": 1})                 # SC6: 1 kg, no wind
    assert out["max_distance_km"] == pytest.approx(24.545, abs=0.001)


async def test_sc7_the_limits_come_with_the_number():
    out = await call({"payload_kg": 0.5, "headwind_ms": 6})
    assert out["limits"]["max_payload_kg"] == 3.0


async def test_sc7_refused_input_comes_back_as_text():
    out = await call({"payload_kg": 3.5})               # SC3: over 3 kg
    assert "error" in out


async def test_sc7_no_tool_searches():
    names = {tool.name for tool in await server().list_tools()}
    assert not [n for n in names if "heaviest" in n or "best" in n], "finding the heaviest parcel is the agent's job"
