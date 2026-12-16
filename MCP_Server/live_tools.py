"""Typed MCP endpoints for Live commands with JSON responses."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    NonNegativeFloat,
    NonNegativeInt,
    PositiveFloat,
    StrictBool,
    model_validator,
)

Index = Annotated[int, Field(ge=0, strict=True)]
Pitch = Annotated[int, Field(ge=0, le=127, strict=True)]
Fraction = Annotated[float, Field(ge=0, le=1)]
Text = Annotated[str, Field(min_length=1)]
FollowAction = Literal[
    "none", "stop", "again", "previous", "next", "first", "last", "any", "other", "jump"
]


class SetTarget(BaseModel):
    model_config = ConfigDict(extra="forbid")
    instance: Text
    path: str


class MidiNote(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    pitch: Pitch
    start_time: NonNegativeFloat
    duration: PositiveFloat
    velocity: Annotated[int, Field(ge=1, le=127, strict=True)]
    mute: bool = False

    @model_validator(mode="before")
    @classmethod
    def accept_range_result(cls, note):
        # The range query also returns the legacy "start" key.
        if isinstance(note, dict) and "start" in note:
            note = dict(note)
            start = note.pop("start")
            if note.setdefault("start_time", start) != start:
                raise ValueError("Conflicting MIDI note start times")
        return note


def register_live_tools(mcp, send):
    """Keep the command name and the MCP name identical for direct Live calls."""

    @mcp.tool()
    def get_chat_context() -> str:
        """Read the current Set target, name, tempo and track names."""
        return send("get_chat_context")

    @mcp.tool()
    def apply_chat_mute(target: SetTarget, track: Text, mute: bool) -> str:
        """Mute or unmute a unique track only in the originally observed Set."""
        return send("apply_chat_mute", target=target.model_dump(), track=track, mute=mute)

    def clip_tool(command, description):
        @mcp.tool(name=command, description=description)
        def run(track_index: Index, clip_index: Index) -> str:
            return send(command, track_index=track_index, clip_index=clip_index)

    clip_tool("deselect_all_notes", "Deselect all notes in clip.")
    clip_tool("duplicate_clip_loop", "Duplicate clip loop (double length).")
    clip_tool(
        "get_audio_clip_file_path", "Get the file path of an audio clip's sample."
    )
    clip_tool("get_clip_end_time", "Get clip end time.")
    clip_tool("get_clip_fades", "Get audio clip fade settings.")
    clip_tool("get_clip_follow_action", "Get the follow action settings of a clip.")
    clip_tool("get_clip_has_envelopes", "Check if clip has automation envelopes.")
    clip_tool("get_clip_info", "Get clip metadata without notes.")
    clip_tool("get_clip_is_playing", "Check if clip is playing.")
    clip_tool(
        "get_clip_launch_mode",
        "Get the clip launch mode (trigger, gate, toggle or repeat).",
    )
    clip_tool("get_clip_launch_quantization", "Get the launch quantization of a clip.")
    clip_tool("get_clip_playing_position", "Get clip's current playing position.")
    clip_tool("get_clip_ram_mode", "Get whether an audio clip is loaded into RAM.")
    clip_tool("get_clip_start_end_markers", "Get clip start/end markers.")
    clip_tool("get_clip_start_time", "Get clip start time.")
    clip_tool("get_clip_velocity_amount", "Get MIDI clip velocity amount.")
    clip_tool("set_detail_clip", "Set clip to show in detail view.")

    def track_tool(command, description):
        @mcp.tool(name=command, description=description)
        def run(track_index: Index) -> str:
            return send(command, track_index=track_index)

    track_tool(
        "get_track_available_input_types",
        "Get available input routing types for track.",
    )
    track_tool(
        "get_track_available_output_types",
        "Get available output routing types for track.",
    )
    track_tool("get_track_capabilities", "Get track capabilities.")
    track_tool(
        "get_track_crossfade_assign",
        "Get the crossfade assignment of a track (A, B, or None).",
    )
    track_tool("get_track_delay", "Get track delay in ms when exposed by Live. Unavailable on 12.4.25b3.")
    track_tool(
        "get_track_fired_slot_index",
        "Get the index of the most recently fired clip slot on a track.",
    )
    track_tool("get_track_implicit_arm", "Get track implicit arm state.")
    track_tool(
        "get_track_is_foldable", "Check if track can be folded (is group track)."
    )
    track_tool("get_track_is_grouped", "Check if track is in a group.")
    track_tool(
        "get_track_output_meter",
        "Get the output meter level of a track (for metering).",
    )
    track_tool(
        "get_track_playing_slot_index",
        "Get the index of the currently playing clip slot on a track.",
    )
    track_tool("solo_exclusive", "Solo track exclusively.")

    def song_tool(command, description):
        @mcp.tool(name=command, description=description)
        def run() -> str:
            return send(command)

    song_tool("continue_playing", "Continue playing from current position.")
    song_tool("create_return_track", "Create return track.")
    song_tool(
        "get_all_track_names",
        "List indexed track and return names and the master name.",
    )
    song_tool("get_arrangement_overdub", "Get arrangement overdub state.")
    song_tool("get_back_to_arrangement", "Get whether back to arrangement is needed.")
    song_tool("get_can_capture_midi", "Check if MIDI can be captured.")
    song_tool("get_clip_trigger_quantization", "Get global clip trigger quantization.")
    song_tool("get_count_in_duration", "Get count-in duration.")
    song_tool("get_crossfader", "Get the master crossfader value.")
    song_tool("get_cue_volume", "Get cue/preview volume.")
    song_tool("get_current_song_time", "Get current playback position.")
    song_tool("get_detail_clip", "Get currently selected clip in detail view.")
    song_tool(
        "get_draw_mode", "Get whether draw mode is enabled (for MIDI note entry)."
    )
    song_tool("get_exclusive_arm", "Get exclusive arm setting.")
    song_tool("get_exclusive_solo", "Get exclusive solo setting.")
    song_tool("get_follow_mode", "Get whether follow mode (auto-scroll) is enabled.")
    song_tool("get_grid_quantization", "Get the current grid quantization setting.")
    song_tool("get_groove_amount", "Get global groove amount.")
    song_tool("get_highlighted_clip_slot", "Get highlighted clip slot.")
    song_tool("get_master_output_meter", "Get master output meter levels.")
    song_tool("get_midi_recording_quantization", "Get MIDI recording quantization.")
    song_tool("get_punch_settings", "Get punch in/out settings.")
    song_tool("get_record_mode", "Get record mode states.")
    song_tool("get_selected_device", "Get currently selected device.")
    song_tool("get_selected_scene", "Get selected scene index.")
    song_tool("get_selected_track", "Get selected track index.")
    song_tool("get_session_automation_record", "Get session automation record state.")
    song_tool("get_signature", "Get time signature.")
    song_tool("get_song_length", "Get song length in beats.")
    song_tool("get_song_root_note", "Get the song's root note (key signature).")
    song_tool("get_song_scale", "Get the song's scale mode.")
    song_tool("get_swing_amount", "Get the global swing amount.")
    song_tool("get_view_zoom", "Get the current view zoom when exposed by Live. Unavailable on 12.4.25b3.")
    song_tool("jump_to_next_cue", "Jump to next cue point.")
    song_tool("jump_to_prev_cue", "Jump to previous cue point.")
    song_tool("re_enable_automation", "Re-enable automation (un-override all).")
    song_tool("stop_all_clips", "Stop all playing clips.")
    song_tool("tap_tempo", "Tap tempo.")
    song_tool("trigger_back_to_arrangement", "Trigger back to arrangement.")
    song_tool("unmute_all", "Unmute all tracks.")
    song_tool("unsolo_all", "Unsolo all tracks.")

    def device_tool(command, description):
        @mcp.tool(name=command, description=description)
        def run(track_index: Index, device_index: Index) -> str:
            return send(command, track_index=track_index, device_index=device_index)

    device_tool("get_device_view_state", "Get device view state.")
    device_tool("get_drum_rack_pads", "Get info about all pads in a drum rack.")
    device_tool("get_rack_macros", "Get all macro knob values from a rack device.")
    device_tool("get_simpler_parameters", "Get Simpler playback parameters.")
    device_tool("get_simpler_sample_info", "Get Simpler/Sampler sample info.")
    device_tool("select_device", "Select device for viewing.")

    def switch_tool(command, description):
        @mcp.tool(name=command, description=description)
        def run(enabled: bool) -> str:
            return send(command, enabled=enabled)

    switch_tool("set_arrangement_overdub", "Set arrangement overdub state.")
    switch_tool("set_draw_mode", "Set draw mode.")
    switch_tool("set_exclusive_arm", "Set exclusive arm.")
    switch_tool("set_exclusive_solo", "Set exclusive solo.")
    switch_tool("set_follow_mode", "Set follow mode (auto-scroll).")
    switch_tool("set_punch_in", "Enable/disable punch in.")
    switch_tool("set_punch_out", "Enable/disable punch out.")
    switch_tool("set_session_automation_record", "Set session automation record state.")

    @mcp.tool()
    def get_send_pre_post(track_index: Index, send_index: Index) -> str:
        """Get send pre/post fader state."""
        return send("get_send_pre_post", track_index=track_index, send_index=send_index)

    @mcp.tool()
    def get_drum_pad_info(
        track_index: Index, device_index: Index, pad_index: Pitch
    ) -> str:
        """Get detailed drum pad info."""
        return send(
            "get_drum_pad_info",
            track_index=track_index,
            device_index=device_index,
            pad_index=pad_index,
        )

    @mcp.tool()
    def get_notes_in_range(
        track_index: Index,
        clip_index: Index,
        start_time: NonNegativeFloat = 0,
        end_time: PositiveFloat = 4,
        pitch_start: Pitch = 0,
        pitch_end: Pitch = 127,
    ) -> str:
        """Get notes starting in [start_time, end_time) beats and the inclusive pitch range."""
        if end_time <= start_time or pitch_end < pitch_start:
            raise ValueError("Invalid note range")
        return send(
            "get_notes_in_range",
            track_index=track_index,
            clip_index=clip_index,
            start_time=start_time,
            end_time=end_time,
            pitch_start=pitch_start,
            pitch_end=pitch_end,
        )

    @mcp.tool()
    def load_browser_item(track_index: Index, item_uri: Text) -> str:
        """Load a browser item onto a track by its URI."""
        return send("load_browser_item", track_index=track_index, item_uri=item_uri)

    @mcp.tool()
    def ungroup_tracks(group_track_index: Index) -> str:
        """Ungroup if Live exposes the operation. On the tested Mac (Live 12.4.25b3), select the group in Live and press Cmd+Shift+G."""
        return send("ungroup_tracks", group_track_index=group_track_index)

    @mcp.tool()
    def load_device_preset(
        track_index: Index, device_index: Index, preset_uri: Text
    ) -> str:
        """Load a preset onto a device."""
        return send(
            "load_device_preset",
            track_index=track_index,
            device_index=device_index,
            preset_uri=preset_uri,
        )

    @mcp.tool()
    def set_clip_launch_mode(
        track_index: Index,
        clip_index: Index,
        mode: Literal[0, 1, 2, 3, "trigger", "gate", "toggle", "repeat"],
    ) -> str:
        """Set launch mode (0 trigger, 1 gate, 2 toggle, 3 repeat)."""
        return send(
            "set_clip_launch_mode",
            track_index=track_index,
            clip_index=clip_index,
            mode=mode,
        )

    @mcp.tool()
    def set_clip_launch_quantization(
        track_index: Index, clip_index: Index, quantization: NonNegativeInt
    ) -> str:
        """Set the launch quantization of a clip."""
        return send(
            "set_clip_launch_quantization",
            track_index=track_index,
            clip_index=clip_index,
            quantization=quantization,
        )

    @mcp.tool()
    def set_clip_follow_action(
        track_index: Index,
        clip_index: Index,
        action_a: FollowAction | None = None,
        action_b: FollowAction | None = None,
        chance: FiniteFloat | None = None,
        time: NonNegativeFloat | None = None,
    ) -> str:
        """Update follow actions on Live versions exposing these clip properties."""
        if action_a is action_b is chance is time is None:
            raise ValueError("Provide at least one follow action setting")
        return send(
            "set_clip_follow_action",
            track_index=track_index,
            clip_index=clip_index,
            action_a=action_a,
            action_b=action_b,
            chance=chance,
            time=time,
        )

    @mcp.tool()
    def set_crossfader(value: FiniteFloat) -> str:
        """Set the master crossfader within the range returned by get_crossfader."""
        return send("set_crossfader", value=value)

    @mcp.tool()
    def set_track_crossfade_assign(track_index: Index, assign: Literal[0, 1, 2]) -> str:
        """Set the track crossfade assignment (0=A, 1=None, 2=B)."""
        return send(
            "set_track_crossfade_assign", track_index=track_index, assign=assign
        )

    @mcp.tool()
    def set_swing_amount(amount: Fraction) -> str:
        """Set the global swing amount (0.0 to 1.0)."""
        return send("set_swing_amount", amount=amount)

    @mcp.tool()
    def set_groove_amount(amount: Annotated[float, Field(ge=0, le=1.3)]) -> str:
        """Set global groove amount."""
        return send("set_groove_amount", amount=amount)

    @mcp.tool()
    def set_song_root_note(root_note: Annotated[int, Field(ge=0, le=11)]) -> str:
        """Set the song's root note (0-11, C=0)."""
        return send("set_song_root_note", root_note=root_note)

    @mcp.tool()
    def place_session_clip(
        target: SetTarget, track_index: Index, clip_index: Index, source_ref: Text,
        start_beat: Annotated[FiniteFloat, Field(ge=0, strict=True)],
    ) -> str:
        """Copy a Session MIDI clip onto its track. Use get_chat_context and get_clip_info first."""
        return send("place_session_clip", target=target.model_dump(), track_index=track_index,
                    clip_index=clip_index, source_ref=source_ref, start_beat=start_beat)

    @mcp.tool()
    def set_clip_slot_stop_button(
        track_index: Index, clip_index: Index, has_stop_button: StrictBool
    ) -> str:
        """Remove or restore the stop button on an empty Session slot (zero-based indices)."""
        return send(
            "set_clip_slot_stop_button",
            track_index=track_index,
            clip_index=clip_index,
            has_stop_button=has_stop_button,
        )

    @mcp.tool()
    def set_clip_ram_mode(track_index: Index, clip_index: Index, enabled: bool) -> str:
        """Set whether an audio clip is loaded into RAM."""
        return send(
            "set_clip_ram_mode",
            track_index=track_index,
            clip_index=clip_index,
            enabled=enabled,
        )

    @mcp.tool()
    def set_grid_quantization(
        quantization: NonNegativeInt, triplet: bool = False
    ) -> str:
        """Set the grid quantization."""
        return send("set_grid_quantization", quantization=quantization, triplet=triplet)

    @mcp.tool()
    def set_drum_rack_pad_mute(
        track_index: Index, device_index: Index, note: Pitch, mute: bool
    ) -> str:
        """Mute/unmute a drum rack pad by note number."""
        return send(
            "set_drum_rack_pad_mute",
            track_index=track_index,
            device_index=device_index,
            note=note,
            mute=mute,
        )

    @mcp.tool()
    def set_drum_rack_pad_solo(
        track_index: Index, device_index: Index, note: Pitch, solo: bool
    ) -> str:
        """Solo/unsolo a drum rack pad by note number."""
        return send(
            "set_drum_rack_pad_solo",
            track_index=track_index,
            device_index=device_index,
            note=note,
            solo=solo,
        )

    @mcp.tool()
    def set_rack_macro(
        track_index: Index, device_index: Index, macro_index: Index, value: FiniteFloat
    ) -> str:
        """Set a macro by its index from get_rack_macros."""
        return send(
            "set_rack_macro",
            track_index=track_index,
            device_index=device_index,
            macro_index=macro_index,
            value=value,
        )

    @mcp.tool()
    def set_track_delay(track_index: Index, delay_ms: FiniteFloat) -> str:
        """Set track delay in ms when exposed by Live. Unavailable on 12.4.25b3."""
        return send("set_track_delay", track_index=track_index, delay_ms=delay_ms)

    @mcp.tool()
    def set_clip_start_marker(
        track_index: Index, clip_index: Index, position: FiniteFloat
    ) -> str:
        """Set clip start marker."""
        return send(
            "set_clip_start_marker",
            track_index=track_index,
            clip_index=clip_index,
            position=position,
        )

    @mcp.tool()
    def set_clip_end_marker(
        track_index: Index, clip_index: Index, position: FiniteFloat
    ) -> str:
        """Set clip end marker."""
        return send(
            "set_clip_end_marker",
            track_index=track_index,
            clip_index=clip_index,
            position=position,
        )

    @mcp.tool()
    def set_clip_velocity_amount(
        track_index: Index, clip_index: Index, amount: Fraction
    ) -> str:
        """Set MIDI clip velocity amount."""
        return send(
            "set_clip_velocity_amount",
            track_index=track_index,
            clip_index=clip_index,
            amount=amount,
        )

    @mcp.tool()
    def set_clip_trigger_quantization(quantization: NonNegativeInt) -> str:
        """Set global clip trigger quantization."""
        return send("set_clip_trigger_quantization", quantization=quantization)

    @mcp.tool()
    def set_midi_recording_quantization(quantization: NonNegativeInt) -> str:
        """Set MIDI recording quantization."""
        return send("set_midi_recording_quantization", quantization=quantization)

    @mcp.tool()
    def set_signature(
        numerator: Annotated[int, Field(ge=1, le=99)],
        denominator: Literal[1, 2, 4, 8, 16],
    ) -> str:
        """Set the song time signature."""
        return send("set_signature", numerator=numerator, denominator=denominator)

    @mcp.tool()
    def set_current_song_time(time: NonNegativeFloat) -> str:
        """Set the playback position in beats."""
        return send("set_current_song_time", time=time)

    @mcp.tool()
    def delete_return_track(index: Index) -> str:
        """Delete a return track by its zero-based index."""
        return send("delete_return_track", index=index)

    @mcp.tool()
    def jump_to_cue_point(index: Index) -> str:
        """Jump to cue point."""
        return send("jump_to_cue_point", index=index)

    @mcp.tool()
    def move_device(track_index: Index, device_index: Index, new_index: Index) -> str:
        """Move device to new position."""
        return send(
            "move_device",
            track_index=track_index,
            device_index=device_index,
            new_index=new_index,
        )

    @mcp.tool()
    def set_device_collapsed(
        track_index: Index, device_index: Index, collapsed: bool
    ) -> str:
        """Set device collapsed state."""
        return send(
            "set_device_collapsed",
            track_index=track_index,
            device_index=device_index,
            collapsed=collapsed,
        )

    @mcp.tool()
    def set_cue_volume(volume: Fraction) -> str:
        """Set cue/preview volume (0.0-1.0)."""
        return send("set_cue_volume", volume=volume)

    @mcp.tool()
    def set_clip_fade_in(
        track_index: Index,
        clip_index: Index,
        start: NonNegativeFloat,
        end: NonNegativeFloat,
    ) -> str:
        """Set audio clip fade in."""
        if start > end:
            raise ValueError("Fade start must precede its end")
        return send(
            "set_clip_fade_in",
            track_index=track_index,
            clip_index=clip_index,
            start=start,
            end=end,
        )

    @mcp.tool()
    def set_clip_fade_out(
        track_index: Index,
        clip_index: Index,
        start: NonNegativeFloat,
        end: NonNegativeFloat,
    ) -> str:
        """Set audio clip fade out."""
        if start > end:
            raise ValueError("Fade start must precede its end")
        return send(
            "set_clip_fade_out",
            track_index=track_index,
            clip_index=clip_index,
            start=start,
            end=end,
        )

    @mcp.tool()
    def set_clip_start_time(
        track_index: Index, clip_index: Index, time: NonNegativeFloat
    ) -> str:
        """Set clip start time."""
        return send(
            "set_clip_start_time",
            track_index=track_index,
            clip_index=clip_index,
            time=time,
        )

    @mcp.tool()
    def set_clip_end_time(
        track_index: Index, clip_index: Index, time: NonNegativeFloat
    ) -> str:
        """Set clip end time."""
        return send(
            "set_clip_end_time",
            track_index=track_index,
            clip_index=clip_index,
            time=time,
        )

    @mcp.tool()
    def set_drum_pad_name(
        track_index: Index, device_index: Index, pad_index: Pitch, name: str
    ) -> str:
        """Set drum pad name."""
        return send(
            "set_drum_pad_name",
            track_index=track_index,
            device_index=device_index,
            pad_index=pad_index,
            name=name,
        )

    @mcp.tool()
    def set_track_implicit_arm(track_index: Index, enabled: bool) -> str:
        """Set track implicit arm state."""
        return send("set_track_implicit_arm", track_index=track_index, enabled=enabled)

    @mcp.tool()
    def set_count_in_duration(duration: Literal[0, 1, 2, 4]) -> str:
        """Set count-in duration (0=None, 1=1bar, 2=2bars, 4=4bars)."""
        return send("set_count_in_duration", duration=duration)

    @mcp.tool()
    def quantize_clip(
        track_index: Index,
        clip_index: Index,
        quantize_to: PositiveFloat = 0.25,
        amount: Fraction = 1.0,
    ) -> str:
        """Quantize MIDI notes to a grid in beats (0.25 = sixteenth note), amount from 0 to 1."""
        return send(
            "quantize_clip",
            track_index=track_index,
            clip_index=clip_index,
            quantize_to=quantize_to,
            amount=amount,
        )

    @mcp.tool()
    def set_clip_notes(
        track_index: Index, clip_index: Index, notes: list[MidiNote]
    ) -> str:
        """Replace all MIDI notes. Use start_time and duration in beats. An empty list clears the clip."""
        return send(
            "set_clip_notes",
            track_index=track_index,
            clip_index=clip_index,
            notes=[note.model_dump() for note in notes],
        )

    @mcp.tool()
    def move_clip_notes(
        track_index: Index,
        clip_index: Index,
        time_delta: FiniteFloat = 0,
        pitch_delta: int = 0,
    ) -> str:
        """Shift MIDI notes by beats and semitones."""
        return send(
            "move_clip_notes",
            track_index=track_index,
            clip_index=clip_index,
            time_delta=time_delta,
            pitch_delta=pitch_delta,
        )

    @mcp.tool()
    def scrub_by(delta: FiniteFloat) -> str:
        """Scrub playback position by delta beats."""
        return send("scrub_by", delta=delta)

    @mcp.tool()
    def get_browser_item(uri: Text | None = None, path: Text | None = None) -> str:
        """Look up a browser item by URI or slash-separated path."""
        if not (uri or path):
            raise ValueError("Provide a URI or path")
        return send("get_browser_item", uri=uri, path=path)

    @mcp.tool()
    def get_browser_categories(category_type: Text = "all") -> str:
        """List browser categories, optionally filtered by category type."""
        return send("get_browser_categories", category_type=category_type)

    @mcp.tool()
    def get_browser_items(
        path: Text, item_type: Literal["all", "folder", "device", "loadable"] = "all"
    ) -> str:
        """List items at a slash-separated browser path, filtered by item type."""
        return send("get_browser_items", path=path, item_type=item_type)

    @mcp.tool()
    def get_browser_children(uri: Text) -> str:
        """Get children of browser item by URI."""
        return send("get_browser_children", uri=uri)

    @mcp.tool()
    def load_browser_item_to_return(return_index: Index, item_uri: Text) -> str:
        """Load a browser item onto a return track."""
        return send(
            "load_browser_item_to_return", return_index=return_index, item_uri=item_uri
        )

    @mcp.tool()
    def create_audio_clip(track_index: Index, clip_index: Index, path: Text) -> str:
        """Import an absolute audio file path on the Live machine into an empty audio track slot."""
        return send(
            "create_audio_clip",
            track_index=track_index,
            clip_index=clip_index,
            path=path,
        )
