from setup.macos.chat import Chat


def test_reopen_via_another_path_to_the_same_set(tmp_path):
    song = tmp_path / "Song.als"
    song.touch()
    alias = tmp_path / "Alias.als"
    alias.symlink_to(song)
    live = LiveFixture()
    live.target["path"] = str(alias)
    chat = Chat(tmp_path, live)
    with chat.db:
        chat.add("file:" + str(alias), "You", "Previous build")
    chat.handle({"action": "send", "scope": "set", "target": live.target, "text": "Variation"})
    chat.db.close()
    live.target = {"instance": "reopened", "path": str(song)}
    chat = Chat(tmp_path, live)
    result = chat.handle({"action": "state", "scope": "set"})
    assert [row["text"] for row in result["messages"] if row["role"] == "You"] == ["Previous build", "Variation"]
    chat.db.close()


class LiveFixture:
    def __init__(self):
        self.target = {"instance": "1", "path": ""}
        self.edits = []

    def send_command(self, command, params=None):
        if command == "get_chat_context":
            return {"target": self.target.copy(), "name": self.target["path"] or "Untitled",
                    "tracks": ["Kick"], "tempo": 121}
        self.edits.append(params)
        return {"mute": params["mute"]}


def test_history_and_edit_target_have_different_lifetimes(tmp_path):
    live = LiveFixture()
    chat = Chat(tmp_path, live)
    def request(action="state", scope="set", **params):
        return chat.handle({"scope": scope, "action": action, "target": live.target.copy(), **params})
    def messages(response):
        return [row["text"] for row in response["messages"]]
    request("send", text="Untitled idea")
    live.target["path"] = "/A.als"
    assert "Untitled idea" in messages(request())
    preview = request("send", "global", text="mute Kick")["pending"]
    live.target["path"] = "/B.als"
    assert "Untitled idea" not in messages(request())
    result = request("apply", "global", id=preview["id"])
    assert live.edits == [] and result["pending"] is None
    assert any("was stopped" in t for t in messages(result))
    chat.db.close()
    chat = Chat(tmp_path, live)
    live.target = {"instance": "2", "path": "/A.als"}
    assert "Untitled idea" in messages(request())
    assert "mute Kick" in messages(request(scope="global"))
    assert not request("apply", "global", id=preview["id"])["pending"]
    assert live.edits == []
    chat.db.close()


def test_clip_snapshot_stays_in_its_set_chat(tmp_path):
    import pytest

    live = LiveFixture()
    chat = Chat(tmp_path, live)
    target = live.target.copy()
    clip = dict(name="Echo", track="Keys", notes=1, beats=4, target=target)
    request = dict(action="send", scope="set", text="How many notes?", target=target, clip=clip)
    first = chat.handle(request)
    assert first["messages"][-1]["text"] == 'At selection, “Echo” on Keys was 4 beats long and contained 1 MIDI note.'
    clip.update(track="Bass", notes=2, beats=8)
    second = chat.handle(request)
    assert second["messages"][-1]["text"] == 'At selection, “Echo” on Bass was 8 beats long and contained 2 MIDI notes.'
    with pytest.raises(ValueError, match="another Set"):
        chat.handle(dict(request, scope="global"))
    assert chat.handle(dict(action="state", scope="global"))["messages"] == []
    live.target = {"instance": "2", "path": ""}
    with pytest.raises(ValueError, match="another Set"):
        chat.handle(dict(request, target=live.target))
    assert chat.handle(dict(action="state", scope="set"))["messages"] == []
    assert not live.edits
    chat.db.close()


def test_followup_context_and_target_isolation(tmp_path):
    import pytest

    live = LiveFixture()
    calls = []

    class MockPlan:
        def run(self, req, read_live):
            calls.append(req["messages"])
            return "fixture reply"

    chat = Chat(tmp_path, live, MockPlan())
    target = live.target.copy()
    clip = dict(name="Echo", track="Keys", notes=1, beats=4, target=target)
    req = dict(action="send", scope="set", text="First question", target=target,
               clip=clip, route="plan", selection="first", client="alpha", model="a")
    chat.handle(req)
    chat.handle(dict(req, text="Double that."))
    assert [m["content"] for m in calls[-1][1:]] == ["First question", "fixture reply", "Double that."]
    chat.handle(dict(req, selection="second", clip=dict(clip, track="Bass")))
    assert len(calls[-1]) == 2 and 'Its track is "Bass"' in calls[-1][0]["content"]
    assert not any("Keys" in m["content"] for m in calls[-1])
    live.target["instance"] = "another"
    with pytest.raises(ValueError):
        chat.handle(req)
    assert len(calls) == 3 and live.edits == []
    chat.db.close()


def test_local_failure_and_set_switch_do_not_publish_or_fall_back(tmp_path, monkeypatch):
    import httpx
    import pytest

    live = LiveFixture()
    target = live.target.copy()
    clip = dict(name="Echo", track="Keys", notes=1, beats=4, target=target)
    req = dict(action="send", scope="set", text="How long?", target=target,
               clip=clip, route="ollama", selection="test")

    class SwitchDuringAnswer:
        def run(self, request, read_live):
            live.target = {"instance": "switched", "path": ""}
            return "Reply to the old selection"

    chat = Chat(tmp_path, live, SwitchDuringAnswer())

    def offline(self, url, **kwargs):
        assert str(self.base_url) == "http://127.0.0.1:11434"
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(httpx.Client, "post", offline)
    with pytest.raises(ValueError, match="Ollama could not answer"):
        chat.handle(req)
    assert live.target == target
    with pytest.raises(ValueError, match="current Set"):
        chat.handle(dict(req, route="plan"))
    assert chat.db.execute("SELECT count(*) FROM messages").fetchone()[0] == 0
    assert not live.edits
    chat.db.close()
