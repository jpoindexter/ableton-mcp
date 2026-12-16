"""Local chat history and controlled Live requests for the desktop companion."""
import json
import os
import re
import sqlite3
import sys
import uuid

from MCP_Server.server import AbletonConnection, ABLETON_HOST, ABLETON_PORT


class Chat:
    def __init__(self, directory, live):
        directory.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(directory / "chat.sqlite3")
        self.db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY, history TEXT NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL)""")
        # Live can report a symlinked path on Save As and its resolved path on reopen.
        with self.db:
            histories = self.db.execute("SELECT DISTINCT history FROM messages WHERE history LIKE 'file:%'").fetchall()
            for (history,) in histories:
                canonical = "file:" + os.path.realpath(history[5:])
                if canonical != history:
                    self.db.execute("UPDATE messages SET history=? WHERE history=?", (canonical, history))
        self.live = live
        self.pending = None
        self.warning = ""

    def cancel_pending(self, reason):
        if self.pending:
            edit, self.pending = self.pending, None
            self.warning = f'{reason} The pending edit for {edit["name"]} was stopped.'
            with self.db:
                self.add(edit["history"], "Assistant", self.warning)

    def add(self, history, role, text):
        self.db.execute("INSERT INTO messages(history, role, text) VALUES (?, ?, ?)",
                        (history, role, text))

    def handle(self, request):
        action = request["action"]
        scope = request["scope"]
        if scope not in ("set", "global"):
            raise ValueError("Unknown conversation.")
        context = self.live.send_command("get_chat_context")
        target = context["target"]
        scratch = "untitled:" + target["instance"]
        key = "file:" + os.path.realpath(target["path"]) if target["path"] else scratch
        history = "global" if scope == "global" else key
        if self.pending and self.pending["target"] != target:
            self.cancel_pending("Set changed.")
        with self.db:
            if key != scratch:
                self.db.execute("UPDATE messages SET history=? WHERE history=?", (key, scratch))
            note = self.warning
            if action == "send":
                if request.get("target") != target:
                    raise ValueError("The displayed Set changed. Check the connected Set and send again.")
                text = request["text"].strip()
                if not 0 < len(text) <= 4000:
                    raise ValueError("Enter a message of up to 4,000 characters.")
                self.add(history, "You", text)
                match = re.fullmatch(r"(mute|unmute)\s+(.+)", text, re.I)
                if match:
                    track = match[2].strip().strip('"')
                    matches = [n for n in context["tracks"] if n.casefold() == track.casefold()]
                    if self.pending:
                        reply = "Apply or cancel the pending edit first."
                    elif len(matches) != 1:
                        reply = f'No unique track named “{track}” in {context["name"]}.'
                    else:
                        self.pending = {"id": uuid.uuid4().hex, "target": target, "name": context["name"],
                                        "history": history, "track": matches[0], "mute": match[1].lower() == "mute"}
                        reply = f'Ready to {match[1].lower()} {matches[0]} in {context["name"]}.'
                elif text.lower().rstrip("?.") in ("tempo", "what’s my tempo", "what's my tempo"):
                    reply = f'{context["name"]} is at {context["tempo"]:g} BPM.'
                elif text.lower().rstrip("?.") in ("tracks", "list tracks"):
                    reply = ", ".join(context["tracks"]) or "The Set has no tracks."
                else:
                    reply = "Saved as a note."
                self.add(history, "Assistant", reply)
            elif action in ("apply", "cancel"):
                if not self.pending or self.pending["id"] != request.get("id") or self.pending["history"] != history:
                    note = note or "This edit is no longer pending in this chat."
                else:
                    edit, self.pending = self.pending, None
                    if action == "cancel":
                        note = "Pending edit cancelled."
                    else:
                        try:
                            result = self.live.send_command("apply_chat_mute", {
                                "target": edit["target"], "track": edit["track"], "mute": edit["mute"]})
                            state = "muted" if result["mute"] else "unmuted"
                            note = f'{edit["track"]} is {state} in {edit["name"]}.'
                        except Exception as error:
                            note = f'Edit unconfirmed: {error}'
                    self.add(history, "Assistant", note)
            elif action != "state":
                raise ValueError("Unknown chat action.")
        self.warning = ""
        rows = self.db.execute("SELECT id, role, text FROM messages WHERE history=? ORDER BY id", (history,))
        pending = self.pending if self.pending and self.pending["history"] == history else None
        return {"target": target, "name": context["name"], "messages": [
            {"id": i, "role": role, "text": text} for i, role, text in rows],
            "pending": pending, "notice": note}


def serve(directory):
    live = AbletonConnection(host=ABLETON_HOST, port=ABLETON_PORT)
    chat = Chat(directory, live)
    try:
        for line in sys.stdin:
            try:
                reply = {"value": chat.handle(json.loads(line))}
            except Exception as error:
                live.disconnect()
                chat.cancel_pending("Connection or target changed.")
                reply = {"error": chat.warning or str(error)}
            print(json.dumps(reply), flush=True)
    finally:
        live.disconnect()
        chat.cancel_pending("Chat closed.")
        chat.db.close()
