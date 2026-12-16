# Tutorial_8: SkyDrop delivery planner, with an MCP server

A small drone-delivery planner (`drone.py`) and the MCP server that lets you use it as a tool (`skydrop_server.py`,
made in class from `templates/my_server.py`).
`docs/spec.md` is the source of truth.

## Commands

- Set up: `uv sync`
- Run the program: `uv run drone.py --distance 10 --payload 2`
- All tests: `uv run pytest`
- Check the server, no AI: `uv run tools/check_server.py`

## Rules

- Every number you report comes from a `skydrop` tool call. Never compute or estimate a number yourself.
- If a tool answers with an `error`, read it, fix the input, and call again.
- A parcel you recommend must be **feasible**: `max_distance_km` for that parcel must be at least the customer's
  distance. Round **down**, never up. A wrong "yes" can drop a drone on a street (docs/spec.md, anti-goals).
- Never edit, delete or skip a committed test in `tests/`. Never change `drone.py` or `skydrop_server.py` unless the
  task asks for it. Never change `.mcp.json`.
- Run Python with `uv run`. Never use pip, and never install a package without asking me first.
- Do not push. Do not change `.github/`.
