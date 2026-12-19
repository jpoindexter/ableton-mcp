import json
import threading
import time
from urllib.parse import parse_qs, urlsplit

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from setup.macos.subscription import API, DYNAMIC, ISSUER, PLAN, PlanError, Provider


class PlanFixture:
    """Replace the provider and browser only. OAuth still runs through the loopback callback."""
    def __init__(self, directory):
        self.dir = directory
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.key = key
        self.mode = "alpha"
        self.nonce = ""
        self.calls = []
        self.ready = threading.Event()
        self.provider = Provider(directory, httpx.Client(transport=httpx.MockTransport(self.http)), self.browser)

    def browser(self, url):
        query = parse_qs(urlsplit(url).query)
        self.nonce = query["nonce"][0]
        self.ready.set()
        if self.mode == "waiting":
            return True
        params = {"state":query["state"][0]}
        if self.mode == "decline":
            params["error"] = "access_denied"
        else:
            params["code"] = self.mode
            if query["client_id"][0] == DYNAMIC:
                params["client_id"] = "fixture_workspace_" + self.mode
        def callback():
            with httpx.Client(trust_env=False) as http:
                http.get(query["redirect_uri"][0], params=params)
        threading.Thread(target=callback,daemon=True).start()
        return True

    def http(self, req):
        def reply(data, status=200):
            return httpx.Response(status, json=data)
        path = req.url.path
        if path.endswith("/token"):
            data = parse_qs(req.content.decode())
            client = data["client_id"][0]
            who = client.split("_")[-1]
            signed = jwt.encode({"iss":ISSUER,"aud":client,"sub":who,"nonce":self.nonce,
                                 "exp":int(time.time())+600,"email":"musician@example.test"}, self.key,
                                algorithm="RS256",headers={"kid":"fixture"})
            return reply({"access_token":who,"refresh_token":"renew-"+who,"expires_in":3600,
                          "scope":PLAN,"id_token":signed})
        if path.endswith("/jwks.json"):
            k = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
            return reply({"keys":[{**k,"kid":"fixture"}]})
        if path.endswith("/openid-configuration"):
            return reply({"revocation_endpoint":ISSUER+"/api/accounts/oauth/revoke"})
        if path.endswith("/revoke"):
            return reply({})
        account = req.headers["authorization"].split()[1]
        if self.mode == "revoked":
            return reply({},401)
        if path.endswith("/models"):
            version = "-new" if self.mode=="stale" else ""
            return reply({"models":[{"slug":account+version,"display_name":account.title()+version,"visibility":"list"},
                                     {"slug":"hidden","visibility":"hidden"}]})
        assert str(req.url)==API+"/responses"
        body=json.loads(req.content)
        assert not body["store"] and body["stream"] and body["model"]==account
        if body["tools"] == []:
            assert body["tool_choice"] == "none"
            self.calls.append(body)
            if self.mode == "limited":
                return reply({}, 429)
            output = [{"type": "message", "content": [{"type": "output_text", "text": "Two bars."}]}]
            return httpx.Response(200, text="data: " + json.dumps(
                {"type": "response.completed", "response": {"output": output}}) + "\n\n")
        assert body["tools"][0]["type"] == "namespace" and body["tools"][0]["tools"][0]["name"] == "get_tempo"
        self.calls.append(body)
        if self.mode == "limited":
            return reply({"error":{"code":"subscription_sharing_usage_limit_exceeded"}},429)
        if body["tool_choice"] in ("auto", "required"):
            output=[{"type":"function_call","call_id":"read","name":"get_tempo","arguments":"{}"}]
        else:
            bpm=json.loads(body["input"][-1]["output"])["bpm"]
            output=[{"type":"message","content":[{"type":"output_text","text":f"{bpm:g} BPM"}]}]
        return httpx.Response(200,text="data: "+json.dumps({"type":"response.completed","response":{"output":output}})+"\n\n")


def test_account_specific_catalog_and_readback(tmp_path):
    import pytest
    fixture=PlanFixture(tmp_path)
    run=fixture.provider.run
    cred=lambda who: "fixture_workspace_"+who
    ctx={"target":{"instance":"test","path":"/Test.als"},"tempo":117.5}
    def call(action, name="alpha", **kw):
        return run({"action":action,"client":cred(name),**kw}, lambda:ctx)
    def ask():
        return call("ask", model="alpha", text="Tempo?", target=ctx["target"], tempoOnly=True)
    fixture.mode="decline"
    with pytest.raises(PlanError,match="cancelled"):
        run({"action":"connect"})
    assert not run({"action":"state"})["active"]
    fixture.mode="alpha"
    state=run({"action":"connect"})
    assert state["models"]==[{"id":"alpha","name":"Alpha"}] and not state["selected"]
    call("select",model="alpha")
    assert ask()=={"answer":"117.5 BPM","tempo":117.5}
    assert len(fixture.calls)==2
    fixture.mode="stale"
    with pytest.raises(PlanError,match="Choose an available"):
        ask()
    assert len(fixture.calls)==2
    fixture.mode="beta"
    state=run({"action":"connect"})
    assert state["models"]==[{"id":"beta","name":"Beta"}] and not state["selected"]
    assert len(state["accounts"])==2 and len({a["name"] for a in state["accounts"]})==2
    with pytest.raises(PlanError,match="account changed"):
        ask()
    call("select","beta",model="beta")
    fixture.mode="limited"
    with pytest.raises(PlanError,match="limit reached"):
        call("ask","beta",model="beta",text="Tempo?",target=ctx["target"])
    fixture.mode="revoked"
    with pytest.raises(PlanError,match="Reconnect"):
        call("models","beta")
    assert not run({"action":"state"})["connected"]
    fixture.mode="alpha"
    state=call("connect")
    assert state["active"]==cred("alpha")
    assert not call("disconnect")["connected"]
    assert (fixture.provider.file.stat().st_mode & 0o777)==0o600
    assert "access_token" not in json.dumps(state)

def test_clip_chat_uses_selected_subscription_without_tools(tmp_path):
    import pytest
    fixture = PlanFixture(tmp_path)
    provider = fixture.provider
    state = provider.run({"action": "connect"})
    req = {"client": state["active"], "model": "alpha"}
    provider.run(dict(req, action="select"))
    ask = dict(req, action="clip_chat", target={"instance": "test"}, messages=[{"role": "user", "content": "How many bars?"}])
    assert provider.run(ask, lambda: {"target": ask["target"]}) == "Two bars."
    fixture.mode = "limited"
    with pytest.raises(PlanError, match="limit"):
        provider.run(ask, lambda: {"target": ask["target"]})
    assert len(fixture.calls) == 2
