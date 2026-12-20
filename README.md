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
| **MCP server** | A small program that offers tools to an agent. Yours is `skydrop_server.py`; its menu has `max_distance_km`. |
| **Tool** | One thing the agent can ask for, with a name, a description, typed inputs and an answer. |
| **Schema** | The form the agent fills in for a tool: `payload_kg` must be a number, and so on. Built from the type hints. |
| **Boundary test** | A test that calls the server the way an agent does (`tests/boundary/`). |
| **Local / remote server** | Local: a program on your laptop (`skydrop`). Remote: a service on the internet (Context7). |

## What is here

| Path | What it is for |
| --- | --- |
| `drone.py` | The planner (Tutorial 7). SC1–SC6 are built and tested. |
| `ready/skydrop_server.py`, `ready/mcp.json` | The skydrop server and its config, ready to use. Part 2: you copy them into this folder (as `skydrop_server.py` and `.mcp.json`) and read the server's four parts. |
| `templates/my_server.py`, `templates/mcp.json` | The same server with four places marked CHANGE, for your own ground (M4). |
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
2. **Your server.** The tests first: red. Copy the ready server, read its four parts, run the tests again: green.
   Copilot shows `skydrop` connected.
3. **Copilot uses it.** `./ask.sh`: the heaviest parcel for 21 km against a 6 m/s wind. Then check the record.
4. **Servers from the internet.** Find one, check who publishes it, connect Context7, ask it one question. Then: do you
   need a server at all?
5. **Save.** A line in `docs/disclosure.md`, commit, push, CI.

Homework (M4): the same template, around your own ground.

## Where to find MCP servers

| Where | Address | What you find there |
| --- | --- | --- |
| Copilot | `/mcp`, then **→** to *Online* | **/** and type, **Enter** to search, **Enter** on a row, then **1 · Details**. Read the Details; do not press Install. |
| The official MCP Registry | [registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io) | Every published server. Anyone can publish: the first part of the name says who. |
| GitHub MCP Registry | [github.com/mcp](https://github.com/mcp) | GitHub's own catalogue of MCP servers. |
| Reference servers | [github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | Seven small example servers from the MCP project (Fetch, Git, Time…). Read one to learn. |

Before you connect one, ask: **who publishes it, local or remote, does it need a key, which tools?** A name proves
nothing: searching "context7" in the official registry also finds another user's copy and a paid service by another
company. Building your own? The `mcp-builder` skill in
[github.com/anthropics/skills](https://github.com/anthropics/skills) gives good advice, but its Python uses the old
name `FastMCP`, which fails with the `mcp` version here: write `MCPServer`, as in `templates/my_server.py`.

## Do you need a server at all?

Ask in order, and stop at the first yes. A server is code you run and look after: build one only when 1–4 say no.

| | Ask | If yes |
| --- | --- | --- |
| 1 | Could a fixed script or a for loop do it, with no judgement? | A script. No agent (the for-loop test). |
| 2 | Is it know-how: steps, conventions, "how we do X here"? | A skill, or `AGENTS.md` (Week 5). |
| 3 | Is it a one-off, with a command the agent already has (`git`, `uv`, `pytest`)? | The shell, with a narrow allow rule (Week 4). |
| 4 | Does a trusted server for it already exist? | Connect it: find, then judge (Context7, today). |
| 5 | Is it your own tool, called often, needing limits, approval and a record? | Build a server from the template (`skydrop`, today). |
