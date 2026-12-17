# Install AbletonMCP v2.2.1 on Apple Silicon with Live 12 Suite

[Download the stable release assets](https://github.com/jpoindexter/ableton-mcp/releases/tag/v2.2.1) into one folder. The wheel and three ZIPs are byte-identical to the verified RC3 downloads. The wheel reports version `2.2.1rc2` and the signed Setup app reports `2.2.0`. In Terminal, open the downloads folder and run:

    shasum -a 256 -c SHA256SUMS.txt

Expect five OK entries. Identify your User Library in Live’s Settings → Library. Save your Live Set, then quit Live and Setup. On upgrade, back up your Remote Scripts/AbletonMCP folder, both device folders, Setup app, client launch command and environment. Use a separate Python environment so you can switch back.

## Full MCP server and optional REST

With Python 3.10 or later installed, run from the download folder:

    python3 -m venv "$HOME/.venvs/ableton-mcp-2.2.1"
    "$HOME/.venvs/ableton-mcp-2.2.1/bin/python" -m pip install './ableton_mcp-2.2.1rc2-py3-none-any.whl[rest]'

Package dependencies require internet or a local wheelhouse. Set your MCP client's stdio command to the absolute path of this environment’s bin/ableton-mcp. To start optional loopback REST, run the environment's Python with -m MCP_Server.rest_api_server. Visit http://127.0.0.1:8000/health after connecting Live.

## Install the matching bridge, Setup and devices

1. Extract AbletonMCP-Setup-macOS-arm64.zip. Place AbletonMCP Setup.app in ~/Applications. Max checks this location first and then /Applications. If you have an older copy in ~/Applications, quit it, back it up and replace it there. A second copy in /Applications does not override the user copy.
2. Extract AbletonMCP-Remote-Script.zip. Place its entire AbletonMCP folder in the User Library under Remote Scripts. For optional Codex tempo-only registration, install the Codex CLI, open the Setup tab, select the same library, and use Install connection. Back up any different existing Remote Script before replacing it.
3. Extract AbletonMCP-Max-for-Live.zip. Under the User Library, put the entire AbletonMCP folder in Presets/Audio Effects/Max Audio Effect and the entire AbletonMCP MIDI folder in Presets/MIDI Effects/Max MIDI Effect. Keep both JavaScript files beside each device.
4. Restart Live and select AbletonMCP as a Control Surface in Settings → Link, Tempo & MIDI. Choose None for Input and Output. Reopen your Set and confirm its tempo and tracks from the client. Load the MIDI Effect before an instrument or the Audio Effect after it. Click Subscriptions in either device to open Setup. Select the intended provider in the device before Send.

## Roll back to v2.1.0

The [v2.1.0 release](https://github.com/jpoindexter/ableton-mcp/releases/tag/v2.1.0) includes its original wheel and matching Remote Script.

Quit Live, Setup and the test client. Restore the backed-up script, device folders and Setup app to their original locations. Restore the previous control-surface preferences and point the client back at the previous environment. Restore any registration you changed. Restart Live and reopen your original Set. Verify its tempo and track layout. For a first install remove only the components and registrations you just added.
