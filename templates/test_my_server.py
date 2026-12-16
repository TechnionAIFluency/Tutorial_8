"""A boundary test for YOUR server: it calls the tool the way an agent does. Copy it into tests/ in your project.

CHANGE the tool name, the inputs and what the answer must contain. Run it before the tool works: red first.

Your project needs, once:  uv add --dev pytest pytest-asyncio   and a pytest.ini with these lines:
    [pytest]
    asyncio_mode = auto
    pythonpath = .
"""
import json

import pytest

import my_server
from my_server import mcp


@pytest.fixture(autouse=True)
def keep_tests_out_of_the_record(tmp_path, monkeypatch):
    monkeypatch.setattr(my_server, "LOG", tmp_path / "calls.jsonl")      # runs/calls.jsonl is for the agent's calls


async def call(name, args):
    """Helper (not a test): call one tool on the menu and read its JSON answer."""
    result = await mcp.call_tool(name, args)
    return json.loads(result.content[0].text)


async def test_the_tool_is_on_the_menu():
    names = {tool.name for tool in await mcp.list_tools()}
    assert "run_once" in names                       # CHANGE: your tool's name


async def test_the_answer_has_the_result_and_the_limits():
    out = await call("run_once", {"x": 1.0, "y": 2.0})   # CHANGE: inputs whose answer you know from your spec
    assert "result" in out and "limits" in out


async def test_a_refused_input_comes_back_as_text():
    out = await call("run_once", {"x": -1.0, "y": 2.0})  # CHANGE: an input your spec refuses
    assert "error" in out
