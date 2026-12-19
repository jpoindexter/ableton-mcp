"""ChatGPT plan credentials and the read-only device route. All provider I/O stays here."""
import base64
import contextlib
import fcntl
import hashlib
import json
import math
import os
import re
import secrets
import tempfile
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

import httpx
import jwt

ISSUER = "https://auth.openai.com"
API = "https://api.openai.com/v1"
PLAN = "chatgpt.tokens.use.direct"
DYNAMIC = "dynamic_agent_client"
RECONNECT = "Reconnect this ChatGPT account."
LIMIT = "ChatGPT usage limit reached. Open Manage usage to review your allowance."


class PlanError(Exception):
    pass


class Provider:
    def __init__(self, directory, http=None, browser=webbrowser.open):
        self.dir = directory / "ChatGPT"
        self.dir.mkdir(parents=True, mode=0o700, exist_ok=True)
        self.file = self.dir / "accounts.json"
        self.http = http or httpx.Client(timeout=40, follow_redirects=False, trust_env=False)
        self.browser = browser

    @contextlib.contextmanager
    def locked(self):
        with (self.dir / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if self.file.exists():
                data = json.loads(self.file.read_text())
            else:
                data = {"host": "urn:uuid:" + str(uuid.uuid4()), "active": "", "accounts": {}}
                self.save(data)
            yield data

    def save(self, data):
        with tempfile.NamedTemporaryFile(mode="w", dir=self.dir, delete=False) as out:
            json.dump(data, out)
        os.replace(out.name, self.file)

    def request(self, method, url, **kwargs):
        try:
            res = self.http.request(method, url, **kwargs)
        except httpx.RequestError:
            raise PlanError("Could not reach OpenAI. Check your connection and retry.") from None
        if res.is_success:
            return res
        try:
            error = res.json().get("error")
            code = error.get("code") if isinstance(error, dict) else error
        except (ValueError, AttributeError):
            code = None
        if res.status_code == 429:
            raise PlanError(LIMIT)
        if res.status_code == 401 or code in {"invalid_grant", "invalid_refresh_token", "token_expired",
                                              "refresh_token_expired", "refresh_token_invalidated", "refresh_token_reused"}:
            raise PermissionError(RECONNECT)
        raise PlanError(f"OpenAI declined the request (HTTP {res.status_code}{', ' + code if isinstance(code,str) and code.isidentifier() else ''}).")

    def tokens(self, grant):
        return self.request("POST", ISSUER + "/api/accounts/oauth/token", data={**grant, "resource": API}).json()

    def authorize(self, data, client, old):
        state, nonce, verifier = (secrets.token_urlsafe(32) for _ in range(3))
        result = {}
        class Callback(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(handler):
                url = urlsplit(handler.path)
                params = parse_qs(url.query, keep_blank_values=True)
                valid = (handler.headers.get("Host") == host and url.path == "/auth/callback"
                         and params.get("state") == [state] and all(len(v) == 1 for v in params.values()))
                handler.send_response(200 if valid else 400)
                handler.send_header("Cache-Control", "no-store")
                handler.send_header("Referrer-Policy", "no-referrer")
                handler.end_headers()
                if valid:
                    result.update({k: v[0] for k, v in params.items()})
                handler.wfile.write(b"Return to AbletonMCP to check sign-in.")
        with HTTPServer(("127.0.0.1", 0), Callback) as server:
            host = f"127.0.0.1:{server.server_port}"
            redirect = f"http://{host}/auth/callback"
            grant = {"client_id": client or DYNAMIC, "ext_agent_host_id": data["host"], "response_type": "code",
                     "redirect_uri": redirect, "resource": API, "state": state, "nonce": nonce,
                     "scope": "openid profile email offline_access resource.invoke " + PLAN,
                     "code_challenge_method": "S256", "code_challenge": base64.urlsafe_b64encode(
                         hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")}
            if not client:
                grant["agent_name_hint"] = "AbletonMCP"
            elif not old.get("allowed", True):
                grant["prompt"] = "consent"
            if old.get("id_token"):
                grant["id_token_hint"] = old["id_token"]
            if not self.browser(ISSUER + "/api/accounts/authorize?" + urlencode(grant)):
                raise PlanError("Could not open the sign-in browser.")
            deadline = time.monotonic() + 180
            while not result and time.monotonic() < deadline:
                if not self.current_attempt(data["attempt"]):
                    raise PlanError("Sign-in cancelled.")
                server.timeout = .3
                server.handle_request()
        if result.get("error") or not result.get("code"):
            raise PlanError("Sign-in cancelled or expired.")
        issued = result.get("client_id", client)
        if not issued or issued == DYNAMIC or (client and issued != client):
            raise PlanError("The authorization did not match this registration.")
        tok = self.tokens({"grant_type": "authorization_code", "client_id": issued, "code": result["code"],
                           "code_verifier": verifier, "redirect_uri": redirect})
        keys = self.request("GET", ISSUER + "/.well-known/jwks.json").json()["keys"]
        signed = tok["id_token"]
        kid = jwt.get_unverified_header(signed)["kid"]
        key = next((k for k in keys if k.get("kid") == kid and k.get("kty") == "RSA"), None)
        if not key:
            raise PlanError("Could not verify the sign-in identity.")
        claims = jwt.decode(signed, jwt.PyJWK.from_dict(key).key, algorithms=["RS256"], issuer=ISSUER,
                            audience=issued, options={"require": ["sub", "exp", "nonce"]})
        if claims["nonce"] != nonce or (old and claims["sub"] != old["subject"]):
            raise PlanError("The sign-in identity changed. Choose Add account to switch.")
        acct = {"id_token": signed, "subject": claims["sub"], "email": claims.get("email") or "ChatGPT account",
                "selected": old.get("selected", ""), "models": []}
        self.replace_tokens(acct, tok)
        return issued, acct

    def current_attempt(self, attempt):
        with self.locked() as data:
            return data.get("attempt") == attempt

    def replace_tokens(self, acct, tok):
        if not tok.get("access_token") or not isinstance(tok.get("expires_in"), (int, float)):
            raise PlanError("OpenAI returned an incomplete session.")
        acct.update(token=tok["access_token"], refresh=tok.get("refresh_token", acct.get("refresh")),
                    expires=time.time()+tok["expires_in"])
        if "scope" in tok or "allowed" not in acct:
            acct["allowed"] = PLAN in tok.get("scope", "").split()

    def view(self, data):
        active = data["active"]
        accounts = [{"id": k, "name": f'{a["email"]} · {k[-8:]}'} for k, a in data["accounts"].items()]
        a = data["accounts"].get(active, {})
        return {"active": active, "accounts": accounts, "connected": bool(a.get("token")),
                "allowed": bool(a.get("allowed") and a.get("token")), "models": a.get("models", []),
                "selected": a.get("selected", ""), "welcome": bool(a.get("allowed") and not data.get("welcomed"))}

    def catalog(self, a, client):
        if not a.get("token"):
            raise PlanError(RECONNECT)
        if not a.get("allowed"):
            raise PlanError("ChatGPT plan usage is disabled. Reconnect and allow plan usage.")
        if a["expires"] < time.time() + 30:
            if not a.get("refresh"):
                raise PermissionError(RECONNECT)
            self.replace_tokens(a, self.tokens({"grant_type": "refresh_token", "refresh_token": a["refresh"], "client_id": client}))
            if not a["allowed"]:
                raise PlanError("ChatGPT plan permission has expired. Reconnect.")
        payload = self.request("GET", API + "/models", headers={"Authorization":"Bearer "+a["token"]}).json()
        a["models"] = [{"id": m["slug"], "name": m.get("display_name") or m["slug"]}
                       for m in payload["models"] if m.get("visibility") == "list" and isinstance(m.get("slug"), str)]
        if a["selected"] not in [m["id"] for m in a["models"]]:
            a["selected"] = ""

    def stream(self, a, inputs, tools, choice):
        body = {"model": a["selected"], "input": inputs, "tools": tools, "tool_choice": choice,
                "store": False, "stream": True, "include": ["reasoning.encrypted_content"]}
        res = self.request("POST", API+"/responses", headers={"Authorization":"Bearer "+a["token"]}, json=body)
        for line in res.iter_lines():
            if not line.startswith("data:"):
                continue
            raw = line[5:].strip()
            if raw == "[DONE]":
                break
            event = json.loads(raw)
            if event["type"] == "response.completed":
                return event["response"]["output"]
            if event["type"] in ("response.failed", "response.incomplete", "error"):
                code = (event.get("response", {}).get("error") or event.get("error") or {}).get("code")
                raise PlanError(LIMIT if code == "subscription_sharing_usage_limit_exceeded" else "ChatGPT did not complete the request.")
        raise PlanError("ChatGPT ended the stream before confirming completion.")

    def ask(self, a, message, target, read_live, tempo_only):
        before = read_live()["target"]
        if before != target:
            raise PlanError("The connected Set changed. Ask again.")
        tool = {"type":"function", "name":"get_tempo", "description":"Read the current Ableton Set tempo in BPM.",
                "parameters":{"type":"object", "properties":{}, "additionalProperties":False}, "strict":True}
        inputs = [{"role":"user", "content":message}]
        tools = [{"type":"namespace", "name":"ableton", "description":"Read-only Ableton Live tools.", "tools":[tool]}]
        output = self.stream(a, inputs, tools, "required" if tempo_only else "auto")
        calls = [o for o in output if o["type"] == "function_call"]
        if tempo_only and not calls:
            raise PlanError("ChatGPT did not call the tempo tool.")
        if calls:
            if len(calls) != 1 or calls[0]["name"] != "get_tempo" or json.loads(calls[0]["arguments"]) != {}:
                raise PlanError("The model requested an unsupported operation.")
            now = read_live()
            if now["target"] != before or not math.isfinite(now["tempo"]):
                raise PlanError("The connected Set changed. Ask again.")
            inputs += [o for o in output if o["type"] in ("reasoning","function_call")]
            inputs.append({"type":"function_call_output","call_id":calls[0]["call_id"],"output":json.dumps({"bpm":now["tempo"]})})
            output = self.stream(a, inputs, tools, "none")
        answer = "\n".join(c["text"] for o in output if o["type"] == "message" for c in o["content"] if c["type"]=="output_text")
        if not answer or read_live()["target"] != before:
            raise PlanError("No answer for the current Set. Ask again.")
        if tempo_only:
            value = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*BPM\.?\s*", answer, re.I)
            if not value or float(value[1]) != now["tempo"]:
                raise PlanError(f'ChatGPT did not confirm the measured tempo of {now["tempo"]:g} BPM.')
        return {"answer":answer, "tempo":now["tempo"] if calls else None}

    def run(self, req, read_live=None):
        action = req["action"]
        with self.locked() as data:
            client = req.get("client", "")
            a = data["accounts"].get(client, {})
            if action == "state":
                return self.view(data)
            if action == "cancel":
                data.pop("attempt", None)
                self.save(data)
                return self.view(data)
            if action == "connect":
                if client and not a:
                    raise PlanError("Unknown account.")
                data["attempt"] = secrets.token_urlsafe(24)
                self.save(data)
            else:
                if client != data["active"]:
                    raise PlanError("The active ChatGPT account changed. Refresh and retry.")
                try:
                    if action == "disconnect" and a:
                        data.pop("attempt", None)
                        confirmed = self.revoke(a, client)
                        self.clear(a)
                        if not confirmed:
                            raise PlanError("Disconnected locally. Confirm revocation in ChatGPT Settings.")
                    elif action == "welcome":
                        data["welcomed"] = True
                    elif action in ("models","select","ask","clip_chat"):
                        previous = a.get("selected")
                        self.catalog(a, client)
                        if action == "select":
                            if req["model"] not in [m["id"] for m in a["models"]]:
                                raise PlanError("This model is no longer available. Choose again.")
                            a["selected"] = req["model"]
                        if action in ("ask", "clip_chat"):
                            if not a.get("selected") or req.get("model") != previous or previous != a["selected"]:
                                raise PlanError("Choose an available model in ChatGPT settings.")
                            if action == "clip_chat":
                                if not read_live or read_live()["target"] != req.get("target"):
                                    raise PlanError("The connected Set changed. Ask again.")
                                output = self.stream(a, req["messages"], [], "none")
                                answer = "\n".join(c["text"] for item in output if item["type"] == "message"
                                                   for c in item["content"] if c["type"] == "output_text").strip()
                                if not answer:
                                    raise PlanError("ChatGPT returned no clip answer.")
                                return answer
                            if not req.get("text", "").strip() or len(req["text"]) > 4000:
                                raise PlanError("Enter a question of up to 4,000 characters.")
                            return self.ask(a, req["text"], req.get("target"), read_live, req.get("tempoOnly") is True)
                    else:
                        raise PlanError("Choose a connected account.")
                except PermissionError:
                    self.clear(a)
                    raise PlanError(RECONNECT) from None
                finally:
                    self.save(data)
                return self.view(data)
        issued, account = self.authorize(data, client, a)
        with self.locked() as latest:
            if latest.get("attempt") != data["attempt"]:
                raise PlanError("Sign-in cancelled.")
            existing = latest["accounts"].get(issued)
            if existing and existing["subject"] != account["subject"]:
                raise PlanError("Registration belongs to a different account.")
            latest.pop("attempt", None)
            latest["active"] = issued
            latest["accounts"][issued] = account
            self.save(latest)
            if account["allowed"]:
                try:
                    self.catalog(account, issued)
                except PermissionError:
                    self.clear(account)
                    raise PlanError(RECONNECT) from None
                finally:
                    self.save(latest)
            return self.view(latest)

    @staticmethod
    def clear(a):
        for k in ("token","refresh","expires","id_token"):
            a.pop(k, None)
        a.update(models=[], selected="")

    def revoke(self, a, client):
        if not a.get("refresh"):
            return True
        try:
            endpoint = self.request("GET", ISSUER+"/.well-known/openid-configuration").json()["revocation_endpoint"]
            if urlsplit(endpoint).scheme != "https" or urlsplit(endpoint).netloc != "auth.openai.com":
                return False
            self.request("POST", endpoint, data={"token":a["refresh"], "token_type_hint":"refresh_token", "client_id":client})
            return True
        except (ValueError, KeyError, PermissionError, PlanError):
            return False
