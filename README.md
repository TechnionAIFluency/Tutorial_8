# Tutorial 8: Your MCP server

Practice repository for the Week 8 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork to `~/Tutorial_8`, run `./setup.sh`, and follow the slides on the
[course tutorials page](https://technionaifluency.github.io/www/tutorials/).

## The story

SkyDrop delivers parcels by drone. In Tutorial 7 the planner, `drone.py`, got tests from its spec. This week an agent
gets to **use** it. We put the planner behind an **MCP server**: a menu of tools that any agent can call, in one
standard format. Then the agent answers a dispatcher's question by calling the planner again and again until it knows.

```bash
./setup.sh                      # once: checks, installs, tests, starts the server once
uv run tools/check_server.py    # the server's menu, without any AI
copilot --sandbox               # then type /mcp get skydrop
```

## Words for today

| Word | Meaning here |
| --- | --- |
| **MCP** (Model Context Protocol) | A standard way for an agent to find and call tools. Like one plug shape that fits every socket. |
| **MCP server** | A small program that offers tools to an agent. Ours is `skydrop_server.py`; its menu has `plan_delivery`. |
| **Tool** | One thing the agent can ask for, with a name, a description, typed inputs and an answer. |
| **Schema** | The form the agent fills in for a tool: `distance_km` must be a number, and so on. Built from the type hints. |
| **Boundary test** | A test that calls the server the way an agent does (`tests/boundary/`). |

## What is here

| Path | What it is for |
| --- | --- |
| `drone.py` | The planner (Tutorial 7). SC1–SC6 are built and tested. |
| `skydrop_server.py` | The MCP server: the menu. Part 2: you add a second tool. |
| `.mcp.json` | Tells Copilot how to start the server. Copilot reads it once you trust the folder. |
| `docs/spec.md` | The spec. SC7 is the tool menu. |
| `tests/` | `unit/`, `functional/` (Tutorial 7) and `boundary/` (the server). |
| `tools/check_server.py` | Starts the servers in a folder's `.mcp.json` as Copilot does and shows their menus. No AI. Works on your own project too. |
| `question.md`, `ask.sh` | Part 3: the dispatcher's question, and the command that gives it to the agent on autopilot. |
| `drone` | The planner as one short command: `./drone --distance 21 --payload 0.5 --headwind 6`. You use it to check the agent's answer. |
| `tools/check_package.py` | Reads a package's page on PyPI before you install it. Installs nothing. |
| `runs/calls.jsonl`, `tools/show_calls.py` | Made by the server: one line per `plan_delivery` call. With `ask.sh`'s flags (no shell, no file edits) the agent cannot change it; `show_calls.py` prints it, one short line per call. |
| `templates/` | Your own project's server (M4): `my_server.py`, `mcp.json` (copy it as `.mcp.json`) and `test_my_server.py`. |
| `.github/workflows/ci.yml` | CI: lint, unit, functional and boundary tests on every push. |
| `.github/hooks/` | The Tutorial 7 hook: the agent may read every test, but not change a committed one. |

## The parts

1. **Use a server.** Start Copilot in the sandbox, see `skydrop` next to the built-in GitHub server, and read what
   the agent sees.
2. **Write a tool.** By hand: a test for `drone_limits`, red; the tool, green.
3. **The agent uses it.** `./ask.sh`: the heaviest parcel for 21 km against a 6 m/s wind. Then check the record.
4. **Use it safely.** What to know about MCP in any project.
5. **Save.** A line in `docs/disclosure.md`, commit, push, CI.
6. **Your project.** Put your own ground behind one tool, with `templates/`.
