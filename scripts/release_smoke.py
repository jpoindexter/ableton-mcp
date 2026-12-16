"""Verify an installed Ableton MCP server over stdio in an explicitly disposable Set."""
import argparse
import asyncio
import json
from pathlib import Path
from uuid import uuid4

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(command, disposable_set):
    expected = disposable_set.resolve(strict=True)
    async with stdio_client(StdioServerParameters(command=str(command.resolve(strict=True)))) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            tools = {tool.name for tool in (await session.list_tools()).tools}

            print(f"Discovered {len(tools)} tools via {command}.", flush=True)

            async def call(name, /, **args):
                if name not in tools:
                    raise RuntimeError(f"Missing tool {name}. Check the client tool allowlist.")
                result = await session.call_tool(name, args)
                text = result.content[0].text
                if result.isError or text.startswith("Error"):
                    raise RuntimeError(f"{name}: {text}")
                return text

            async def guard():
                path = json.loads(await call("get_session_path")).get("path")
                if not path or Path(path).resolve() != expected:
                    raise RuntimeError("The active Set differs from the disposable Set.")

            async def tracks():
                return json.loads(await call("get_all_track_names"))

            await guard()
            original = await tracks()
            info = json.loads(await call("get_session_info"))
            tempo = info["tempo"]
            bar_length = 4 * info["signature_numerator"] / info["signature_denominator"]
            step = bar_length / 4
            print(f"Verified Set {expected} at {tempo} BPM.", flush=True)
            needed = {"create_midi_track", "set_track_name", "get_clip_info", "create_clip",
                      "add_notes_to_clip", "get_clip_notes", "delete_track"}
            if not needed <= tools:
                raise RuntimeError(f"Missing write or cleanup tools: {sorted(needed - tools)}")
            marker = "MCP smoke " + uuid4().hex[:12]
            index = len(original["tracks"])
            target = {"track_index": index, "clip_index": 0}
            await guard()
            await call("create_midi_track", index=-1)
            await guard()
            current = await tracks()
            if current["tracks"][:-1] != original["tracks"] or len(current["tracks"]) != index + 1:
                raise RuntimeError("Track list changed during creation. Inspect the disposable Set.")
            await call("set_track_name", track_index=index, name=marker)

            async def owned_index():
                await guard()
                matches = [t["index"] for t in (await tracks())["tracks"] if t["name"] == marker]
                if len(matches) != 1:
                    raise RuntimeError("Cannot identify the temporary track.")
                return matches[0]

            try:
                target["track_index"] = await owned_index()
                await call("create_clip", **target, length=4 * bar_length)
                info = json.loads(await call("get_clip_info", **target))
                if not info["is_midi_clip"] or info["length"] != 4 * bar_length:
                    raise RuntimeError("Live did not create a four-bar MIDI clip.")
                notes = [dict(pitch=p, start_time=beat * step, duration=step / 4, velocity=v, mute=False)
                         for beat in range(16) for p, v in [(36, 100), (38, 85), (42, 70)]]
                target["track_index"] = await owned_index()
                await call("add_notes_to_clip", **target, notes=notes)
                actual = json.loads(await call("get_clip_notes", **target))["notes"]
                def values(note):
                    return tuple(note[key] for key in ("pitch", "start_time", "duration", "velocity", "mute"))
                if sorted(map(values, actual)) != sorted(map(values, notes)):
                    raise RuntimeError("Live note readback differs from the 48 requested notes.")
            finally:
                await call("delete_track", track_index=await owned_index())
            await guard()
            if await tracks() != original or json.loads(await call("get_session_info"))["tempo"] != tempo:
                raise RuntimeError("The original track list or tempo changed.")
            print(f"{len(tools)} tools. Four bars and 48 notes verified. Original tracks and {tempo} BPM restored.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", required=True, type=Path)
    parser.add_argument("--disposable-set", required=True, type=Path)
    options = parser.parse_args()
    asyncio.run(check(options.server, options.disposable_set))
