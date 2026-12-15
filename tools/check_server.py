"""Start the SkyDrop MCP server the way Copilot does, and show its menu. No AI involved.

Usage:  uv run tools/check_server.py
It reads .mcp.json, starts the server, lists every tool with the form the agent fills in,
and calls plan_delivery once (22 km, 2 kg). If this works, Copilot can use the server too.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


async def main():
    config = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["skydrop"]
    env = {**os.environ, "SKYDROP_LOG": os.devnull}   # a check, not a real call: keep it out of runs/calls.jsonl
    params = StdioServerParameters(command=config["command"], args=config["args"], cwd=str(ROOT), env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print(f"skydrop: connected, {len(tools)} tool(s) on the menu")
            for tool in tools:
                schema = tool.input_schema if hasattr(tool, "input_schema") else tool.inputSchema
                inputs = ", ".join(f"{k}: {v.get('type')}" for k, v in schema.get("properties", {}).items())
                print(f"  - {tool.name}({inputs})")
            answer = await session.call_tool("plan_delivery", {"distance_km": 22, "payload_kg": 2})
            print("test call plan_delivery(22 km, 2 kg) ->", answer.content[0].text)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as err:   # show the reason in one line, not a long traceback
        print(f"skydrop: FAILED to start: {err}", file=sys.stderr)
        print("Run  uv run python skydrop_server.py  to see the error.", file=sys.stderr)
        sys.exit(1)
