#!/usr/bin/env bash
# Part 4: the same 4 questions, through the shell and through MCP. Then compare the numbers.
cd "$(dirname "$0")" || exit 1
unset VIRTUAL_ENV
exec uv run --quiet tools/compare.py "$@"
