"""Check a package on PyPI BEFORE you install it. This reads PyPI; it installs nothing.

Usage:  uv run tools/check_package.py NAME
Example: uv run tools/check_package.py pint

An agent can suggest a package that does not exist, or one whose name looks like a real one.
Attackers register such names and put harmful code in them ("slopsquatting"). So: check first.
"""
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    name = argv[0]
    try:
        with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/json", timeout=15) as reply:
            data = json.load(reply)
    except urllib.error.HTTPError as err:
        if err.code == 404:
            print(f"{name}: NOT on PyPI.")
            print("  Do not install it. If it appears later, someone else made it: be very suspicious.")
            return 1
        raise
    info = data["info"]
    dates = sorted(f[0]["upload_time"][:10] for f in data["releases"].values() if f)
    links = info.get("project_urls") or {}
    print(f"{name}: on PyPI")
    print(f"  what it says it is : {info.get('summary') or '(no summary)'}")
    print(f"  latest version     : {info['version']} ({dates[-1] if dates else '?'})")
    print(f"  first release      : {dates[0] if dates else '?'}  ({len(dates)} releases)")
    source = links.get("Source") or links.get("Homepage") or info.get("home_page") or "(none given)"
    print(f"  source code        : {source}")
    warnings = []
    if "deprecat" in (info.get("summary") or "").lower():
        warnings.append("it says it is DEPRECATED: there is probably a different package you meant")
    if dates and (datetime.now(timezone.utc) - datetime.fromisoformat(dates[0]).replace(tzinfo=timezone.utc)).days < 90:
        warnings.append("its first release is less than 90 days old: who made it?")
    if len(dates) < 5:
        warnings.append("fewer than 5 releases: few people may use or check it")
    for w in warnings:
        print(f"  WARNING: {w}")
    if not warnings:
        print("  No warning signs. Still ask: do I need it? (docs/spec.md, Constraints)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
