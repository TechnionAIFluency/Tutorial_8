"""Start the MCP servers of a folder the way Copilot does, and show their menus. No AI involved.

Usage:  uv run tools/check_server.py                                        this repo (the skydrop server)
        uv run tools/check_server.py ~/ai-fluency-project                   your own project (M4): the menu
        uv run tools/check_server.py ~/ai-fluency-project TOOL a=1.5 b=2    ... and one call of TOOL

It reads FOLDER/.mcp.json, starts each server listed there, and lists every tool with the form the agent
fills in. For skydrop it also calls plan_delivery once (22 km, 2 kg). Give a tool name and its inputs, and it
calls that tool once, the way an agent would. If this works, Copilot can start the server too.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


def number_or_text(value):
    for kind in (int, float):
        try:
            return kind(value)
        except ValueError:
            pass
    return value


async def check(name, config, folder, call=None):
    env = {**os.environ, **config.get("env", {}), "SKYDROP_LOG": os.devnull}   # a check: keep it out of the log
    env.pop("VIRTUAL_ENV", None)              # let uv pick the folder's own environment, not this one
    params = StdioServerParameters(command=config["command"], args=config.get("args", []),
                                   cwd=str(folder / config.get("cwd", ".")), env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print(f"{name}: connected, {len(tools)} tool(s) on the menu")
            for tool in tools:
                schema = tool.input_schema if hasattr(tool, "input_schema") else tool.inputSchema
                inputs = ", ".join(f"{k}: {v.get('type')}" for k, v in schema.get("properties", {}).items())
                print(f"  - {tool.name}({inputs})")
            if name == "skydrop" and call is None:
                answer = await session.call_tool("plan_delivery", {"distance_km": 22, "payload_kg": 2})
                print("test call plan_delivery(22 km, 2 kg) ->", answer.content[0].text)
            if call and call[0] in {tool.name for tool in tools}:
                tool, args = call
                shown = ", ".join(f"{k}={v}" for k, v in args.items())
                answer = await session.call_tool(tool, args)
                text = answer.content[0].text if answer.content else "(no answer)"
                if getattr(answer, "is_error", False):
                    print(f"test call {tool}({shown}) FAILED: {text}", file=sys.stderr)
                    return False
                print(f"test call {tool}({shown}) -> {text}")
                return True
            return None


def main():
    folder = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else ROOT
    call = None
    if len(sys.argv) > 2:                      # a tool name, then its inputs as name=value
        pairs = [a.split("=", 1) for a in sys.argv[3:]]
        if any(len(p) != 2 for p in pairs):
            sys.exit("Give each input as name=value, for example: litres=1.5 power_kw=2")
        call = (sys.argv[2], {k: number_or_text(v) for k, v in pairs})
    config_file = folder / ".mcp.json"
    if not config_file.exists():
        sys.exit(f"No .mcp.json in {folder}. Copy one there first (templates/mcp.json is an example).")
    servers = json.loads(config_file.read_text())["mcpServers"]
    failed = False
    called = False
    for name, config in servers.items():
        if config.get("type", "stdio") not in ("stdio", "local"):
            print(f"{name}: a remote server ({config.get('url')}); this check starts local servers only")
            continue
        try:
            outcome = asyncio.run(check(name, config, folder, call))
            called = called or outcome is not None
            failed = failed or outcome is False
        except Exception as err:   # show the reason in one line, not a long traceback
            failed = True
            how = " ".join([config["command"], *config.get("args", [])])
            print(f"{name}: FAILED to start. Its own error, if it printed one, is above this line.", file=sys.stderr)
            print(f"  ({type(err).__name__}) To start it by hand:  cd {folder} && {how}", file=sys.stderr)
    if call and not called and not failed:
        print(f"No tool called {call[0]} on the menu above. Check its name.", file=sys.stderr)
        failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
