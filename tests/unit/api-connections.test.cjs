const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');

test('restored API provider requires a fresh selection and scopes requests to its saved URL', async t => {
    const home = fs.mkdtempSync(path.join(os.tmpdir(), 'ableton-api-'));
    t.after(() => fs.rmSync(home, {recursive: true, force: true}));
    const handlers = new Map(), outputs = new Map(), requests = [];
    let ids = ['model-one'];
    const source = fs.readFileSync(require.resolve('../../AbletonMCP_M4L/abletonmcp-node.js'), 'utf8');
    const net = require('node:net');
    const live = net.createServer(socket => socket.once('data', () => socket.end(JSON.stringify({
        status:'success', result:{target:{instance:'test',path:'/test'},guarded_tempo:true}
    }))));
    await new Promise(resolve => live.listen(0, '127.0.0.1', resolve));
    t.after(() => live.close());
    const mocks = {
        'max-api': {addHandler:(name, fn) => handlers.set(name, fn), post() {},
            outlet:(name, value) => outputs.set(name, value)},
        './local-models.js': require('../../AbletonMCP_M4L/local-models.js'),
        os: {...os, homedir:() => home},
        child_process: {execFile(_exe, _args, _options, callback) {
            return {stdin:{on() {}, end(data) {
                const request = JSON.parse(data);
                requests.push(request);
                if (_args[0] === 'subscription') {
                    const state = {active:'test-account', models:[{id:'test-model',name:'Test'}], selected:'test-model', allowed:true};
                    const reply = request.action === 'state' ? {value:state} : {error:'ChatGPT usage limit reached.'};
                    callback(null, JSON.stringify(reply));
                    return;
                }
                const reply = request.action === 'catalog' ? {ids,manual:false} : {choices:[{message:{content:'ok'}}]};
                callback(null, JSON.stringify({value:reply}));
            }}};
        }}
    };
    fs.mkdirSync(path.join(home, 'Applications/AbletonMCP Setup.app/Contents/Resources'), {recursive:true});
    fs.writeFileSync(path.join(home, 'Applications/AbletonMCP Setup.app/Contents/Resources/ableton-tempo'), '');
    vm.runInNewContext(source, {
        require: name => mocks[name] || require(name),
        process:{env:{ABLETON_MCP_PORT:String(live.address().port)}}, URL, Buffer, setTimeout, clearTimeout
    });
    const run = (name, ...args) => handlers.get(name)(...args);
    assert.equal(outputs.get('syncProvider'), 'bang');
    await run('setProvider', 'Compatible API');
    await run('localEndpoint', 'https://gateway.example/first/v1');
    await run('localChoose', 'model-one');
    await run('localEndpoint', 'https://gateway.example/second/v1');
    await run('chat', 'check');
    assert.match(outputs.get('response'), /select a model/);
    await run('localChoose', 'model-one');
    ids = ['model-two'];
    await run('chat', 'check');
    assert.match(outputs.get('response'), /catalog changed/);
    assert.ok(requests.every(r => r.action === 'catalog'));
    await run('setProvider', 'Anthropic API');
    await run('setProvider', 'Compatible API');
    assert.match(outputs.get('billing'), /second\/v1$/);
    await run('localRefresh');
    await run('localChoose', 'model-two');
    await run('chat', 'check');
    const last = requests.at(-1);
    assert.deepEqual([last.action,last.profile,last.base,last.body.model],
        ['chat','compatible','https://gateway.example/second/v1','model-two']);

    // The previously working API connection must not receive the subscription retry.
    requests.length = 0;
    await run('setProvider', 'chatgpt');
    assert.deepEqual(requests.map(r => r.action), ['state']);
    await run('text', 'Read the tempo');
    assert.equal(outputs.get('response'), 'ChatGPT usage limit reached.');
    assert.deepEqual(requests.map(r => r.action), ['state','state','ask']);
});
