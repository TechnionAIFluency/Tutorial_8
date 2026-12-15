#!/usr/bin/env python3
"""preToolUse hook: the agent may READ every test and ADD new test files, but may not CHANGE committed ones.

The harness runs this script before a tool call and sends the call as JSON on stdin. If the call would change
a test file that Git already tracks, we print a "deny" decision and the harness blocks the call.

It looks at the three ways Copilot changes a file:
  edit, create    the file is in "path"
  apply_patch     the files are in the patch text: "*** Update File: tests/unit/test_rules.py"
  bash            a command that changes files (sed -i, rm, mv, >, git restore, ...) and names tests/

It is a guard, not a wall: a script the agent writes could still change a test. `git diff` is the last check.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

READ_ONLY_TOOLS = ("view", "grep", "glob", "rg")
PATCH_FILE = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.MULTILINE)
# Shell commands that change the files they name.
CHANGES = re.compile(r"(?:^|[;&|(]\s*|\s)(?:rm|mv|cp|tee|truncate|touch|unlink|perl\s+-\S*i\S*|sed\s+(?:-\S+\s+)*-i\S*|"
                     r"git\s+(?:rm|mv|restore|checkout|reset|stash|clean))\b")
REDIRECT_INTO_TESTS = re.compile(r">{1,2}\s*['\"]?(?:\./|/\S*/)?tests/")
NAMES_TESTS = re.compile(r"(?:^|[\s'\"=/])tests(?:/|\b)|\btest_\w+\.py\b")


def is_committed_test(path, cwd):
    """True if Git already tracks this file (or files in this folder) under tests/."""
    rel = Path(path.strip())
    if rel.is_absolute():
        try:
            rel = rel.resolve().relative_to(Path(cwd).resolve())
        except ValueError:
            return False
    if rel.parts[:1] != ("tests",):
        return False
    # In the sandbox Git may not read ~/.gitconfig, and then it stops with an error. We do not need that file.
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    code = subprocess.run(["git", "ls-files", "--error-unmatch", str(rel)],
                          cwd=cwd, env=env, capture_output=True).returncode
    if code in (0, 1):                 # 0 = Git tracks it, 1 = Git does not
        return code == 0
    return (Path(cwd) / rel).exists()  # Git failed: be careful, and protect every test that already exists


def blocked(tool, args, cwd):
    """The committed test that this call would change, or None."""
    if tool in READ_ONLY_TOOLS:
        return None
    if isinstance(args, dict) and args.get("command") == "view":
        return None
    command = args.get("command") if isinstance(args, dict) else None
    path = (args.get("path") or args.get("file_path")) if isinstance(args, dict) else None
    if path:
        return path if is_committed_test(path, cwd) else None
    if tool == "apply_patch" or isinstance(args, str):
        text = args if isinstance(args, str) else " ".join(str(v) for v in args.values())
        return next((p for p in PATCH_FILE.findall(text) if is_committed_test(p, cwd)), None)
    if command and (REDIRECT_INTO_TESTS.search(command)
                    or (CHANGES.search(command) and NAMES_TESTS.search(command))):
        return "tests/"
    return None


def main():
    event = json.load(sys.stdin)
    tool = event.get("toolName") or event.get("tool_name") or ""
    args = event.get("toolArgs") or event.get("tool_input") or {}
    if isinstance(args, str):          # the arguments can arrive as a JSON string
        try:
            args = json.loads(args)
        except ValueError:
            pass                       # not JSON: a patch, keep the text
    cwd = event.get("cwd") or "."
    hit = blocked(tool, args, cwd)
    if hit:
        hit = hit.strip().replace(str(cwd).rstrip("/") + "/", "")      # a short name fits on the screen
        print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason":
                          f"{hit} is a committed test: tests are read-only for the agent. Fix the code instead."}))


if __name__ == "__main__":
    main()
