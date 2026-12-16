"""Exercise the published MCP schemas and the Live dispatch boundary."""

import ast
import importlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from MCP_Server import server


@pytest.fixture
def remote(monkeypatch):
    monkeypatch.setitem(
        sys.modules, "_Framework.ControlSurface", SimpleNamespace(ControlSurface=object)
    )
    module = importlib.import_module("AbletonMCP_Remote_Script")
    instance = object.__new__(module.AbletonMCP)
    instance.log_message = Mock()
    instance.schedule_message = lambda delay, task: task()
    return instance


def test_move_device_uses_final_index_and_checks_live_order(remote):
    a, b, c = object(), object(), object()
    track = SimpleNamespace(devices=[a, b, c])

    def move(device, target, slot):
        following = target.devices[slot] if slot < len(target.devices) else None
        target.devices.remove(device)
        if following is None:
            target.devices.append(device)
        else:
            target.devices.insert(target.devices.index(following), device)

    remote._song = SimpleNamespace(tracks=[track], move_device=move)
    for source, dest, expected in [(0, 1, [b, a, c]), (1, 0, [a, b, c]), (0, 3, [b, c, a])]:
        assert remote._move_device(0, source, dest) == {"success": True}
        assert track.devices == expected

    remote._song.move_device = Mock()
    assert "error" in remote._move_device(0, 0, 1)


@pytest.mark.asyncio
async def test_every_remote_command_has_a_tool(remote):
    source = Path(sys.modules[remote.__module__].__file__).read_text()
    commands = {
        node.comparators[0].value
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Compare)
        and isinstance(node.left, ast.Name)
        and node.left.id == "command_type"
        and isinstance(node.ops[0], ast.Eq)
    }
    names = {tool.name for tool in await server.mcp.list_tools()}
    assert commands <= names
    assert {"create_audio_clip", "load_item_to_track", "load_drum_kit"} <= names


@pytest.mark.asyncio
async def test_documented_tool_signatures_match_server():
    docs = Path(__file__).resolve().parents[2] / "docs" / "TOOLS.md"
    index = docs.read_text(encoding="utf-8").split("## All MCP tools\n", 1)[1]
    signatures = []
    for tool in await server.mcp.list_tools():
        schema = tool.inputSchema
        required = schema.get("required", [])
        args = [k if k in required else k + "?" for k in schema["properties"]]
        signatures.append(f"{tool.name}({', '.join(args)})")
    assert index.split("```text\n")[1].split("```")[0].splitlines() == sorted(signatures)


@pytest.mark.asyncio
async def test_clip_target_and_validation(monkeypatch):
    connection = Mock()
    connection.send_command.return_value = {"name": "verse"}
    monkeypatch.setattr(server, "get_ableton_connection", lambda: connection)
    target = {"track_index": 3, "clip_index": 2}
    result = await server.mcp.call_tool("get_clip_info", target)
    assert json.loads(result[0][0].text)["name"] == "verse"
    connection.send_command.assert_called_once_with("get_clip_info", target)
    connection.reset_mock()
    for args in [dict(target, track_index=-1), {"track_index": 0}]:
        with pytest.raises(Exception, match="track_index|clip_index"):
            await server.mcp.call_tool("duplicate_clip_loop", args)
    with pytest.raises(Exception, match="pitch"):
        await server.mcp.call_tool(
            "set_clip_notes",
            dict(
                target,
                notes=[{"pitch": 144, "start_time": 0, "duration": 1, "velocity": 99}],
            ),
        )
    connection.send_command.assert_not_called()


def test_browser_routes(remote):
    plugin = SimpleNamespace(
        name="Synth",
        uri="query:Plugins#Synth",
        is_folder=False,
        is_loadable=True,
        is_device=True,
        children=[],
    )
    preset = SimpleNamespace(name="Bright.adv", uri="preset:bright", is_loadable=True,
                             is_folder=False, is_device=False)
    plugin.children.append(preset)
    folder = SimpleNamespace(
        name="Plug-Ins", children=[plugin], uri="query:Plugins", is_folder=True
    )
    browser = SimpleNamespace(
        plugins=folder, instruments=SimpleNamespace(children=[]), load_item=Mock()
    )
    remote.application = lambda: SimpleNamespace(browser=browser)
    remote._song = SimpleNamespace(
        tracks=[SimpleNamespace(name="Keys")], view=SimpleNamespace()
    )
    assert remote._browse_path(["plugins"])["items"][0]["uri"] == plugin.uri
    assert remote._search_browser("synth", "plugins")["result_count"] == 1
    assert remote._search_browser("bright", "plugins")["results"] == [{
        "name": preset.name, "uri": preset.uri, "category": "plugins",
        "is_loadable": True, "is_device": False,
    }]
    assert remote._search_browser("bright", "instruments")["result_count"] == 0
    assert remote._get_browser_item(None, "plugins/Synth")["found"]
    result = remote._process_command(
        {
            "type": "load_instrument_or_effect",
            "params": {"track_index": 0, "uri": plugin.uri},
        }
    )
    assert result["status"] == "success", result
    browser.load_item.assert_called_once_with(plugin)


