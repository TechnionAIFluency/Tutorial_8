# Tutorial 8: Your MCP server

Practice repository for the Week 8 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork to `~/Tutorial_8`, run `./setup.sh`, and follow the slides on the
[course tutorials page](https://technionaifluency.github.io/www/tutorials/).

## The story

SkyDrop delivers parcels by drone. In Tutorial 7 the planner, `drone.py`, got tests from its spec, and you built
`max_distance_km` at the end. This week an agent gets to **use** it. You put that function behind an **MCP server**:
a menu of tools that any agent can call, in one standard format. Then the agent answers a dispatcher's question by
calling it again and again until it knows. Last, you connect a server from the internet.

```bash
./setup.sh                      # once: checks, installs, tests (the server tests stay red until Part 2)
```

## Words for today

| Word | Meaning here |
| --- | --- |
| **MCP** (Model Context Protocol) | A standard way for an agent to find and call tools. Like one plug shape that fits every socket. |
| **MCP server** | A small program that offers tools to an agent. You make `skydrop_server.py`; its menu has `max_distance_km`. |
| **Tool** | One thing the agent can ask for, with a name, a description, typed inputs and an answer. |
| **Schema** | The form the agent fills in for a tool: `payload_kg` must be a number, and so on. Built from the type hints. |
| **Boundary test** | A test that calls the server the way an agent does (`tests/boundary/`). |
| **Local / remote server** | Local: a program on your laptop (`skydrop`). Remote: a service on the internet (Context7). |

## What is here

| Path | What it is for |
| --- | --- |
| `drone.py` | The planner (Tutorial 7). SC1–SC6 are built and tested. |
| `templates/my_server.py`, `templates/mcp.json` | The server and its config, with four places marked CHANGE. Part 2: you copy them to `skydrop_server.py` and `.mcp.json`. M4: you copy them again for your own ground. |
| `docs/spec.md` | The spec. SC7 is the tool menu. |
| `tests/` | `unit/`, `functional/` (Tutorial 7) and `boundary/` (the server: red until Part 2). |
| `tools/check_server.py` | Reaches every server in a folder's `.mcp.json` as Copilot does (local or remote) and shows their menus. No AI. Works on your own project too. |
| `question.md`, `ask.sh` | Part 3: the dispatcher's question, and the command that gives it to the agent on autopilot. |
| `drone` | The planner as one short command: `./drone --distance 21 --payload 0.5 --headwind 6`. You use it to check the agent's answer. |
| `runs/calls.jsonl`, `tools/show_calls.py` | Written by the server: one line per call. With `ask.sh`'s flags (no shell, no file edits) the agent cannot change it; `show_calls.py` prints it, one short line per call. |
| `templates/test_my_server.py` | A boundary test for your own server (M4). |
| `tools/check_package.py` | Reads a package's page on PyPI before you install it. Installs nothing. |
| `.github/workflows/ci.yml` | CI: lint, unit, functional and boundary tests on every push. |
| `.github/hooks/` | The Tutorial 7 hook: the agent may read every test, but not change a committed one. |

## The parts

1. **What MCP is.** An API against MCP; the menu; what the agent sees; the GitHub server Copilot already has.
2. **Build your server.** Copy the template, change four places, and wrap `max_distance_km`. The server tests go
   from red to green, and Copilot shows `skydrop` connected.
3. **Copilot uses it.** `./ask.sh`: the heaviest parcel for 21 km against a 6 m/s wind. Then check the record.
4. **Servers from the internet.** Find one in a registry, check who publishes it, connect Context7, ask it one question.
5. **Save.** A line in `docs/disclosure.md`, commit, push, CI.

Homework (M4): the same template, around your own ground.
