#!/usr/bin/env bash
# Part 3: give the agent the dispatcher's question (question.md) and watch it use your skydrop server.
# It works on its own. Press Esc twice only if you decide to step in.
cd "$(dirname "$0")" || exit 1
unset VIRTUAL_ENV   # a virtual environment left on from another folder would only add warnings
# Every flag below lasts for this run only; nothing is saved.
#   --sandbox                    The wall (Tutorial 4). The skydrop server runs inside it too.
#   --autopilot                  The agent works until the job is done, without stopping to ask you.
#   --max-autopilot-continues 6  It may carry on by itself at most 6 times, then it stops.
#   --allow-tool='skydrop'       It may call every tool of the skydrop server without asking.
#   --deny-tool='shell'          No shell commands at all: every number must come through the menu.
#   --deny-tool='write'          No file edits either: runs/calls.jsonl, the record you check it against, stays the server's.
#   --disable-builtin-mcps       Only our server on the menu (no GitHub tools).
exec copilot --sandbox --autopilot --max-autopilot-continues 6 \
  --allow-tool='skydrop' \
  --deny-tool='shell' \
  --deny-tool='write' \
  --disable-builtin-mcps \
  -i "$(cat question.md)"
