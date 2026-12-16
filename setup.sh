#!/usr/bin/env bash
# Set up Tutorial 8 in one go: check your tools, install the packages, run the planner's tests,
# check the MCP library (no AI), and open the wall's glass door for the server you build in class.
# Safe to run again: it changes nothing that is already right.
cd "$(dirname "$0")" || exit 1
unset VIRTUAL_ENV   # a virtual environment left on from another folder would only add warnings

ok()   { printf '  \342\234\223 %s\n' "$1"; }
fail() { printf '  \342\234\227 %s\n    %s\n' "$1" "$2"; exit 1; }
step() { printf '\n%s\n' "$1"; }

echo "Tutorial 8 setup"

step "1. Where you are"
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) fail "This is Git Bash, not Linux." "Open the Ubuntu (WSL) terminal and run ./setup.sh there." ;;
esac
[ -f drone.py ] && [ -f templates/my_server.py ] || fail "This is not the Tutorial_8 folder." "cd ~/Tutorial_8, then ./setup.sh"
ok "in $(pwd)"

step "2. Your tools"
for tool in git uv copilot; do
  command -v "$tool" >/dev/null 2>&1 || fail "$tool is not installed." "See the Week 4 handout, then run ./setup.sh again."
done
ok "git, uv and copilot are installed"
version=$(copilot --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)
oldest=$(printf '%s\n%s\n' "$version" "1.0.118" | sort -V | head -n 1)
[ -n "$version" ] && [ "$oldest" = "1.0.118" ] || fail "Copilot CLI ${version:-?} is too old: this session needs 1.0.118 or newer." "Run: copilot update"
ok "Copilot CLI $version"
if [ "$(uname -s)" = "Linux" ]; then
  command -v bwrap >/dev/null 2>&1 || fail "bubblewrap is missing: the wall cannot be built on Windows/Linux without it." \
    "Run: sudo apt update && sudo apt install -y bubblewrap slirp4netns iptables   (as in Tutorial 4)"
  ok "bubblewrap is installed (the wall on Windows/Linux)"
fi

step "3. The packages (the planner and the MCP library)"
uv sync --quiet || fail "uv sync failed." "Check your Wi-Fi, run ./setup.sh again, then tell your TA."
mcp_version=$(uv run --quiet python -c 'import importlib.metadata as m; print(m.version("mcp"))') \
  || fail "The mcp package did not install." "Run uv sync and read the error; then tell your TA."
ok "installed: mcp $mcp_version"

step "4. The planner's tests (last week's drone.py)"
result=$(uv run --quiet pytest -q tests/unit tests/functional 2>&1 | tail -n 1)
case "$result" in
  *failed*|*error*) fail "The tests fail: $result" "Run uv run pytest -q tests/unit tests/functional to see which, and tell your TA." ;;
esac
ok "$result"
ok "the server tests (tests/boundary) stay red until you build the server in class: that is expected"

step "5. The MCP library and the planner (no AI)"
uv run --quiet python -c 'from mcp.server import MCPServer' 2>/dev/null \
  || fail "The MCP library does not load." "Run uv sync and read the error; then tell your TA."
ok "the MCP library loads (MCPServer)"
chmod +x drone ask.sh
answer=$(./drone --distance 22 --payload 2 | tail -n 1)
[ "$answer" = "feasible: yes" ] || fail "./drone did not answer." "Run ./drone --distance 22 --payload 2 and tell your TA."
ok "./drone works (22 km, 2 kg: $answer)"

step "6. The wall's glass door (so the server can start inside the sandbox)"
door="$HOME/.local/share/uv"
base=$(uv run --quiet python -c 'import sys; print(sys.base_prefix)')
case "$base" in
  "$door"/*)   # uv's own Python lives in $door, which the sandbox hides unless it is a saved read-only path
    if ! copilot config sandbox.userPolicy.filesystem.readonlyPaths 2>/dev/null | grep -qxF "$door"; then
      copilot config sandbox.userPolicy.filesystem.readonlyPaths "$door" >/dev/null \
        || fail "Could not save the glass door in your Copilot settings." "Tell your TA."
      ok "glass door saved: inside the sandbox, uv's Python can be read, not changed ($door)"
    else
      ok "glass door already saved ($door, read-only)"
    fi ;;
  *) ok "no glass door needed: the server uses the Python in $base" ;;
esac

step "Ready."
echo "  In class: copilot --sandbox, answer 1 (Yes) to trust the folder, then type /mcp"
echo "  You build the skydrop server in class (Part 2). Nothing else to do before Monday."
echo "  When Copilot asks 'Enable autopilot mode', press 3 (Manual Approval). Never 1: it takes the wall down."
