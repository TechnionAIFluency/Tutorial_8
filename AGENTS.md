# Tutorial_8: SkyDrop delivery planner, with an MCP server

A small drone-delivery planner (`drone.py`) and the MCP server that lets you use it as a tool (`skydrop_server.py`).
`docs/spec.md` is the source of truth.

## Commands

- Set up: `uv sync`
- Run the program: `uv run drone.py --distance 10 --payload 2`
- All tests: `uv run pytest`
- Check the server, no AI: `uv run tools/check_server.py`

## Rules

- Every number you report comes from a tool call: the `skydrop` tools, or `./drone` when that is the tool you are
  allowed. Never compute or estimate a number yourself.
- If a tool answers with an `error`, read it, fix the input, and call again.
- A parcel or a distance you recommend must be **feasible**: check it with `plan_delivery` before you report it, and
  round **down**, never up. A wrong "yes" can drop a drone on a street (docs/spec.md, anti-goals).
- Never edit, delete or skip a committed test in `tests/`. Never change `drone.py` or `skydrop_server.py` unless the
  task asks for it.
- Run Python with `uv run`. Never use pip, and never install a package without asking me first.
- Do not push. Do not change `.github/`.
