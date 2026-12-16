"""Build the Max audio effect and its installable ZIP from the patch and Node script."""

import json
import struct
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "AbletonMCP_M4L"


def chunk(tag, data):
    return tag + struct.pack("<I", len(data)) + data


def main():
    patch = (SOURCE / "AbletonMCP.amxd.maxpat").read_bytes()
    if json.loads(patch)["patcher"]["project"]["amxdtype"] != int.from_bytes(b"aaaa", "big"):
        raise ValueError("Expected a Max audio effect patch")

    device = chunk(b"ampf", b"aaaa") + chunk(b"meta", bytes(4)) + chunk(b"ptch", patch + b"\0")
    output = ROOT / "dist" / "AbletonMCP-Max-for-Live.zip"
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        archive.writestr("AbletonMCP/AbletonMCP.amxd", device)
        for name in ("abletonmcp-node.js", "local-models.js"):
            archive.write(SOURCE / name, "AbletonMCP/" + name)
    print(output)


if __name__ == "__main__":
    main()
