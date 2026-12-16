# Connect an AI subscription to Ableton

Use your subscription in an agent that supports your account and can run a local MCP server. The agent handles sign-in and model usage. AbletonMCP runs on the computer with Ableton Live and gives the agent access to the open Set.

The Max for Live device currently uses its existing API-key and local-model connections. In-device ChatGPT plan sign-in is a separate integration through [OpenAI's public sign-in flow](https://developers.openai.com/siwc/token-sharing-open-source). An in-device agent session would need the provider's supported interface and the provider would still own sign-in. Google also documents direct Google AI Ultra access for [participating apps](https://antigravity.google/docs/faq/). That route requires eligibility for the specific app.

## Set up a local client

1. Follow the [AbletonMCP and Remote Script installation](../README.md#install-the-v210-wheel-and-remote-script). Open a disposable Set in Live and select AbletonMCP as a control surface.
2. Locate the installed `ableton-mcp` executable. Use its absolute path as the local **stdio** command. The executable installed by `uv tool install` is a convenient choice for desktop clients. Some client versions split checkout paths that contain spaces.
3. Use the provider's sign-in and check which account and billing mode the client shows. Connect AbletonMCP in the client's local session.
4. Open the client's MCP tool list. For the first query, ask it to call only `get_session_info` and report the tempo. Compare that number with Live's transport and leave the Set unchanged.

Replace `/absolute/path/to/ableton-mcp` in the examples with the path from step 2.

### Codex with ChatGPT

```sh
codex login
codex login status
codex mcp add ableton-mcp -- "/absolute/path/to/ableton-mcp"
codex mcp get ableton-mcp
```

In the login flow, choose ChatGPT for subscription usage. To limit this connection to a read during setup, add `enabled_tools = ["get_session_info"]` under its `[mcp_servers.ableton-mcp]` entry in Codex's configuration. [Authentication](https://learn.chatgpt.com/docs/auth) · [MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

### Claude Code with a Claude plan

```sh
claude auth login
claude auth status --text
claude mcp add --scope local --transport stdio ableton-mcp -- "/absolute/path/to/ableton-mcp"
claude mcp list
```

Choose the Claude account flow in the unmodified Claude Code app or CLI. `claude auth login --console` selects API billing. This configuration is scoped to the current project. In-device Claude API access uses its own key. [MCP setup](https://code.claude.com/docs/en/mcp) · [CLI reference](https://code.claude.com/docs/en/cli-reference) · [Credential and subscription rules](https://code.claude.com/docs/en/legal-and-compliance)

### Google Antigravity CLI with a Google account

```sh
agy login
agy login --status
agy mcp add ableton-mcp "/absolute/path/to/ableton-mcp"
agy mcp list
```

The command registers the server in the global Antigravity configuration. For project-only configuration, use the JSON below in `.agents/mcp_config.json` and inspect the server in the local session's `/mcp` panel. Google identifies Antigravity as the migration path for personal Gemini CLI plan sign-in. Antigravity plan usage and Gemini API billing are separate options. [Authentication](https://antigravity.google/docs/install/?tab=cli) · [MCP setup](https://antigravity.google/docs/mcp/?tab=cli) · [Gemini CLI transition](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals)

## Other local MCP clients

Any local client that can launch a custom stdio MCP server can use the same executable. Each client's own account and model settings determine which subscriptions it accepts. For clients that use an `mcpServers` JSON object, merge this entry into your existing configuration.

```json
{
  "mcpServers": {
    "ableton-mcp": {
      "command": "/absolute/path/to/ableton-mcp",
      "args": []
    }
  }
}
```

| Client | Local setup | Observed in this evaluation |
| --- | --- | --- |
| Cursor Agent / Grok Build | Use `.cursor/mcp.json` in the local project. In Cursor Agent, check with `cursor-agent mcp list-tools ableton-mcp`. In Grok Build, add the stdio server in its own local MCP settings. [Grok Build MCP](https://docs.grok.com/build/agents-window/mcp) | Cursor Agent discovered `get_session_info` with a space-free command path. The current Grok Build client and account flow are untested. |
| OpenCode | Add a local server with the executable in the `command` array. Use `opencode mcp list` to check it. Select a provider-supported plan in `/connect`. [MCP setup](https://opencode.ai/docs/mcp-servers/) · [Plans and providers](https://opencode.ai/docs/providers) | Installed CLI connected in a clean profile. |
| GitHub Copilot CLI | In the local CLI, run `copilot mcp add --tools get_session_info ableton-mcp -- "/absolute/path/to/ableton-mcp"`. [Copilot MCP setup](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers) | Documented. |
| Mistral Vibe Code | Current Vibe Code documents `vibe mcp add ableton-mcp --transport stdio --command "/absolute/path/to/ableton-mcp"`. Choose the Mistral browser sign-in to use your plan. [MCP setup](https://docs.mistral.ai/vibe/code/cli/mcp-servers) · [Account and billing](https://docs.mistral.ai/vibe/code/cli/api-keys-profiles) | Documented. The installed CLI did not expose the current MCP subcommand. |
| Raycast desktop | Add a custom stdio server in **Manage MCP Servers** and use Raycast's available AI providers. [MCP setup](https://manual.raycast.com/ai/model-context-protocol) | Documented. |
| Perplexity Mac | The current Mac app's custom connector setup requires a remote MCP URL. Local stdio setup is unavailable on that surface. [Connector setup](https://www.perplexity.ai/help-center/en/articles/11502712-local-and-remote-mcps-for-perplexity) | Documented. |

## Verification

The evaluation ran on macOS with Live 12.4.25b3 and Max 9.1.5. The open test Set was unsaved, stopped, and had four tracks at 120 BPM. The account checks used clean test profiles and the tool calls ran without model inference.

| Client | Sign-in and MCP discovery | Read-only and failure checks |
| --- | --- | --- |
| Codex CLI 0.177.4 | Isolated login status reported signed out. The App Server discovered `get_session_info` with that tool enabled. | An App Server MCP tool call returned 120 BPM and four tracks. A separate unreachable bridge returned the Remote Script connection error. |
| Claude Code 2.1.346 | Isolated auth status reported signed out. `claude mcp list` reported the local stdio server connected. | A controlled MCP client loaded the registered command, listed tools, read 120 BPM, and received the disconnect error from the same command pointed at an unreachable bridge. |
| Antigravity CLI 1.5.30 | Isolated login status reported signed out. ACP session startup returned **Authentication required**. The CLI registered and listed the stdio configuration. | A controlled MCP client loaded the registered command, listed tools, read 120 BPM, and received the disconnect error from the same command pointed at an unreachable bridge. Native session discovery needs an authorized sign-in. |

Account-backed model turns remain pending for all three clients. The disconnected `get_session_info` call currently returns a clear text error with `isError: false`, tracked in the [MCP failure card](https://trello.com/c/fwPobyl9).
