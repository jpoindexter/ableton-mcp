# AbletonMCP - Ableton Live Model Context Protocol Integration

AbletonMCP connects Codex, Claude Desktop and other MCP clients to Ableton Live.

**263 registered MCP tools** cover 260 Remote Script commands plus three shortcuts for loading items and drum kits. See the [tool index](docs/TOOLS.md#all-mcp-tools) for exact arguments.

Version 2.1.0 adds local audio import, plug-in browsing, and 133 MCP tools for working with clips, tracks, automation, routing, and more. See the [changelog](CHANGELOG.md#210---2026-12-15) for upgrade notes.

Availability depends on Live, the selected object and installed content. For example, Live 12.4.25b3 did not expose track delay or view zoom in testing. To create a group, select the tracks in Live and press Cmd+G on macOS or Ctrl+G on Windows. The `create_group_track` tool returns these instructions.

## Three Ways to Use AbletonMCP

| Method | Best For | Requirements |
|--------|----------|-------------|
| **MCP Server** | Direct control from an assistant | Codex, Claude Desktop, Cursor or another MCP client |
| **REST API** (Ollama / OpenAI / Any LLM) | Any LLM, custom apps | Python, FastAPI |
| **Max for Live Device** | In-Ableton AI chat | Ableton Suite / M4L |

## Features

### Transport & Session
- Play, stop, record, overdub, capture MIDI, tap tempo, continue playing
- Tempo, time signature, metronome, count-in, swing, groove
- Arrangement loop, locators, jump to time, scrub

### Track Control
- Create MIDI, audio and return tracks, duplicate tracks and manage existing groups
- Volume, pan, mute, solo, arm, color, monitoring, delay
- Freeze/flatten, fold/unfold groups, implicit arm
- Input/output routing, crossfade assign
- Multi-track operations: solo exclusive, unsolo all, unmute all, unarm all

### Clip Operations
- Create, delete, duplicate, fire and stop clips
- Import local audio files into empty Session View slots
- Loop settings, start/end markers, gain, pitch, color
- Warp modes, warp markers, RAM mode
- Launch modes, launch quantization, follow actions
- Clip fades (in/out), trigger quantization
- Playing position, velocity amount

### MIDI Editing
- Add/remove/transpose notes, get notes in range
- Move notes (time + pitch shift), replace all notes
- Quantize, deselect all, duplicate loop
- Select all notes, set clip notes

### Devices & Effects
- Load instruments/effects from browser, toggle on/off, delete
- Get/set any device parameter, device presets
- Move devices (left/right/to position), collapse/expand
- Rack chains, rack macros, drum rack pads (mute/solo/name)
- Simpler/Sampler sample info and parameters

### Scene Management
- Create/delete/duplicate/fire/stop scenes, color, name

### Automation
- Clip automation envelopes (get/set/clear)
- Session automation record, arrangement overdub
- Re-enable automation

### Browser
- Browse and search Live content, including the installed plug-in folders, and load by URI
- Browse by path, get children, categories

### View & Selection
- Focus view (Session/Arrangement/Detail)
- Select track/scene/clip/device
- Detail clip, highlighted clip slot
- Draw mode, follow mode, grid quantization, zoom

### Recording
- Arm, record, overdub, capture MIDI
- Session/arrangement record modes
- MIDI recording quantization

### Mixing
- Track/master output metering (L/R)
- Send levels, pre/post send
- Return track volume/pan
- Master volume/pan, cue volume
- Crossfader position

### Song Properties
- Root note, scale, signature
- Groove amount, exclusive arm/solo
- Punch in/out, back to arrangement
- Record mode, can capture MIDI

### AI Music Helpers
- Scale reference (12+ scale types)
- Drum pattern generation (basic, house, hiphop, dnb, random)
- Bassline generation by MIDI root, scale and length
- Quantize/humanize timing and velocity

## Installation

### Mac setup for Codex (local preview)

Open **AbletonMCP Setup** from the extracted `AbletonMCP-Setup-macOS-arm64.zip`. The app includes the tempo bridge and Remote Script. It targets M1 and later on macOS 13 or later. Install Live and a current Codex client that supports ChatGPT sign-in and local MCP servers.

1. Choose your Live User Library if you moved it, then click **Install connection**. Setup keeps an identical Remote Script and registers a separate tempo-only Codex tool.
2. On first installation, restart Live, open a Set, and select **AbletonMCP** under Settings → Link, Tempo & MIDI → Control Surface. Set Input and Output to **None**, then click **Refresh** in setup.
3. Choose **Sign in with ChatGPT** if prompted. Once Live is connected and the tool is registered, click **What’s my tempo?**. Each click uses your Codex subscription and requires a fresh tempo tool result. **Refresh** checks locally without a model call.

In the companion’s **Chat** tab, **Set chat** follows the open Set and **Global chat** spans Sets. Messages are stored locally. Try `tracks`, `tempo`, or `mute 3-Audio`. Other text is saved as a note. Review the track and Set shown, then click **Apply edit**. Changing Sets or losing the connection cancels a preview. The **Setup** tab retains the separate read-only Codex connection.

For direct subscription chat in Max, move **AbletonMCP Setup.app** to Applications, load the matching device, and click **ChatGPT plan…**. Select an eligible model and return to Live to send. The account connection and model catalog belong to the companion. [Max device instructions](AbletonMCP_M4L/README.md#with-a-chatgpt-subscription-on-mac)

The first save carries an untitled conversation to its saved path. **Save As** opens a separate conversation for the new path. Reopening the original restores its own history. After upgrading the Remote Script with **Install connection**, reload Live to activate the new commands.

Developers can build the local ZIP with `setup/macos/build.sh` on an Apple silicon Mac with Xcode command line tools and uv. The SwiftUI window uses macOS 13 APIs. The bundled bridge includes Python and native dependencies. The preview is ad-hoc signed. The full server and released packages have their own installation path below.

Use a Python 3 version of Live (tested with Live 12 Beta), Python 3.10+ for the server and [uv](https://docs.astral.sh/uv/getting-started/installation/). Keep the server and Remote Script on the same revision.

### Install the v2.1.0 wheel and Remote Script

1. Install the [Python wheel](https://github.com/jpoindexter/ableton-mcp/releases/download/v2.1.0/ableton_mcp-2.1.0-py3-none-any.whl) with uv.

   ```bash
   uv tool install "https://github.com/jpoindexter/ableton-mcp/releases/download/v2.1.0/ableton_mcp-2.1.0-py3-none-any.whl"
   uv tool dir --bin
   ```

   Use the directory printed by `uv tool dir --bin` to find the `ableton-mcp` executable (`ableton-mcp.exe` on Windows).

2. Download the [Ableton Remote Script ZIP](https://github.com/jpoindexter/ableton-mcp/releases/download/v2.1.0/AbletonMCP-Remote-Script-v2.1.0.zip). Extract its `AbletonMCP` folder into your Live User Library’s `Remote Scripts` folder. Create `Remote Scripts` if needed. The resulting path inside the User Library should be `Remote Scripts/AbletonMCP/__init__.py`.
3. Restart Live. In Settings → Link, Tempo & MIDI, select `AbletonMCP` as a Control Surface and set both Input and Output to `None`.
4. Register the server in Codex using the full executable path from step 1. Replace the example path below with yours. If you already have an `ableton-mcp` entry, use `codex mcp get ableton-mcp` to check its command. Remove that entry with `codex mcp remove ableton-mcp` before registering the new one.

   ```bash
   codex mcp add ableton-mcp -- "/absolute/path/to/ableton-mcp"
   codex mcp get ableton-mcp
   ```

   For Claude Desktop or Cursor, use the same executable path in the [stdio configuration](#configure-claude-desktop-or-cursor).

### Install from source

Clone the tagged version, or use your existing checkout.

```bash
git clone --branch v2.1.0 https://github.com/jpoindexter/ableton-mcp.git
cd ableton-mcp
```

#### Copy the Remote Script from the checkout

1. Open Live's User Library. Its default location is `~/Music/Ableton/User Library` on macOS or `%USERPROFILE%\Documents\Ableton\User Library` on Windows.
2. Inside the library, create `Remote Scripts/AbletonMCP`. Copy [__init__.py](AbletonMCP_Remote_Script/__init__.py) into it. If updating a customized copy, back it up first.
3. Restart Live. In Settings → Link, Tempo & MIDI, select `AbletonMCP` as a Control Surface and set both Input and Output to `None`.

See [Ableton’s Remote Script installation guide](https://help.ableton.com/hc/en-us/articles/209072009-Installing-third-party-remote-scripts) for custom library locations.

### Configure Codex

From the repository root on macOS or Linux, install the locked dependencies and register this checkout once.

```bash
uv sync --locked
codex mcp add ableton-mcp -- "$PWD/.venv/bin/ableton-mcp"
codex mcp get ableton-mcp
```

On Windows use `.venv\Scripts\ableton-mcp.exe`. To update the same checkout, repeat `uv sync --locked`, refresh the Remote Script and restart Live and the MCP client.

For subscription sign-in and local MCP setup across Codex, Claude Code, Google Antigravity, and other clients, see [Connect an AI subscription to Ableton](docs/AGENT_CLIENTS.md).

### Configure Claude Desktop or Cursor

Set the local stdio server command to the absolute path of your installed executable. For example, in `claude_desktop_config.json`, replace `/absolute/path/to/ableton-mcp` with the executable installed by `uv tool install` or the one in your source checkout’s virtual environment.

```json
{
  "mcpServers": {
    "AbletonMCP": {
      "command": "/absolute/path/to/ableton-mcp"
    }
  }
}
```

## Usage Guide

Start a fresh client session and ask it to call `get_session_info`. Compare the returned tempo and track count with the open Set. Tool discovery works with Live closed, but commands need the Remote Script running.

### Example Workflows

#### Create a Beat
```
"Create a hip-hop drum pattern at 90 BPM with a 808 kit"
```

#### Build a Full Track
```
"Create a raw hypnotic techno track at 135 BPM with kick, hats, clap, bass, and acid lead"
```

#### Mix and Arrange
```
"Add reverb to the drums, set up a sidechain send, and create intro/verse/chorus/outro scenes"
```

#### Sound Design
```
"Load a Simpler on track 3, show me the sample parameters, and adjust the filter"
```

### AI Music Generation

#### Generate Drum Patterns
Use `basic`, `house`, `hiphop`, `dnb` or `random`. Choose an empty MIDI slot to avoid replacing notes.

#### Generate Basslines
Choose a MIDI root, scale and length in beats. Existing notes in the target clip will be replaced.

#### Get Scale Notes
Available scales: `major`, `minor`, `dorian`, `phrygian`, `lydian`, `mixolydian`, `chromatic`, `locrian`, `harmonic_minor`, `melodic_minor`, `pentatonic_major`, `pentatonic_minor`, `blues`

## REST API (Ollama & Other LLMs)

AbletonMCP includes a REST API for use with any LLM provider.

### Quick Start with Ollama

1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama3.2`
3. Install dependencies: `pip install fastapi uvicorn pydantic`
4. Start the server: `python MCP_Server/rest_api_server.py`
5. Run interactive chat: `python examples/ollama_example.py`

### REST API Features

- **200+ commands** whitelisted and validated
- **API key authentication** (optional, via `REST_API_KEY` env var)
- **Rate limiting** (configurable per-IP)
- **CORS** configured for localhost by default
- **Pagination** on list endpoints (scenes, tracks, device parameters)
- **OpenAI-compatible tool definitions** at `/tools`

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Check Ableton connection |
| `/tools` | GET | Get LLM tool definitions |
| `/api/session` | GET | Session info |
| `/api/tracks` | GET | List all tracks (with pagination) |
| `/api/scenes` | GET | List all scenes (with pagination) |
| `/api/command` | POST | Execute any command |
| `/docs` | GET | Interactive Swagger docs |

### Supported LLM Providers

| Provider | Cost | Setup |
|----------|------|-------|
| Ollama | Free (local) | `ollama pull llama3.2` |
| Groq | Free tier | API key from console.groq.com |
| OpenAI | Paid | API key from platform.openai.com |
| Claude API | Paid | API key from console.anthropic.com |

## Max for Live Device

For a fully integrated experience inside Ableton, use the **Max for Live device**.

### Features
- Choose and refresh local Ollama and LM Studio models inside the device. On Apple Silicon Macs, choose a ChatGPT plan or a separately billed OpenAI, Anthropic, Groq or compatible API connection. The matching Setup app stores API keys in macOS Keychain.
- Visual chat UI inside Ableton's device view
- Track names, named track details, and tempo control through the AbletonMCP Remote Script

### Installation

1. From the repository root, run `python3 scripts/build_amxd.py` (on Windows, `py scripts/build_amxd.py`). This creates `dist/AbletonMCP-Max-for-Live.zip`.
2. Extract the ZIP into your Live User Library under `Presets/Audio Effects/Max Audio Effect/`. Keep the extracted `AbletonMCP` folder together. It contains `AbletonMCP.amxd` with both JavaScript files, `abletonmcp-node.js` and `local-models.js`.
3. In Live’s browser, find `AbletonMCP.amxd` in the User Library and drag it onto an audio track’s title bar. You can also select an audio track and double-click the device. It opens in Device View.

Both installation methods were verified on macOS with Live 12.4.25b3 and Max 9.1.5. To use track or tempo commands, install and enable the [AbletonMCP Remote Script](#copy-the-remote-script-from-the-checkout) as a control surface in Live.

## Documentation

- [MANUAL.md](docs/MANUAL.md) - Complete command reference with examples and a step-by-step techno track tutorial
- [CONFIG.md](docs/CONFIG.md) - Configuration and environment variables

## Troubleshooting

### Connection Issues
- Verify AbletonMCP is selected in Ableton's Control Surface settings
- Check that no other application is using port 9877
- Restart the MCP client and Ableton Live

### Timeout Errors
- Break complex requests into smaller steps
- Allow time for Ableton to process commands

### Script Not Loading
- Ensure the `__init__.py` file is in a folder named exactly `AbletonMCP`
- Check Ableton's Log.txt for errors

### Commands Not Working
- Make sure you're requesting actions on valid track/clip indices
- Check that clips exist before trying to edit notes
- Verify devices are loaded before adjusting parameters

## Technical Details

### Communication Protocol

JSON-based protocol over TCP sockets (port 9877):

```json
// Request
{"type": "command_name", "params": { ... }}

// Response
{"status": "success", "result": { ... }}
```

### Architecture

```
MCP client <-> MCP Server (Python/FastMCP) <-> Ableton Remote Script (Python)
                    |                              |
              Port 9877 TCP                   Ableton Live API (LOM)

REST API (FastAPI) <-> Ableton Remote Script
       |
  Port 8000 HTTP

Max for Live Device <-> LLM Provider API (Ollama/OpenAI/Claude/Groq)
       |
  Node for Max (JavaScript)
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Credits

- Original AbletonMCP by [Siddharth](https://x.com/sidahuj)
- Extended with 200+ tools, REST API, M4L device, and AI helpers

## Disclaimer

This is a third-party integration and not made by Ableton.

## License

MIT License - See LICENSE file for details.
