const { test } = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const { localURL, chat, catalog } = require('../../AbletonMCP_M4L/local-models');

test('local catalog gates inference across refresh, capabilities and provider origin', async t => {
    let backend = 'LM Studio', id = 'local-a', tools = true, aliasCloud = false, calls = 0;
    const endpoint = http.createServer((req,res) => {
        let reply;
        if (req.url === '/api/tags') reply = {models:[{name:id,size:1024,details:{format:'gguf'}}]};
        else if (req.url === '/api/show') reply = {details:{format:'gguf'},remote_host:aliasCloud?'https://example.test':'',capabilities:tools?['tools']:[]};
        else if (req.url === '/v1/models') reply = {data:[{id},{id:'free:cloud'}]};
        else if (req.url === '/api/v1/models') reply = {models:id?[{key:id,type:'llm',format:'mlx',size_bytes:1024,capabilities:{trained_for_tool_use:tools}}]:[]};
        else {calls++;reply={};}
        res.end(JSON.stringify(reply));
    });
    await new Promise(resolve=>endpoint.listen(0,'127.0.0.1',resolve));
    const host='http://127.0.0.1:'+endpoint.address().port;
    t.after(()=>endpoint.close());
    const send=(name)=>chat(backend,host,name,[],[]);
    assert.deepEqual((await catalog(backend,host)).map(r=>r.id),['local-a']);
    id='';assert.deepEqual(await catalog(backend,host),[]);
    await assert.rejects(send('local-a'),/missing/);
    id='local-b';tools=false;await assert.rejects(send(id),/no Live tool support/);
    tools=true;await send(id);assert.equal(calls,1);
    backend='ollama';aliasCloud=true;await assert.rejects(send(id),/Cloud-backed/);
    aliasCloud=false;tools=false;await assert.rejects(send(id),/no Live tool support/);
    id='free:cloud';assert.deepEqual(await catalog(backend,host),[]);
    assert.throws(()=>localURL('https://api.openai.com/v1'),/loopback/);
    assert.throws(()=>localURL('http://127.0.0.1@example.com'),/loopback/);
    assert.equal(calls,1);
    await new Promise(resolve=>endpoint.close(resolve));
    await assert.rejects(catalog(backend,host),/offline/);
});
