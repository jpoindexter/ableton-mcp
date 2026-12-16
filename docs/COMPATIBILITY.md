# Live 12 compatibility

These results cover the [v2.1.0 wheel and Remote Script](https://github.com/jpoindexter/ableton-mcp/releases/tag/v2.1.0), tested on December 16, 2026.

| Host | Live version | Release result |
|---|---|---|
| Apple Silicon guest, macOS 15.7.7 (24G720), arm64 | Suite 12.4.17 (2026-11-19_19ef3b958b), stable | Verified v2.1.0 release pair. Stdio discovered 261 tools at 120 BPM. Saved Set XML matched all 48 notes across four bars. After cleanup and restart, a fresh client confirmed the original tempo, four tracks, two returns, Main and empty slots. [Compatibility receipt](https://trello.com/c/5KjOQJZG) |
| Apple M4 Pro, macOS 27.3 (26C5056a), arm64 | Suite 12.4.25b3 (2026-12-03_b5b02fef3c), beta | Verified release pair. Stdio discovered 261 tools and read 120 BPM. Saved Set XML confirmed the 16-beat clip and all 48 notes. Cleanup preserved the original layout. After a Live restart and control-surface selection the client read the Set again. [Release smoke receipt](https://trello.com/c/0gZQjuIs) |
| Apple Silicon guest, macOS 15.7.7 (24G720) | 12.4.25b3 (2026-12-03_b5b02fef3c), beta | Installation only. The v2.1.0 release pair was not exercised on this guest beta. |
| Windows | Live 12 stable | untested — no Windows Live 12 host available |

| Release download | SHA-256 verified locally |
|---|---|
| `ableton_mcp-2.1.0-py3-none-any.whl` | `3c0111406fbf2d7330bf2125570739c991711796b174f7a262972f6ceea99814` |
| `AbletonMCP-Remote-Script-v2.1.0.zip` | `8ea1888bf8ac305b91362200c490bf428c082f44523d7b017c9cc7e0226215c8` |

## Other configurations on the M4 Pro host

| Host | Software tested | Result |
|---|---|---|
| M4 Pro, macOS 27.3 | Live 12.4.25b3 and Max 9.1.5, candidate based on d004287 | Empty-library rehearsal, device load, local Ollama tempo read/edit/restore, rollback, and original Set reopen passed. Existing Mac login and model weights were reused. The ad-hoc app failed Gatekeeper. |
| M4 Pro, macOS 27.3 | Published v2.1.0 wheel with the installed candidate Remote Script | Separate stdio smoke discovered 261 tools, read the Set, wrote and compared 48 notes over four bars, removed its track and verified original tracks and tempo. |

On Live 12.4.25b3, folding an existing group hid both member tracks in Session View; unfolding showed them again. An ordinary track rejected fold, unfold and ungroup. The MCP ungroup call reported unavailable on the group. Selecting the group header and pressing Cmd+Shift+G restored both members to their original level. Track delay reads and writes reported unavailable on both the group and the ordinary track. The view zoom read also reported unavailable. [Group-controls verification](https://trello.com/c/ZvwnnSlG)

The Mac Setup installer targets Apple Silicon. Hardware evidence currently covers M4 Pro.

The v2.1.0 wheel and script serve external MCP clients. The Max device and companion have their own qualification gate. [Release baseline](https://trello.com/c/zSHWzjIH) · [Max qualification](https://trello.com/c/NnJPemIx)

## Historical workflow coverage on Live 12.4.25b3 and Max 9.1.5

**Map revision 2026-12-16.** A stdio client listed 263 tools from local main at `d004287` with its working changes. All 260 named Remote Script commands had MCP names. The MCP name list matched v2.2.0 at `de01c58`. The v2.1.0 wheel listed 261. The v2.2.0 general Max Send route exposed four commands and the device’s ChatGPT route exposed one tempo read. Workflow results below identify the tested operation and route where relevant. [Release inventory](https://trello.com/c/VbCQDEa9) · [Max Send qualification](https://trello.com/c/wGlkPKZr)

The published Live 12.4.5 reference snapshot indexed 588 declarations across 45 classes. This table maps musician workflows on the tested beta. “Unavailable” applies to the specific handler on that build. “Supported and missing” requires a working Live API operation and an absent product path. [Official Live Object Model](https://docs.cycling74.com/apiref/lom/) · [Member-by-member snapshot](https://trello.com/c/VbCQDEa9)

| Musician workflow | Coverage | Observation and evidence |
|---|---|---|
| Song · Read and change tempo | Implemented and tested | Live stdio returned 120 BPM. The REST rehearsal recorded 120 → 123 → 120. [Evidence](https://trello.com/c/geFRM92c) |
| Track · Fold and unfold an existing group | Implemented and tested | Both states were read back. An ordinary track rejected folding. [Evidence](https://trello.com/c/ZvwnnSlG) |
| Track · Ungroup tracks or adjust track delay through the tested handlers | Unavailable on the tested Live version | Ungroup reported unsupported. Delay was unavailable on both an ordinary track and a group. [Evidence](https://trello.com/c/ZvwnnSlG) |
| Track · Switch audio output | Implemented and tested | Main → Sends Only → Main. An invalid route preserved the neighboring track. [Evidence](https://trello.com/c/qLyvlGTa) |
| ClipSlot · Create a four-bar Session MIDI clip | Implemented and tested | The release smoke run independently checked 48 notes in the saved Set and removed the test track. [Evidence](https://trello.com/c/0gZQjuIs) |
| ClipSlot · Import a local audio file into an audio slot | Implemented and tested | Local import created the eight-beat audio clip Silent rehearsal. [Evidence](https://trello.com/c/VbCQDEa9) |
| ClipSlot · Remove or restore an empty slot’s stop button | Supported and missing | Max read target and neighbor as [1,1] → [0,1] → [1,1]. No corresponding MCP or dispatcher operation. Scene playback is a follow-up check. [Evidence](https://trello.com/c/TCvyMtw1) |
| Clip and notes · Shift an entire expressive MIDI clip | Implemented and tested | Two notes moved half a beat and returned. Independent Max reads preserved IDs, duration, pitch, velocity, mute, probability, velocity deviation and release velocity. [Evidence](https://trello.com/c/VbCQDEa9) |
| Clip warping · Change warp mode and inspect markers | Implemented and tested | Beats → Tones → Beats. The neighboring clip and marker lists stayed intact. [Evidence](https://trello.com/c/qLyvlGTa) |
| Clip warping · Insert a warp marker through the current handler | Unavailable on the tested Live version | Live’s Clip object lacked insert_warp_marker. Three existing markers survived the attempt. [Evidence](https://trello.com/c/VbCQDEa9) |
| Device and racks · Edit a rack macro | Implemented and tested | Macro 1 moved from 0 to 37 and back. The other 15 stayed at baseline. [Evidence](https://trello.com/c/qLyvlGTa) |
| Device · Load and reopen VST and VST3 effects | Implemented and tested | FabFilter Micro (VST) and Surge XT Effects (VST3) reopened with the expected default preset and edited parameter. [Evidence](https://trello.com/c/fUaYOUgP) |
| Device · Load AU via the browser or recall an alternate third-party host preset | Implemented and untested | The loading and preset paths exist. AU was hidden by this Live configuration. Both tested plug-ins offered only one host preset. [Evidence](https://trello.com/c/fUaYOUgP) |
| Browser · Choose and apply a native preset by browsing a device’s children | Implemented and tested | Utility exposed Bass Mono.adv and Mono.adv. Choosing Mono.adv changed Mono from 0 to 1. Broader preset search has an existing owner. [Evidence](https://trello.com/c/VbCQDEa9) |
| Automation · Write and clear Session clip pan automation | Implemented and tested | Saved Set showed +0.25 at beat 0 and −0.50 at beat 2. Volume and the adjacent clip stayed clear. Removing the envelope restored baseline. [Evidence](https://trello.com/c/qLyvlGTa) |
| Views · Inspect device collapse state | Implemented and tested | The REST read for Utility returned active and expanded. [Evidence](https://trello.com/c/VbCQDEa9) |
| Views · Read view zoom through the current handler | Unavailable on the tested Live version | get_view_zoom returned a tool error on this build. [Evidence](https://trello.com/c/fwPobyl9) |
| Arrangement · Create and remove a locator at the stopped transport | Implemented and tested | Adding and deleting the beat-0 locator preserved the beat-16 locator. Seeking to beat 8 had failed in an earlier run. [Evidence](https://trello.com/c/qLyvlGTa) |
| Arrangement · Place a Session clip at a specified Arrangement beat | Supported and missing | A direct Track API probe placed an eight-bar clip at beats 16–48 with matching note metadata. Placement has no product command. [Evidence](https://trello.com/c/t0bF6f72) |

Related follow-ups cover [expressive note editing](https://trello.com/c/b35NO99Y) and [preset search](https://trello.com/c/uUGwOpNs). The stop-button check used the documented [ClipSlot property](https://docs.cycling74.com/apiref/lom/clipslot/#has_stop_button). The placement probe used the [Track API](https://docs.cycling74.com/apiref/lom/track/#duplicate_clip_to_arrangement).

**Local candidate follow-up, 2026-12-16.** Empty Session slot stop buttons are now implemented and tested on Live 12.4.25b3. The same scene kept a source clip playing with the button removed and stopped it with the button restored. A second track confirmed both launches. The neighboring button stayed enabled through successful and rejected requests. The versioned snapshot above predates this local change. [Verification receipt](https://trello.com/c/TCvyMtw1)

**Local candidate follow-up, 2026-12-16.** Through packaged stdio MCP, `place_session_clip` copied an eight-bar Session MIDI clip to beats 16–48 on its own track. Max independently read the source, copy, notes and neighboring track. Exact and partial overlap, empty slot, stale source and wrong Set all returned tool errors with one copy still present. [Placement verification](https://trello.com/c/t0bF6f72)

Preset name searches in this checkout also traverse device preset children. [Preset discovery receipt](https://trello.com/c/uUGwOpNs)
