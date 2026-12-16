"""Packaged setup commands. Calling without arguments starts the tempo-only MCP."""
import fcntl
import filecmp
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

NAME = "ableton-tempo"
SUPPORT = Path.home() / "Library/Application Support/AbletonMCP Setup"
INSTALLED = SUPPORT / NAME
BUNDLED = Path(sys.executable)
LIVE_HINT = "Open a Set in Live. In Settings → Link, Tempo & MIDI, select AbletonMCP as a Control Surface with Input and Output set to None, then refresh."


def tempo():
    from MCP_Server.server import get_ableton_connection
    try:
        value = get_ableton_connection().send_command("get_session_info")["tempo"]
        if not isinstance(value, (float, int)) or not math.isfinite(value) or value <= 0:
            raise ValueError("Invalid tempo")
        return float(value)
    except Exception as error:
        raise RuntimeError(LIVE_HINT) from error


def codex():
    candidates = [
        shutil.which("codex"),
        "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex",
        "/Applications/Codex.app/Contents/Resources/codex",
        Path.home() / ".local/bin/codex",
        "/opt/homebrew/bin/codex",
        "/usr/local/bin/codex",
    ]
    for candidate in candidates:
        if candidate and os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return str(candidate)
    raise RuntimeError("Install Codex from OpenAI, then refresh.")


