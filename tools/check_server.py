"""Connect to every MCP server in a folder's .mcp.json the way Copilot does, and show their menus. No AI involved.

Usage:  uv run tools/check_server.py                                     this repo: every server in .mcp.json
        uv run tools/check_server.py max_distance_km payload_kg=1        ... and one call of a tool
        uv run tools/check_server.py ~/ai-fluency-project                your own project (M4)
        uv run tools/check_server.py ~/ai-fluency-project TOOL a=1.5     ... and one call of TOOL

A local server ("type": "stdio") is started as Copilot starts it. A remote one ("type": "http") is reached over the
internet. For each, it lists every tool with the form the agent fills in. Give a tool name and its inputs as
name=value, and it calls that tool once, the way an agent would. If this works, Copilot can reach the server too.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

ROOT = Path(__file__).resolve().parents[1]


def number_or_text(value):
    for kind in (int, float):
        try:
            return kind(value)
        except ValueError:
            pass
    return value


async def use(name, session, where, call):
    """List the menu; make the one call if it is for this server. Returns True/False for the call, None if none."""
    await session.initialize()
    tools = (await session.list_tools()).tools
    print(f"{name}: connected ({where}), {len(tools)} tool(s) on the menu")
    for tool in tools:
        schema = tool.input_schema if hasattr(tool, "input_schema") else tool.inputSchema
        inputs = ", ".join(f"{k}: {v.get('type')}" for k, v in schema.get("properties", {}).items())
        print(f"  - {tool.name}({inputs})")
    if not call or call[0] not in {tool.name for tool in tools}:
        return None
    tool, args = call
    shown = ", ".join(f"{k}={v}" for k, v in args.items())
    answer = await session.call_tool(tool, args)
    text = answer.content[0].text if answer.content else "(no answer)"
    if getattr(answer, "is_error", False):
        print(f"test call {tool}({shown}) FAILED: {text}", file=sys.stderr)
        return False
    print(f"test call {tool}({shown}) -> {text[:400]}")
    return True


async def check(name, config, folder, call):
    if config.get("type") == "sse":                         # an older kind of remote server
        async with sse_client(config["url"], headers=config.get("headers")) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                return await use(name, session, f"remote: {config['url']}", call)
    if config.get("type") == "http":
        async with streamable_http_client(config["url"]) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                return await use(name, session, f"remote: {config['url']}", call)
    env = {**os.environ, **config.get("env", {}), "CALL_LOG": os.devnull}   # a check: keep it out of the record
    env.pop("VIRTUAL_ENV", None)              # let uv pick the folder's own environment, not this one
    params = StdioServerParameters(command=config["command"], args=config.get("args", []),
                                   cwd=str(folder / config.get("cwd", ".")), env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            return await use(name, session, "local", call)


def main():
    args = sys.argv[1:]
    folder = ROOT
    if args and Path(args[0]).expanduser().is_dir():        # a folder first? Otherwise: this repo
        folder, args = Path(args[0]).expanduser().resolve(), args[1:]
    call = None
    if args:                                                 # a tool name, then its inputs as name=value
        pairs = [a.split("=", 1) for a in args[1:]]
        if any(len(p) != 2 for p in pairs):
            sys.exit("Give each input as name=value, for example: payload_kg=1 headwind_ms=6")
        call = (args[0], {k: number_or_text(v) for k, v in pairs})
    config_file = folder / ".mcp.json"
    if not config_file.exists():
        sys.exit(f"No .mcp.json in {folder} yet. Make one from the example: cp templates/mcp.json .mcp.json")
    try:
        servers = json.loads(config_file.read_text())["mcpServers"]
    except (ValueError, KeyError) as err:
        sys.exit(f".mcp.json is not valid: {err}. Compare it with templates/mcp.json (commas, quotes, brackets).")
    failed = False
    called = False
    for name, config in servers.items():
        try:
            outcome = asyncio.run(check(name, config, folder, call))
            called = called or outcome is not None
            failed = failed or outcome is False
        except Exception as err:   # show the reason in one line, not a long traceback
            failed = True
            if config.get("type", "stdio") in ("http", "sse"):
                print(f"{name}: FAILED to connect to {config.get('url')} ({type(err).__name__}). "
                      "Check the address and your internet connection.", file=sys.stderr)
                continue
            how = " ".join([config["command"], *config.get("args", [])])
            print(f"{name}: FAILED to start. Its own error, if it printed one, is above this line.", file=sys.stderr)
            print(f"  ({type(err).__name__}) To start it by hand:  cd {folder} && {how}", file=sys.stderr)
    if call and not called and not failed:
        print(f"No tool called {call[0]} on the menu above. Check its name.", file=sys.stderr)
        failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
