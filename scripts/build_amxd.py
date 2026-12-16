"""Build the Max audio and MIDI effects and its installable ZIP from the patch and Node script."""

import json
import struct
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "AbletonMCP_M4L"


def chunk(tag, data):
    return tag + struct.pack("<I", len(data)) + data


def device(kind, patch):
    return chunk(b"ampf", kind) + chunk(b"meta", bytes(4)) + chunk(b"ptch", patch + b"\0")


def midi_patch(document):
    patch = document["patcher"]
    patch["project"]["amxdtype"] = int.from_bytes(b"mmmm", "big")
    ports = {"obj-plugin-in": "midiin", "obj-plugin-out": "midiout"}
    for entry in patch["boxes"]:
        box = entry["box"]
        if box["id"] in ports:
            entry["box"] = {"id": box["id"], "maxclass": "newobj",
                            "text": ports[box["id"]], "patching_rect": box["patching_rect"]}
    patch["lines"] = [
        line for line in patch["lines"]
        if line["patchline"]["source"][0] not in ports
        and line["patchline"]["destination"][0] not in ports
    ]
    patch["lines"].append({"patchline": {"source": ["obj-plugin-in", 0],
                                         "destination": ["obj-plugin-out", 0]}})
    return json.dumps(document).encode("utf-8")


def main():
    patch = (SOURCE / "AbletonMCP.amxd.maxpat").read_bytes()
    document = json.loads(patch)
    if document["patcher"]["project"]["amxdtype"] != int.from_bytes(b"aaaa", "big"):
        raise ValueError("Expected a Max audio effect patch")

    output = ROOT / "dist" / "AbletonMCP-Max-for-Live.zip"
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for name, binary in (("AbletonMCP", device(b"aaaa", patch)),
                             ("AbletonMCP MIDI", device(b"mmmm", midi_patch(document)))):
            archive.writestr(f"{name}/{name}.amxd", binary)
            for script in ("abletonmcp-node.js", "local-models.js"):
                archive.write(SOURCE / script, f"{name}/{script}")
    print(output)


if __name__ == "__main__":
    main()
