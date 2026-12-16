import json
from zipfile import ZipFile

from scripts import build_amxd


def test_audio_and_midi_variants_share_the_assistant(tmp_path, monkeypatch):
    monkeypatch.setattr(build_amxd, "ROOT", tmp_path)
    build_amxd.main()
    source = (build_amxd.SOURCE / "AbletonMCP.amxd.maxpat").read_bytes()
    with ZipFile(tmp_path / "dist/AbletonMCP-Max-for-Live.zip") as archive:
        audio = archive.read("AbletonMCP/AbletonMCP.amxd")
        midi = archive.read("AbletonMCP MIDI/AbletonMCP MIDI.amxd")
        for script in ("abletonmcp-node.js", "local-models.js"):
            for folder in ("AbletonMCP", "AbletonMCP MIDI"):
                assert archive.read(f"{folder}/{script}") == (build_amxd.SOURCE / script).read_bytes()

    assert audio[8:12] == b"aaaa" and audio[32:] == source + b"\0"
    assert midi[8:12] == b"mmmm"
    patch = json.loads(midi[32:-1])["patcher"]
    original = json.loads(source)["patcher"]
    assert patch["project"]["amxdtype"] == int.from_bytes(b"mmmm", "big")
    ports = {"obj-plugin-in", "obj-plugin-out"}
    boxes = {entry["box"]["id"]: entry["box"] for entry in patch["boxes"]}
    assert [boxes[key]["text"] for key in ("obj-plugin-in", "obj-plugin-out")] == ["midiin", "midiout"]
    for entry in original["boxes"]:
        box = entry["box"]
        if box["id"] not in ports:
            assert boxes[box["id"]] == box
    shared = [entry for entry in original["lines"] if entry["patchline"]["source"][0] not in ports]
    assert patch["lines"] == shared + [
        {"patchline": {"source": ["obj-plugin-in", 0], "destination": ["obj-plugin-out", 0]}}
    ]