def test_device_preset_search_respects_depth_and_result_limits(remote):
    def item(name, children=(), is_device=False):
        return SimpleNamespace(name=name, children=children, is_device=is_device, is_folder=False)

    branch = item("Match at depth 4", [item("Match beyond depth limit")], is_device=True)
    for _ in range(4):
        branch = item("Device", [branch], is_device=True)
    presets = [item(f"Match {index}") for index in range(60)]
    root = SimpleNamespace(children=[branch, item("Other device", presets, is_device=True)])
    remote.application = lambda: SimpleNamespace(browser=SimpleNamespace(audio_effects=root))
    found = remote._search_browser("match", "audio_effects")
    assert found["result_count"] == 50
    assert [row["name"] for row in found["results"]] == [
        "Match at depth 4", *(preset.name for preset in presets[:49])
    ]


def test_audio_import_rejects_occupied_slot(remote, tmp_path):
    slot = SimpleNamespace(has_clip=True, create_audio_clip=Mock())
    remote._song = SimpleNamespace(
        tracks=[SimpleNamespace(has_audio_input=True, clip_slots=[slot])]
    )
    path = tmp_path / "test.wav"
    path.touch()
    params = {"track_index": 0, "clip_index": 0, "path": str(path)}
    result = remote._process_command({"type": "create_audio_clip", "params": params})
    assert result["status"] == "error" and "occupied" in result["message"]
    slot.create_audio_clip.assert_not_called()


def test_bad_notes_preserve_original_clip(remote):
    clip = Mock(is_midi_clip=True, length=4)
    remote._song = SimpleNamespace(
        tracks=[SimpleNamespace(clip_slots=[SimpleNamespace(clip=clip)])]
    )
    response = remote._process_command(
        {
            "type": "set_clip_notes",
            "params": {"track_index": 0, "clip_index": 0, "notes": [{"pitch": 60}]},
        }
    )
    clip.remove_notes.assert_not_called()
    clip.replace_selected_notes.assert_not_called()
    assert response["status"] == "error" or response["result"].get("error")


def test_unavailable_operations_do_not_report_success(remote):
    clip = SimpleNamespace(is_midi_clip=False, quantize=Mock())
    track = SimpleNamespace(clip_slots=[SimpleNamespace(has_clip=True, clip=clip)])
    remote._song = SimpleNamespace(tracks=[track])
    for command in ["commit_groove", "set_clip_start_time", "set_clip_fade_in"]:
        result = remote._process_command(
            {"type": command, "params": {"track_index": 0, "clip_index": 0}}
        )
        assert result["status"] == "error" or result["result"].get("error"), command
    clip.quantize.assert_not_called()


def test_locator_never_toggles_an_existing_cue(remote):
    remote._song = SimpleNamespace(
        current_song_time=2,
        is_playing=False,
        cue_points=[SimpleNamespace(name="A", time=4)],
        set_or_delete_cue=Mock(),
    )
    response = remote._process_command(
        {"type": "create_locator", "params": {"time": 4}}
    )
    remote._song.set_or_delete_cue.assert_not_called()
    assert response["status"] == "error"
    assert remote._song.current_song_time == 2


def test_routing_rejects_missing_channel_and_restores_type(remote):
    original = SimpleNamespace(display_name="First")
    other = SimpleNamespace(display_name="Other")
    track = SimpleNamespace(
        input_routing_type=original,
        input_routing_channel=None,
        available_input_routing_types=[original, other],
        available_input_routing_channels=[],
    )
    remote._song = SimpleNamespace(tracks=[track])
    with pytest.raises(ValueError, match="channel"):
        remote._set_track_input_routing(0, "Other", "missing")
    assert track.input_routing_type == original


