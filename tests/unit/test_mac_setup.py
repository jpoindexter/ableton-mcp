"""Protect the setup window against plausible answers without a successful Live read."""
import json
from pathlib import Path
import runpy

import pytest

pytest.importorskip("fcntl")
bridge = runpy.run_path(str(Path(__file__).resolve().parents[2] / "setup/macos/bridge.py"))


@pytest.mark.parametrize(("tool", "reply", "complete", "expected"), [
    ("get_tempo", "127.25 BPM", True, "127.25 BPM"),
    ("get_tempo", "120 BPM", True, None),
    ("other_tool", "127.25 BPM", True, None),
    ("get_tempo", "127.25 BPM", False, None),
])
def test_subscription_reply_requires_matching_tool_receipt(tool, reply, complete, expected):
    events = [
        {"type": "item.completed", "item": {
            "type": "mcp_tool_call", "server": "ableton-tempo", "tool": tool,
            "status": "completed", "result": {"content": [{"type": "text", "text": "127.25"}]},
        }},
        {"type": "item.completed", "item": {"type": "agent_message", "text": reply}},
    ]
    if complete:
        events.append({"type": "turn.completed"})
    stream = "\n".join(map(json.dumps, events))
    if expected is None:
        with pytest.raises(RuntimeError, match="fresh tempo"):
            bridge["read_answer"](stream)
    else:
        assert bridge["read_answer"](stream) == expected
