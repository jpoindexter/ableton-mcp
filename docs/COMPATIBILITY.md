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