def test_unsupported_automation_preserves_envelope(remote):
    envelope = SimpleNamespace(clear=Mock())
    clip = SimpleNamespace(
        automation_envelope=lambda param: envelope,
        create_automation_envelope=lambda param: envelope,
    )
    param = SimpleNamespace(name="Filter", min=0, max=1)
    track = SimpleNamespace(
        clip_slots=[SimpleNamespace(has_clip=True, clip=clip)],
        devices=[SimpleNamespace(parameters=[param], name="Synth")],
    )
    remote._song = SimpleNamespace(tracks=[track])
    response = remote._process_command(
        {
            "type": "set_clip_automation",
            "params": {
                "track_index": 0,
                "clip_index": 0,
                "parameter_name": "Filter",
                "envelope_data": [{"time": 0, "value": 0.3}],
            },
        }
    )
    envelope.clear.assert_not_called()
    assert response["status"] == "error" or response["result"].get("error")


@pytest.mark.asyncio
async def test_live_tools_dispatch_to_named_handlers(remote):
    """Run every new schema through FastMCP and the real remote dispatcher."""
    from mcp.server.fastmcp import FastMCP

    from MCP_Server.live_tools import register_live_tools

    def send(command, **params):
        response = remote._process_command({"type": command, "params": params})
        assert response["status"] == "success", response
        return json.dumps(response["result"])

    mcp = FastMCP("test")
    register_live_tools(mcp, send)
    examples = {
        "target": {"instance": "current", "path": "/test.als"},
        "start_time": 0.5,
        "end_time": 3.0,
        "pitch_start": 20,
        "pitch_end": 80,
        "action_a": "next",
        "action_b": "stop",
        "chance": 0.25,
        "time": 1.0,
        "start": 1.0,
        "end": 2.0,
        "category_type": "plugins",
        "item_type": "folder",
        "notes": [
            {
                "pitch": 60,
                "start_time": 0,
                "duration": 1,
                "velocity": 100,
                "mute": False,
            }
        ],
    }
    for tool in await mcp.list_tools():
        handler = Mock(return_value={"name": tool.name})
        setattr(remote, "_" + tool.name, handler)
        params = {}
        for key, schema in tool.inputSchema["properties"].items():
            if key in examples:
                params[key] = examples[key]
            elif "enum" in schema:
                params[key] = schema["enum"][1]
            else:
                params[key] = {
                    "integer": 3,
                    "string": "test",
                    "boolean": True,
                    "number": 0.5,
                    None: "test",
                }[schema.get("type")]
        result = await mcp.call_tool(tool.name, params)
        assert json.loads(result[0][0].text)["name"] == tool.name
        handler.assert_called_once_with(*params.values())


def test_midi_track_does_not_read_audio_or_group_properties(remote):
    class MidiTrack:
        is_foldable = False
        has_audio_output = False
        output_meter_level = 0.3

        @property
        def fold_state(self):
            raise RuntimeError("Not a group")

        @property
        def output_meter_left(self):
            raise RuntimeError("MIDI output")

    remote._song = SimpleNamespace(tracks=[MidiTrack()])
    assert remote._get_track_is_foldable(0) == {
        "is_foldable": False,
        "fold_state": None,
    }
    assert remote._get_track_output_meter(0) == {"output_meter_level": 0.3}


def test_pending_mute_rechecks_set_inside_scheduled_callback(remote):
    track_a = SimpleNamespace(name="Kick", mute=False)
    track_b = SimpleNamespace(name="Kick", mute=False)
    a = SimpleNamespace(file_path="/A.als", tracks=[track_a], tempo=120)
    b = SimpleNamespace(file_path="/B.als", tracks=[track_b], tempo=120)
    remote._song = a
    remote._chat_instance = "first"
    remote.running = True
    remote.song = lambda: remote._song
    remote.application = lambda: SimpleNamespace(get_document=remote.song)
    target = remote._get_chat_context()["target"]
    def change_before_dispatch(delay, callback):
        remote._song = b
        callback()
    remote.schedule_message = change_before_dispatch
    result = remote._process_command({"type": "apply_chat_mute", "params": {
        "target": target, "track": "Kick", "mute": True}})
    assert result["status"] == "error" and "Set changed" in result["message"]
    assert not track_a.mute and not track_b.mute
    result = remote._process_command({"type": "set_tempo", "params": {"target": target, "tempo": 125}})
    assert result["status"] == "error" and "Set changed" in result["message"]
    assert a.tempo == b.tempo == 120


@pytest.mark.asyncio
async def test_old_tool_propagates_live_error(monkeypatch):
    connection = Mock()
    connection.send_command.side_effect = ValueError("Track index out of range")
    monkeypatch.setattr(server, "get_ableton_connection", lambda: connection)
    with pytest.raises(Exception, match="Track index out of range"):
        await server.mcp.call_tool("get_track_info", {"track_index": 9})