def run(*args, timeout=20, cwd=None):
    env = os.environ.copy()
    for key in ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL"):
        env.pop(key, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return subprocess.run([codex(), *args], env=env, cwd=cwd, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=timeout)


def account():
    result = run("login", "status")
    status = (result.stdout + result.stderr).lower()
    if result.returncode == 0 and "logged in using chatgpt" in status:
        return "ChatGPT subscription"
    if "api key" in status:
        return "API billing selected. Use Sign in with ChatGPT below to use your subscription."
    if "not logged in" in status:
        return "Signed out. Use Sign in with ChatGPT below."
    raise RuntimeError("Could not check the Codex account. Open Codex and check sign-in.")


def registration():
    result = run("mcp", "get", NAME, "--json")
    if result.returncode:
        if f"No MCP server named '{NAME}' found" in result.stderr:
            return False
        raise RuntimeError("Could not read Codex connections. Check the Codex installation.")
    info = json.loads(result.stdout)
    transport = info.get("transport", {})
    if transport.get("command") != str(INSTALLED) or transport.get("args") or not info.get("enabled", True):
        raise RuntimeError(f"Codex already has a different or disabled {NAME} entry. Review it in Codex settings.")
    return True


def install(library):
    library = Path(library).expanduser()
    if not library.is_dir():
        raise RuntimeError("Choose your existing Live User Library.")
    script = library / "Remote Scripts/AbletonMCP/__init__.py"
    source = BUNDLED.parent / "RemoteScript.py"
    SUPPORT.mkdir(parents=True, exist_ok=True)
    with (SUPPORT / "setup.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        configured = registration()
        script.parent.mkdir(parents=True, exist_ok=True)
        if script.exists():
            if not filecmp.cmp(source, script, shallow=False):
                previous = hashlib.sha256(script.read_bytes()).hexdigest()
                if previous not in {"ab4ebcf42970574737774fc19c2ac02d8d7c60bbd5c37c8bac6a91b174f82082",
                                    "fea94ae6c27fddc2ee6d40d77eab3d53083d95ab5b15e79880e4d5064eaee441"}:
                    raise RuntimeError("A different AbletonMCP Remote Script is already installed. Back it up before replacing it.")
                with tempfile.TemporaryDirectory(dir=script.parent) as stage:
                    replacement = Path(stage) / "__init__.py"
                    shutil.copy2(source, replacement)
                    os.replace(replacement, script)
        else:
            with tempfile.NamedTemporaryFile(dir=script.parent) as stage:
                stage.write(source.read_bytes())
                stage.flush()
                os.link(stage.name, script)
        if not INSTALLED.exists() or not filecmp.cmp(BUNDLED, INSTALLED, shallow=False):
            with tempfile.TemporaryDirectory(dir=SUPPORT) as stage:
                copy = Path(stage) / NAME
                shutil.copy2(BUNDLED, copy)
                os.replace(copy, INSTALLED)
        if not configured:
            result = run("mcp", "add", NAME, "--", str(INSTALLED))
            if result.returncode or not registration():
                raise RuntimeError("Could not register the tempo tool. Check Codex settings and retry.")
    return "Tempo tool installed. If Live was open during first installation, restart it and select AbletonMCP in Control Surface settings."


def status():
    state = {}
    for key, check in (("live", tempo), ("account", account), ("registered", registration)):
        try:
            state[key] = check()
        except Exception as error:
            state[key] = str(error) if key != "registered" else False
    return state


def read_answer(output):
    measured = answer = None
    completed = False
    for line in output.splitlines():
        event = json.loads(line)
        if event.get("type") == "turn.completed":
            completed = True
        item = event.get("item", {})
        if event.get("type") != "item.completed":
            continue
        if (item.get("type"), item.get("server"), item.get("tool"), item.get("status")) == ("mcp_tool_call", NAME, "get_tempo", "completed"):
            content = (item.get("result") or {}).get("content", [])
            for part in content:
                if part.get("type") == "text":
                    try:
                        measured = float(part["text"])
                    except ValueError:
                        pass
        if item.get("type") == "agent_message":
            answer = item.get("text", "").strip()
    if completed and measured is not None and math.isfinite(measured) and answer:
        import re
        match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*BPM\.?", answer, re.I)
        if match and float(match[1]) == measured:
            return f"{measured:g} BPM"
    raise RuntimeError("Codex did not confirm a fresh tempo reading. Check Live and the Codex connection, then retry.")


def ask():
    if account() != "ChatGPT subscription":
        raise RuntimeError("Use Sign in with ChatGPT below. This check uses your subscription.")
    if not registration() or not INSTALLED.is_file():
        raise RuntimeError("Install the tempo connection first.")
    tempo()  # Avoid consuming a subscription turn if Live is already disconnected.
    with tempfile.TemporaryDirectory(prefix="AbletonMCP-") as work:
        settings = f'mcp_servers.{NAME}'
        result = run("--no-daemon", "-a", "never", "exec", "--ephemeral", "--ignore-user-config",
                     "--ignore-rules", "--skip-git-repo-check", "--sandbox", "read-only", "--json",
                     "--disable", "shell_tool", "--disable", "apps",
                     "-c", 'forced_login_method="chatgpt"', "-c", 'model_provider="openai"',
                     "-c", 'web_search="disabled"', "-c", f'{settings}.command={json.dumps(str(INSTALLED))}',
                     "-c", f'{settings}.tools.get_tempo.approval_mode="approve"',
                     "-c", f'projects.{json.dumps(work)}.trust_level="trusted"',
                     "What’s my tempo? Call the ableton-tempo get_tempo tool once and return only the number followed by BPM.",
                     timeout=120, cwd=work)
    if result.returncode:
        raise RuntimeError("Codex could not finish this subscription request. Check sign-in, plan limits and connectivity in Codex.")
    return read_answer(result.stdout)


if __name__ == "__main__":
    if sys.argv[1:] == ["chat"]:
        from chat import serve
        serve(SUPPORT)
    elif len(sys.argv) == 1:
        from mcp.server.fastmcp import FastMCP
        server = FastMCP("Ableton tempo")
        server.add_tool(tempo, name="get_tempo", description="Read the current tempo in BPM from the open Ableton Live Set.")
        server.run()
    else:
        try:
            action = sys.argv[1]
            if action == "subscription":
                from subscription import Provider
                from MCP_Server.server import get_ableton_connection
                req = json.loads(sys.argv[2]) if len(sys.argv) > 2 else json.load(sys.stdin)
                value = Provider(SUPPORT).run(req, lambda: get_ableton_connection().send_command("get_chat_context"))
            elif action == "install":
                value = install(sys.argv[2])
            elif action == "status":
                value = status()
            elif action == "login":
                result = run("login", "-c", 'forced_login_method="chatgpt"', timeout=180)
                if result.returncode or account() != "ChatGPT subscription":
                    raise RuntimeError("Browser sign-in was not completed. Try signing in again.")
                value = "Signed in with ChatGPT."
            elif action == "ask":
                value = ask()
            else:
                raise ValueError("Unknown setup command.")
            print(json.dumps({"value": value}))
        except Exception as error:
            print(json.dumps({"error": str(error)}))
            sys.exit(1)
