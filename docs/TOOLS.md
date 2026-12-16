# AbletonMCP Tool Reference

The [full index](#all-mcp-tools) lists the 265 tools registered by this checkout. The sections below give examples for common operations. Use the connected server's `tools/list` for types, defaults and constraints.

Tracks, scenes, slots and devices use zero-based indices. A clip index identifies a Session View slot on the chosen track. Use `get_all_track_names` and `get_clip_info` to check your target before editing. A registered command may require a particular Live version, device or clip type. Create groups manually in Live with Cmd+G or Ctrl+G.

## Table of Contents

- [Transport & Session](#transport--session)
- [Track Management](#track-management)
- [Clip Operations](#clip-operations)
- [Note Editing](#note-editing)
- [Scene Management](#scene-management)
- [Device Control](#device-control)
- [Return/Send Tracks](#returnsend-tracks)
- [Browser Navigation](#browser-navigation)
- [View Control](#view-control)
- [Recording](#recording)
- [Arrangement View](#arrangement-view)
- [I/O Routing](#io-routing)
- [Performance & Session Info](#performance--session-info)
- [AI Music Helpers](#ai-music-helpers)

---

## Transport & Session

### get_session_info

Call without arguments. Use `get_all_track_names` for the separate track and return lists.

```json
{
  "tempo": 120.0,
  "scene_count": 8,
  "is_playing": false,
  "signature_numerator": 4,
  "signature_denominator": 4,
  "track_count": 4,
  "return_track_count": 2,
  "master_track": {"name": "Main", "volume": 0.85, "panning": 0.0}
}
```

---

### set_tempo

Set the session tempo in BPM.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| tempo | float | Yes | Tempo in BPM (20-999) |

**Example:**
```json
{"tempo": 128}
```

---

### start_playback

Start playback from the current position.

**Parameters:** None

---

### stop_playback

Stop playback.

**Parameters:** None

---

### undo

Undo the last action.

**Parameters:** None

---

### redo

Redo the last undone action.

**Parameters:** None

---

### get_metronome_state

Get the current metronome on/off state.

**Parameters:** None

**Returns:**
```json
{"enabled": true}
```

---

### set_metronome

Enable or disable the metronome.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| enabled | boolean | Yes | True to enable, false to disable |

---

## Track Management

### get_track_info

Get detailed information about a specific track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track (0-based) |

**Returns:**
```json
{
  "index": 0,
  "name": "Drums",
  "type": "midi",
  "color": 15,
  "mute": false,
  "solo": false,
  "arm": false,
  "volume": 0.85,
  "pan": 0.0,
  "devices": [
    {"index": 0, "name": "Drum Rack", "type": "instrument"}
  ],
  "clip_slots": 8
}
```

---

### create_midi_track

Create a new MIDI track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| index | integer | No | Position to insert (-1 for end, default) |

**Example:**
```json
{"index": -1}
```

---

### create_audio_track

Create a new audio track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| index | integer | No | Position to insert (-1 for end, default) |

---

### delete_track

Delete a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track to delete |

---

### duplicate_track

Duplicate a track with all its clips and devices.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track to duplicate |

---

### set_track_name

Set the name of a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| name | string | Yes | New name for the track |

---

### set_track_color

Set the color of a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| color | integer | Yes | Color index (0-69) |

**Color Reference:** Ableton uses 70 colors indexed 0-69. Common colors:
- 0-13: Reds/Oranges
- 14-27: Yellows/Greens
- 28-41: Cyans/Blues
- 42-55: Purples/Pinks
- 56-69: Grays/Browns

---

### set_track_mute

Mute or unmute a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| mute | boolean | Yes | True to mute, false to unmute |

---

### set_track_solo

Solo or unsolo a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| solo | boolean | Yes | True to solo, false to unsolo |

---

### set_track_arm

Arm or disarm a track for recording.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| arm | boolean | Yes | True to arm, false to disarm |

---

## Clip Operations

### get_clip_info

Check whether a slot is occupied. An empty slot returns `{"track_index": 0, "clip_index": 0, "has_clip": false}` for the first slot on the first track. Occupied slots include clip type, playback state and loop markers.

```json
{"track_index": 0, "clip_index": 0}
```

### create_audio_clip

Import a file into an empty slot on an audio track. Use an absolute path on the computer running Live. An occupied slot is rejected. Read back the source path with `get_audio_clip_file_path`.

```json
{"track_index": 3, "clip_index": 7, "path": "/Users/me/Music/take.wav"}
```

### create_clip

Create a new MIDI clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip slot |
| length | float | No | Length in beats (default 4.0) |

**Example:**
```json
{"track_index": 0, "clip_index": 0, "length": 8.0}
```

---

### delete_clip

Delete a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip slot |

---

### duplicate_clip

Duplicate a clip to the next empty slot on the track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the source clip |

---

### place_session_clip

Read the Set target with `get_chat_context` and the MIDI clip’s `source_ref` with `get_clip_info`. Pass both with the zero-based track and Session slot indices and a nonnegative `start_beat`. Live copies the clip onto the same track and returns its Arrangement start and end beats. An occupied destination, empty slot, or changed Set or source returns a tool error.

---

### set_clip_slot_stop_button

Choose what happens to a playing clip when you launch a scene containing an empty slot on its track. Pass zero-based `track_index` and `clip_index`. Set `has_stop_button` to `false` to keep playing or `true` to stop. The response includes both indices and the value read back from Live. An occupied slot returns a tool error.

---

### fire_clip

Trigger a clip to start playing.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |

---

### stop_clip

Stop a playing clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |

---

### set_clip_name

Set the name of a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| name | string | Yes | New name for the clip |

---

### set_clip_color

Set the color of a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| color | integer | Yes | Color index (0-69) |

---

### set_clip_loop

Configure clip loop settings.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| loop_start | float | No | Loop start in beats |
| loop_end | float | No | Loop end in beats |
| looping | boolean | No | Enable/disable looping |

---

## Note Editing

### get_clip_notes

Get all notes from a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |

**Returns:**
```json
{
  "notes": [
    {"pitch": 60, "start_time": 0.0, "duration": 0.5, "velocity": 100, "mute": false},
    {"pitch": 64, "start_time": 0.5, "duration": 0.5, "velocity": 90, "mute": false}
  ]
}
```

---

### add_notes_to_clip

Add MIDI notes to a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| notes | array | Yes | Array of note objects |

**Note Object:**
| Property | Type | Required | Description |
|----------|------|----------|-------------|
| pitch | integer | Yes | MIDI pitch (0-127, 60=C4) |
| start_time | float | Yes | Start time in beats |
| duration | float | Yes | Duration in beats |
| velocity | integer | No | Velocity (1-127, default 100) |

**Example:**
```json
{
  "track_index": 0,
  "clip_index": 0,
  "notes": [
    {"pitch": 60, "start_time": 0.0, "duration": 0.5, "velocity": 100},
    {"pitch": 64, "start_time": 0.5, "duration": 0.5, "velocity": 90},
    {"pitch": 67, "start_time": 1.0, "duration": 0.5, "velocity": 95}
  ]
}
```

**MIDI Note Reference:**
- C4 = 60 (Middle C)
- Each semitone = +1
- Each octave = +12

---

### remove_notes

Remove specific notes from a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| from_time | float | No | First beat (default 0) |
| time_span | float | No | Duration in beats (default 4) |
| from_pitch | integer | No | First pitch (default 0) |
| pitch_span | integer | No | Pitch count (default 128) |

---

### set_clip_notes

Replace all notes in a MIDI clip. Use pitches 0–127, velocities 1–127, nonnegative start times and positive durations in beats. An empty list clears the clip.

```json
{"track_index": 1, "clip_index": 7, "notes": [{"pitch": 61, "start_time": 0.36, "duration": 0.5, "velocity": 95}]}
```

### remove_all_notes

Remove all notes from a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |

---

### transpose_notes

Transpose all notes in a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| semitones | integer | Yes | Semitones to transpose (+/-) |

**Example:**
```json
{"track_index": 0, "clip_index": 0, "semitones": 5}
```

---

## Scene Management

### get_all_scenes

Get information about all scenes.

**Parameters:** None

**Returns:**
```json
{
  "scenes": [
    {"index": 0, "name": "Intro", "color": 10},
    {"index": 1, "color": 15},
    {"index": 2, "name": "Chorus", "color": 20}
  ]
}
```

---

### create_scene

Create a new scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| index | integer | No | Position to insert (-1 for end) |

---

### delete_scene

Delete a scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene to delete |

---

### fire_scene

Trigger an entire scene (all clips in that row).

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene |

---

### stop_scene

Stop a scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene |

---

### set_scene_name

Set the name of a scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene |
| name | string | Yes | New name for the scene |

---

### set_scene_color

Set the color of a scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene |
| color | integer | Yes | Color index (0-69) |

---

### duplicate_scene

Duplicate a scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene to duplicate |

---

## Device Control

### get_device_parameters

Get all parameters for a device.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| device_index | integer | Yes | Index of the device |

**Returns:**
```json
{
  "name": "Reverb",
  "type": "audio_effect",
  "enabled": true,
  "parameters": [
    {"index": 0, "name": "Decay Time", "value": 0.5, "min": 0.0, "max": 1.0},
    {"index": 1, "name": "Room Size", "value": 0.7, "min": 0.0, "max": 1.0}
  ]
}
```

---

### set_device_parameter

Set a parameter value on a device.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| device_index | integer | Yes | Index of the device |
| parameter_index | integer | Yes | Index of the parameter |
| value | float | Yes | New value (0.0-1.0 normalized) |

---

### toggle_device

Enable or disable a device.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| device_index | integer | Yes | Index of the device |

---

### delete_device

Remove a device from a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| device_index | integer | Yes | Index of the device |

---

### load_instrument_or_effect

Load an instrument or effect from the browser.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| uri | string | Yes | Browser item URI |

---

## Return/Send Tracks

### get_return_tracks

Get information about all return tracks.

**Parameters:** None

**Returns:**
```json
{
  "return_tracks": [
    {"index": 0, "name": "A-Reverb", "volume": 0.85, "pan": 0.0},
    {"index": 1, "name": "B-Delay", "volume": 0.75, "pan": 0.0}
  ]
}
```

---

### get_return_track_info

Get detailed information about a return track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| return_index | integer | Yes | Index of the return track |

---

### set_send_level

Set the send level from a track to a return track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the source track |
| send_index | integer | Yes | Index of the send (0=A, 1=B, etc.) |
| level | float | Yes | Send level (0.0-1.0) |

---

### set_return_volume

Set the volume of a return track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| return_index | integer | Yes | Index of the return track |
| volume | float | Yes | Volume level (0.0-1.0) |

---

### set_return_pan

Set the panning of a return track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| return_index | integer | Yes | Index of the return track |
| pan | float | Yes | Pan position (-1.0 to 1.0, 0=center) |

---

## Browser Navigation

### get_browser_tree

Use `category_type` (default `all`) to filter the tree. Call `get_browser_categories` to discover categories. Available plug-in folders depend on Live's settings and installed plug-ins.

### get_browser_items

List a slash-separated browser path. Filter `item_type` by `folder`, `device`, `loadable` or `all`.

```json
{"path": "plugins", "item_type": "folder"}
```

### load_browser_item

Pass `track_index` and the exact `item_uri` of a loadable item. The separate `load_instrument_or_effect` command calls its URI argument `uri`.

---

## View Control

### get_current_view

Get the currently active view.

**Parameters:** None

**Returns:**
```json
{"view": "Session"}
```

Possible values: "Session", "Arrangement", "Detail"

---

### focus_view

Switch to a specific view.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| view_name | string | Yes | View name: "Session", "Arrangement", or "Detail" |

---

### select_track

Select a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track to select |

---

### select_scene

Select a scene.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| scene_index | integer | Yes | Index of the scene to select |

---

### select_clip

Select a clip.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |

---

## Recording

### start_recording

Begin recording.

**Parameters:** None

---

### stop_recording

Stop recording.

**Parameters:** None

---

### toggle_session_record

Toggle session record mode.

**Parameters:** None

---

### toggle_arrangement_record

Toggle arrangement record mode.

**Parameters:** None

---

### set_overdub

Enable or disable MIDI overdub.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| enabled | boolean | Yes | True to enable, false to disable |

---

### capture_midi

Capture recently played MIDI notes into a new clip.

**Parameters:** None

---

## Arrangement View

### get_arrangement_length

Get the total arrangement time.

**Parameters:** None

**Returns:**
```json
{"length": 128.0, "length_bars": 32}
```

---

### set_arrangement_loop

Set the arrangement loop region.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| start | float | Yes | Loop start in beats |
| end | float | Yes | Loop end in beats |
| enabled | boolean | No | Enable looping (default true) |

---

### jump_to_time

Seek to a specific time in the arrangement.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| time | float | Yes | Time in beats |

---

### get_locators

Get all arrangement locators/markers.

**Parameters:** None

**Returns:**
```json
{
  "locators": [
    {"index": 0, "time": 0.0, "name": "Intro"},
    {"index": 1, "time": 32.0, "name": "Verse 1"},
    {"index": 2, "time": 64.0, "name": "Chorus"}
  ]
}
```

---

### create_locator

Create an arrangement locator/marker.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| time | float | Yes | Time position in beats |
| name | string | No | Name for the locator |

---

### delete_locator

Delete an arrangement locator.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| locator_index | integer | Yes | Index of the locator to delete |

---

## I/O Routing

### get_track_input_routing

Get track input configuration.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |

---

### get_track_output_routing

Get track output configuration.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |

---

### get_available_inputs

List available input options for a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |

---

### get_available_outputs

List available output options for a track.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |

---

### set_track_input_routing

Set track input.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| routing_type | string | Yes | Input type |
| routing_channel | string | No | Input channel |

---

### set_track_output_routing

Set track output.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| routing_type | string | Yes | Output type |
| routing_channel | string | No | Output channel |

---

## Performance & Session Info

### get_cpu_load

Get current CPU usage.

**Parameters:** None

**Returns:**
```json
{"cpu_load": 25.5}
```

---

### get_session_path

Get current project file path.

**Parameters:** None

**Returns:**
```json
{"path": "/Users/me/Music/Projects/MySong.als"}
```

---

### is_session_modified

Check for unsaved changes.

**Parameters:** None

**Returns:**
```json
{"modified": true}
```

---

## AI Music Helpers

### get_scale_notes

Get MIDI note numbers for a scale.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| root | integer | Yes | MIDI note number (60 is middle C) |
| scale_type | string | No | Scale name (default major) |

**Available Scales:**
- `major` - Major scale (Ionian)
- `minor` - Natural minor (Aeolian)
- `dorian` - Dorian mode
- `phrygian` - Phrygian mode
- `lydian` - Lydian mode
- `mixolydian` - Mixolydian mode
- `chromatic` - Chromatic scale
- `locrian` - Locrian mode
- `harmonic_minor` - Harmonic minor
- `melodic_minor` - Melodic minor
- `pentatonic_major` - Major pentatonic
- `pentatonic_minor` - Minor pentatonic
- `blues` - Blues scale

**Returns:**
```json
{
  "root": 60,
  "root_name": "C",
  "scale_type": "minor",
  "intervals": [0, 2, 3, 5, 7, 8, 10],
  "notes": [0, 2, 3, 5, 7, 8, 10],
  "note_names": ["C", "D", "D#", "F", "G", "G#", "A#"],
  "midi_notes_octave": [60, 62, 63, 65, 67, 68, 70]
}
```

---

### quantize_clip_notes

Quantize notes in a clip to a grid.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| grid | float | No | Grid size in beats (default 0.25) |

**Grid Size Reference:**
- 0.125 = 32nd note
- 0.25 = 16th note
- 0.5 = 8th note
- 1.0 = Quarter note
- 2.0 = Half note

---

### humanize_clip_timing

Add human-like timing variations to notes.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| amount | float | No | Variation amount in beats (e.g., 0.02) |

---

### humanize_clip_velocity

Add human-like velocity variations to notes.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| track_index | integer | Yes | Index of the track |
| clip_index | integer | Yes | Index of the clip |
| amount | float | No | Relative velocity variation (0.1 for ±10%) |

---

### generate_drum_pattern

Generate drums directly in a MIDI slot. Styles include `basic`, `house`, `hiphop`, `dnb` and `random`. Both pattern generators create a clip if the slot is empty and replace notes if it is occupied.

```json
{"track_index": 0, "clip_index": 0, "style": "house", "length": 4}
```

### generate_bassline

Use a MIDI root and length in beats. Supported scales include `major`, `minor`, `dorian`, `phrygian`, `pentatonic_minor` and `blues`.

```json
{"track_index": 1, "clip_index": 0, "root": 36, "scale_type": "minor", "length": 8}
```

## Quick Reference

- **Create a beat** — Find an empty MIDI slot on a track with a drum kit, call `generate_drum_pattern` once, then use `fire_clip` on that slot.
- **Arrange scenes** — Use `create_scene` followed by `set_scene_name`. Create clips in the corresponding slots and launch with `fire_scene`.
- **Add an effect** — Look up a loadable effect URI, call `load_instrument_or_effect`, inspect `get_device_parameters` and set a value within its range with `set_device_parameter`.

## All MCP tools

Arguments marked `?` are optional in the published schema. Some calls need a combination of arguments, such as a path or URI for `get_browser_item`.

```text
add_notes_to_clip(track_index, clip_index, notes)
add_warp_marker(track_index, clip_index, beat_time, sample_time?)
apply_chat_mute(target, track, mute)
apply_groove(track_index, clip_index, groove_index)
browse_path(path)
capture_midi()
clear_clip_automation(track_index, clip_index, parameter_name)
commit_groove(track_index, clip_index)
continue_playing()
create_audio_clip(track_index, clip_index, path)
create_audio_track(index?)
create_clip(track_index, clip_index, length?)
create_group_track(track_indices, name?)
create_locator(time, name?)
create_midi_track(index?)
create_return_track()
create_scene(index?)
delete_clip(track_index, clip_index)
delete_device(track_index, device_index)
delete_locator(locator_index)
delete_return_track(index)
delete_scene(scene_index)
delete_track(track_index)
delete_warp_marker(track_index, clip_index, beat_time)
deselect_all_notes(track_index, clip_index)
duplicate_clip(track_index, clip_index)
duplicate_clip_loop(track_index, clip_index)
duplicate_scene(scene_index)
duplicate_track(track_index)
fire_clip(track_index, clip_index)
fire_scene(scene_index)
flatten_track(track_index)
focus_view(view_name)
fold_track(track_index)
freeze_track(track_index)
generate_bassline(track_index, clip_index, root?, scale_type?, length?)
generate_drum_pattern(track_index, clip_index, style?, length?)
get_all_scenes()
get_all_track_names()
get_arrangement_length()
get_arrangement_overdub()
get_audio_clip_file_path(track_index, clip_index)
get_available_inputs(track_index)
get_available_outputs(track_index)
get_back_to_arrangement()
get_browser_categories(category_type?)
get_browser_children(uri)
get_browser_item(uri?, path?)
get_browser_items(path, item_type?)
get_browser_items_at_path(path)
get_browser_tree(category_type?)
get_can_capture_midi()
get_chat_context()
get_clip_automation(track_index, clip_index, parameter_name)
get_clip_color(track_index, clip_index)
get_clip_end_time(track_index, clip_index)
get_clip_fades(track_index, clip_index)
get_clip_follow_action(track_index, clip_index)
get_clip_gain(track_index, clip_index)
get_clip_has_envelopes(track_index, clip_index)
get_clip_info(track_index, clip_index)
get_clip_is_playing(track_index, clip_index)
get_clip_launch_mode(track_index, clip_index)
get_clip_launch_quantization(track_index, clip_index)
get_clip_loop(track_index, clip_index)
get_clip_notes(track_index, clip_index)
get_clip_pitch(track_index, clip_index)
get_clip_playing_position(track_index, clip_index)
get_clip_ram_mode(track_index, clip_index)
get_clip_start_end_markers(track_index, clip_index)
get_clip_start_time(track_index, clip_index)
get_clip_trigger_quantization()
get_clip_velocity_amount(track_index, clip_index)
get_clip_warp_info(track_index, clip_index)
get_count_in_duration()
get_cpu_load()
get_crossfader()
get_cue_volume()
get_current_song_time()
get_current_view()
get_detail_clip()
get_device_by_name(track_index, device_name)
get_device_parameters(track_index, device_index)
get_device_view_state(track_index, device_index)
get_draw_mode()
get_drum_pad_info(track_index, device_index, pad_index)
get_drum_rack_pads(track_index, device_index)
get_exclusive_arm()
get_exclusive_solo()
get_follow_mode()
get_grid_quantization()
get_groove_amount()
get_groove_pool()
get_highlighted_clip_slot()
get_locators()
get_master_info()
get_master_output_meter()
get_metronome_state()
get_midi_recording_quantization()
get_notes_in_range(track_index, clip_index, start_time?, end_time?, pitch_start?, pitch_end?)
get_playback_position()
get_punch_settings()
get_rack_chains(track_index, device_index)
get_rack_macros(track_index, device_index)
get_record_mode()
get_return_track_info(return_index)
get_return_tracks()
get_scale_notes(root, scale_type?)
get_scene_color(scene_index)
get_selected_device()
get_selected_scene()
get_selected_track()
get_send_level(track_index, send_index)
get_send_pre_post(track_index, send_index)
get_session_automation_record()
get_session_info()
get_session_path()
get_signature()
get_simpler_parameters(track_index, device_index)
get_simpler_sample_info(track_index, device_index)
get_song_length()
get_song_root_note()
get_song_scale()
get_swing_amount()
get_track_available_input_types(track_index)
get_track_available_output_types(track_index)
get_track_capabilities(track_index)
get_track_color(track_index)
get_track_crossfade_assign(track_index)
get_track_delay(track_index)
get_track_fired_slot_index(track_index)
get_track_implicit_arm(track_index)
get_track_info(track_index)
get_track_input_routing(track_index)
get_track_is_foldable(track_index)
get_track_is_grouped(track_index)
get_track_monitoring(track_index)
get_track_output_meter(track_index)
get_track_output_routing(track_index)
get_track_playing_slot_index(track_index)
get_view_zoom()
get_warp_markers(track_index, clip_index)
health_check()
humanize_clip_timing(track_index, clip_index, amount?)
humanize_clip_velocity(track_index, clip_index, amount?)
is_session_modified()
jump_to_cue_point(index)
jump_to_next_cue()
jump_to_prev_cue()
jump_to_time(time)
load_browser_item(track_index, item_uri)
load_browser_item_to_return(return_index, item_uri)
load_device_preset(track_index, device_index, preset_uri)
load_drum_kit(track_index, rack_uri, kit_path)
load_instrument_or_effect(track_index, uri)
load_item_to_return(return_index, uri)
load_item_to_track(track_index, uri)
move_clip_notes(track_index, clip_index, time_delta?, pitch_delta?)
move_device(track_index, device_index, new_index)
move_device_left(track_index, device_index)
move_device_right(track_index, device_index)
place_session_clip(target, track_index, clip_index, source_ref, start_beat)
quantize_clip(track_index, clip_index, quantize_to?, amount?)
quantize_clip_notes(track_index, clip_index, grid?)
re_enable_automation()
redo()
remove_all_notes(track_index, clip_index)
remove_notes(track_index, clip_index, from_time?, time_span?, from_pitch?, pitch_span?)
scrub_by(delta)
search_browser(query, category?)
select_clip(track_index, clip_index)
select_device(track_index, device_index)
select_rack_chain(track_index, device_index, chain_index)
select_scene(scene_index)
select_track(track_index)
set_arrangement_loop(start, end, enabled?)
set_arrangement_overdub(enabled)
set_clip_automation(track_index, clip_index, parameter_name, envelope_data)
set_clip_color(track_index, clip_index, color)
set_clip_end_marker(track_index, clip_index, position)
set_clip_end_time(track_index, clip_index, time)
set_clip_fade_in(track_index, clip_index, start, end)
set_clip_fade_out(track_index, clip_index, start, end)
set_clip_follow_action(track_index, clip_index, action_a?, action_b?, chance?, time?)
set_clip_gain(track_index, clip_index, gain)
set_clip_launch_mode(track_index, clip_index, mode)
set_clip_launch_quantization(track_index, clip_index, quantization)
set_clip_loop(track_index, clip_index, loop_start?, loop_end?, looping?)
set_clip_name(track_index, clip_index, name)
set_clip_notes(track_index, clip_index, notes)
set_clip_pitch(track_index, clip_index, pitch)
set_clip_ram_mode(track_index, clip_index, enabled)
set_clip_slot_stop_button(track_index, clip_index, has_stop_button)
set_clip_start_marker(track_index, clip_index, position)
set_clip_start_time(track_index, clip_index, time)
set_clip_trigger_quantization(quantization)
set_clip_velocity_amount(track_index, clip_index, amount)
set_clip_warp_mode(track_index, clip_index, warp_mode)
set_count_in_duration(duration)
set_crossfader(value)
set_cue_volume(volume)
set_current_song_time(time)
set_detail_clip(track_index, clip_index)
set_device_collapsed(track_index, device_index, collapsed)
set_device_parameter(track_index, device_index, parameter_index, value)
set_draw_mode(enabled)
set_drum_pad_name(track_index, device_index, pad_index, name)
set_drum_rack_pad_mute(track_index, device_index, note, mute)
set_drum_rack_pad_solo(track_index, device_index, note, solo)
set_exclusive_arm(enabled)
set_exclusive_solo(enabled)
set_follow_mode(enabled)
set_grid_quantization(quantization, triplet?)
set_groove_amount(amount)
set_master_pan(pan)
set_master_volume(volume)
set_metronome(enabled)
set_midi_recording_quantization(quantization)
set_overdub(enabled)
set_punch_in(enabled)
set_punch_out(enabled)
set_rack_macro(track_index, device_index, macro_index, value)
set_return_pan(return_index, pan)
set_return_volume(return_index, volume)
set_scene_color(scene_index, color)
set_scene_name(scene_index, name)
set_send_level(track_index, send_index, level)
set_session_automation_record(enabled)
set_signature(numerator, denominator)
set_song_root_note(root_note)
set_swing_amount(amount)
set_tempo(tempo)
set_track_arm(track_index, arm)
set_track_color(track_index, color)
set_track_crossfade_assign(track_index, assign)
set_track_delay(track_index, delay_ms)
set_track_implicit_arm(track_index, enabled)
set_track_input_routing(track_index, routing_type, routing_channel?)
set_track_monitoring(track_index, monitoring)
set_track_mute(track_index, mute)
set_track_name(track_index, name)
set_track_output_routing(track_index, routing_type, routing_channel?)
set_track_pan(track_index, pan)
set_track_solo(track_index, solo)
set_track_volume(track_index, volume)
solo_exclusive(track_index)
start_playback()
start_recording()
stop_all_clips()
stop_clip(track_index, clip_index)
stop_playback()
stop_recording()
stop_scene(scene_index)
tap_tempo()
toggle_arrangement_record()
toggle_device(track_index, device_index)
toggle_session_record()
transpose_notes(track_index, clip_index, semitones)
trigger_back_to_arrangement()
unarm_all()
undo()
unfold_track(track_index)
ungroup_tracks(group_track_index)
unmute_all()
unsolo_all()
```
