"""Shared test setup: the server's call log goes to a temporary file during tests, not to runs/."""
import pytest

import skydrop_server


@pytest.fixture(autouse=True)
def temporary_call_log(tmp_path, monkeypatch):
    monkeypatch.setattr(skydrop_server, "LOG", tmp_path / "calls.jsonl")
