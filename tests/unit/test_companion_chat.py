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
