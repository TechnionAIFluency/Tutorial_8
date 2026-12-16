"""During the tests, the server's record of calls goes to a temporary file, not to runs/calls.jsonl."""
import sys

import pytest


@pytest.fixture(autouse=True)
def temporary_call_log(tmp_path, monkeypatch):
    monkeypatch.setenv("CALL_LOG", str(tmp_path / "calls.jsonl"))          # read when the server is first imported
    if "skydrop_server" in sys.modules:
        monkeypatch.setattr(sys.modules["skydrop_server"], "LOG", tmp_path / "calls.jsonl", raising=False)
