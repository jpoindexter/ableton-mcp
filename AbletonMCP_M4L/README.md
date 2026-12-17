# AbletonMCP Max for Live Device

A Max for Live device that connects Ableton Live directly to AI language models (Ollama, OpenAI, Claude API, Groq) without needing the MCP server.

## Features

- **Multi-provider support**: Choose downloaded Ollama or LM Studio models, a ChatGPT subscription, or an API provider
- **Live tempo control**: Reads and sets tempo through the AbletonMCP Remote Script
- **Live track queries**: Lists track names and reports a named Session track’s type, mute, solo, and arm state
- **Visual UI**: Text input and response display inside Ableton

## Requirements

- Ableton Live Suite (includes Max for Live) or Max for Live add-on
- Max 8.5 or newer
- Node for Max (included with Max 8)
- [v2.2.1 AbletonMCP Remote Script](https://github.com/jpoindexter/ableton-mcp/releases/download/v2.2.1/AbletonMCP-Remote-Script.zip) enabled as a control surface for Live commands
- For local inference, a running local model server with downloaded weights

## Installation

1. Download the [v2.2.1 Audio/MIDI ZIP](https://github.com/jpoindexter/ableton-mcp/releases/download/v2.2.1/AbletonMCP-Max-for-Live.zip). Use the packaged `.amxd` files directly. Renaming a `.maxpat` source file does not create a Live device.
2. Follow the [companion and Remote Script installation instructions](https://github.com/jpoindexter/ableton-mcp/releases/download/v2.2.1/INSTALL.md) for the matching bridge. In Live’s settings select AbletonMCP as a Control Surface.
3. Put the extracted `AbletonMCP` folder under your User Library’s `Presets/Audio Effects/Max Audio Effect/` and the `AbletonMCP MIDI` folder under `Presets/MIDI Effects/Max MIDI Effect/`. Keep both JavaScript files beside each device.
4. From Live’s browser, drag the MIDI Effect before an instrument or the Audio Effect after it. The Audio Effect can also go on an audio track. Choose a provider and a served model, enter a request and click **Send**.

Both devices were verified after reopening a Set on macOS with Live 12 Suite 12.4.17 and Max 9.1.5. Ollama and LM Studio each changed 120 → 127 → 120 BPM. Live 11 compatibility is unverified. For a source build, run `python3 scripts/build_amxd.py` from the repository root.

## Usage

### With a local model

1. Start Ollama with a downloaded tool-capable model, or start LM Studio’s local server with a downloaded model. The two verified model IDs are `qwen2.5:3b` in Ollama and `qwen2.5-3b-instruct` in LM Studio.
2. On the device, choose **ollama** or **LM Studio**. Click **Refresh**, then choose the model ID shown by your server. To filter the list or change the address, open **Connection…**.
3. Enter a request such as “Set the tempo to 124 BPM” and press **Send**. The device displays Live’s returned tempo. For Set-safe tempo edits, install the matching Remote Script and restart Live.
4. For **Bionic**, explicitly enable its local server first. For Bionic or **Local API**, enter the loopback HTTP address in **Connection…** and click **Apply**. The catalog must identify locally installed weights. A generic model ID alone is insufficient. Bionic still needs live verification.

![Live’s transport reads 127.00 and the AbletonMCP Audio Effect reports “Live set tempo to 127 BPM” below Send](images/audio-ollama-v2.2.1-rc.1.png)

In Live Suite 12.4.17, the v2.2.1-rc.1 Audio Effect used Ollama’s `qwen2.5:3b` to set the tempo. The result below **Send** matches the **127.00** in Live’s transport.

If the device displays **No Live action confirmed**, check Live’s transport before treating the model’s reply as an edit.

Ollama defaults to port 11434 and LM Studio to 1234. These connections use local inference and take no API key. A reasoning selector appears for servers that advertise selectable reasoning levels.

### With a ChatGPT subscription on Mac

Install the matching Apple Silicon build of **AbletonMCP Setup.app** in your Applications folder or the system Applications folder. Use the matching device ZIP.

1. In v2.2.1-rc.1 click **ChatGPT plan…**. In a device built from this checkout, click **Subscriptions…** and choose **ChatGPT**. In the companion, click **Continue with ChatGPT** and authorize AbletonMCP in your browser.
2. Select your account’s model. The email and registration suffix distinguish workspaces with the same email. **Refresh models** checks current availability. OpenAI may omit the workspace name or subscription tier.
3. Return to the device. Select **chatgpt**, enter a tempo question and press **Send**. If the account or model changed, review the new selection on the device and press again.
4. Use **Add account**, the account menu, or **Disconnect** in the companion to manage access. **Manage usage** opens ChatGPT’s usage settings.

The direct ChatGPT route has one read-only Live tool, tempo. The companion keeps its own sign-in outside Live Sets and presets. Codex agent sign-in lives in **Setup**. API-key billing requires a separately selected API provider.

### With an API key on Apple Silicon Macs

Install the matching **AbletonMCP Setup.app**. Choose **OpenAI API**, **Anthropic API**, **Groq API** or **Compatible API** on the device. The device displays **API billing** and the destination before Send.

1. Open **Connection…** and review the base URL. For a gateway, enter its complete API base (for example `https://openrouter.ai/api/v1`) and click **Apply**.
2. Click **Manage key…**. Check the provider and URL in the native dialog, enter the key and click **Save key**. Use the same dialog to replace or remove it. Each provider and full base URL has its own macOS Keychain entry.
3. Click **Refresh** to test access and list models. Pick a model on the device. If the server has no model-list endpoint, enter its exact **Manual ID** in Connection and click **Use ID**.
4. Type a request and click **Send**. Changing connections clears the model selection. The helper keeps credentials in Keychain. Custom base URLs are saved in your Mac’s Application Support folder. After reopening a device, review the destination, refresh and select a model.

## Verified provider routes on Live Suite 12.4.17

| Route | Published Audio and MIDI device results |
|---|---|
| Ollama, LM Studio, Local API backed by LM Studio | Each route read 120 BPM, changed it to 127 and restored 120. An offline endpoint produced a device error on both variants. |
| ChatGPT subscription | Both read 120 BPM through the selected account. The Audio Effect also displayed a controlled usage-limit error. This route exposes one read-only tempo tool. |
| OpenAI, Anthropic, Groq and Compatible API | Controlled loopback endpoints verified read, edit and restore on both variants and HTTP 429 on MIDI. Hosted API inference remains untested. |
| Bionic | Untested. The local server requires explicit enablement. |

The tests compared tempo with Live’s transport and independent Remote Script reads. [Qualification receipt](https://trello.com/c/NnJPemIx#comment-6b230cb230a2ef65b3c034fe)

## Example Prompts

Local-model and API connections expose four Live operations through Send. You can read tempo, set tempo, list track names, and inspect a track by name or index. The ChatGPT subscription supports a tempo read. For the full tool catalog, connect an MCP client to the [Python wheel](../INSTALL.md).

- "What's the current tempo?"
- "Set the tempo to 124 BPM."
- "What tracks are in this Set?"
- "Is Glass Drums muted?"

## Troubleshooting

### "Could not connect to Ollama"
- Make sure Ollama is running: `ollama serve`
- Check it's on the default port: http://localhost:11434

### "Model not found"
- Pull the model first: `ollama pull llama3.2`

### "API key invalid"
- Check your API key is correct
- Make sure you have credits/quota remaining

### Device not responding
- Check Max Console for errors (Window > Max Console)
- Try reloading the device

### "AbletonMCP Remote Script disconnected"
- In Live’s Link, Tempo & MIDI settings, make sure AbletonMCP is selected as a control surface.

## Development

The device consists of:
- `AbletonMCP.amxd.maxpat` - Max patch with UI
- `abletonmcp-node.js` - Node for Max chat and Live tool handling
- `local-models.js` - local discovery and inference transport

To modify, open the .maxpat file in Max and edit the patch or JavaScript.

Run `node --test tests/unit/m4l-tempo.test.cjs` from the repository root to exercise the device’s chat handler with local model and Remote Script fixtures.
