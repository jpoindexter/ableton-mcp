const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const net = require('node:net');
const test = require('node:test');
const vm = require('node:vm');

async function listen(server) {
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    return server.address().port;
}

test('Max chat shows Live tempo and track results and surfaces command failures', async t => {
    let response;
    let liveReply;
    const sent = [];
    const outlets = new Map();
    const handlers = new Map();
    const model = http.createServer(async (req, res) => {
        if (req.url === '/api/tags') return res.end(JSON.stringify({ models: [{ name: 'fixture', size: 15, details: {format:'gguf'} }] }));
        if (req.url === '/api/show') return res.end(JSON.stringify({ details: { format:'gguf' }, capabilities:['tools'] }));
        const parts = [];
        for await (const part of req) parts.push(part);
        const body = JSON.parse(Buffer.concat(parts));
        response.tools = body.tools.map(tool => tool.function.name);
        response.messages = body.messages;
        res.end(JSON.stringify({
            message: {
                content: 'I set the tempo to 299 BPM.',
                tool_calls: [{ function: { name: response.name, arguments: response.args } }]
            }
        }));
    });
    t.after(() => model.close());
    const modelPort = await listen(model);

    const live = net.createServer(socket => {
        socket.once('data', data => {
            const command = JSON.parse(data);
            if (command.type === 'get_chat_context') {
                socket.end(JSON.stringify({status:'success',result:{target:{instance:'fixture',path:'/A'},guarded_tempo:true}})); return;
            }
            sent.push(command);
            const reply = typeof liveReply === 'function' ? liveReply(command) : liveReply;
            if (!reply) {
                socket.end();
                return;
            }
            const text = JSON.stringify(reply);
            socket.write(text.slice(0, 12));
            setImmediate(() => socket.end(text.slice(12)));
        });
    });
    const livePort = await listen(live);
    t.after(() => { if (live.listening) live.close(); });

    const source = fs.readFileSync(require.resolve('../../AbletonMCP_M4L/abletonmcp-node.js'), 'utf8');
    vm.runInNewContext(source, {
        require: name => name === 'max-api' ? {
            addHandler: (name, handler) => handlers.set(name, handler),
            outlet: (kind, value) => outlets.set(kind, value),
            post: () => {}
        } : name === './local-models.js' ? require('../../AbletonMCP_M4L/local-models.js') : require(name),
        process: { env: { ABLETON_MCP_PORT: String(livePort) } },
        URL, Buffer, setTimeout, clearTimeout
    });
    await handlers.get('setOllamaHost')(`http://127.0.0.1:${modelPort}`);
    handlers.get('localChoose')('fixture');
    const chat = handlers.get('chat');

    response = { name: 'get_session_info', args: {} };
    liveReply = { status: 'success', result: { tempo: 120 } };
    await chat('Read the tempo');
    assert.deepEqual(response.tools, ['get_session_info', 'set_tempo', 'get_track_info', 'get_all_track_names']);
    assert.equal(outlets.get('response'), 'Live tempo: 120 BPM');

    response = { name: 'set_tempo', args: { tempo: 127.25 } };
    liveReply = { status: 'success', result: { tempo: 126.75 } };
    const patch = fs.readFileSync(require.resolve('../../AbletonMCP_M4L/AbletonMCP.amxd.maxpat'), 'utf8');
    const destinations = JSON.parse(patch).patcher.lines.map(line => line.patchline)
        .filter(line => line.source[0] === 'obj-prompt-input' && line.source[1] === 0)
        .map(line => line.destination);
    assert.deepEqual(destinations, [['obj-node-script', 0]]);
    await handlers.get('text')('set', 'the', 'tempo', 'to', 127.25, 'bpm');
    assert.equal(response.messages.at(-1).content, 'set the tempo to 127.25 bpm');
    assert.deepEqual(sent, [
        { type: 'get_session_info', params: {} },
        { type: 'set_tempo', params: { tempo: 127.25, target:{instance:'fixture',path:'/A'} } }
    ]);
    assert.equal(outlets.get('response'), 'Live set tempo to 126.75 BPM');

    liveReply = { status: 'error', message: 'Tempo write failed in Live' };
    await chat('Set the tempo');
    assert.equal(outlets.get('response'), 'Error: Tempo write failed in Live');

    liveReply = null;
    await chat('Set the tempo');
    assert.match(outlets.get('response'), /did not confirm the tempo change/);
    assert.equal(sent.length, 4);

    response = { name: 'set_tempo', args: { tempo: 301 } };
    await chat('Set an invalid tempo');
    assert.match(outlets.get('response'), /20 to 300 BPM/);

    response = { name: 'start_playback', args: {} };
    await chat('Start playback');
    assert.match(outlets.get('response'), /doesn't support start_playback/);
    assert.equal(sent.length, 4);

    const catalogue = {
        tracks: [{ index: 0, name: 'Glass Drums' }, { index: 1, name: 'Bass Signal' }],
        returns: [{ index: 0, name: 'Plate' }],
        master: 'Main'
    };
    const trackInfo = {
        index: 1, name: 'Glass Drums', is_audio_track: true, is_midi_track: false,
        mute: true, solo: false, arm: false
    };
    liveReply = command => ({
        status: 'success',
        result: command.type === 'get_all_track_names' ? catalogue : trackInfo
    });
    response = { name: 'get_all_track_names', args: {} };
    await chat('What are my track names?');
    const trackList = 'Tracks: Glass Drums, Bass Signal\nReturn tracks: Plate\nMain track: Main';
    assert.equal(outlets.get('response'), trackList);

    catalogue.tracks = [{ index: 0, name: 'Bass Signal' }, { index: 1, name: 'Glass Drums' }];
    response = { name: 'get_track_info', args: { track_name: 'glass drums' } };
    await chat('Is Glass Drums muted?');
    assert.ok(response.messages.some(message => message.role === 'assistant' && message.content === trackList));
    assert.deepEqual(sent.slice(-2), [
        { type: 'get_all_track_names', params: {} },
        { type: 'get_track_info', params: { track_index: 1 } }
    ]);
    assert.equal(outlets.get('response'), 'Track 2: Glass Drums (audio)\nMuted: yes. Solo: no. Armed: no.');

    response = { name: 'get_track_info', args: { track_name: 'Rain Vox' } };
    const beforeMissing = sent.length;
    await chat('What about Rain Vox?');
    assert.equal(outlets.get('response'), 'Error: Track "Rain Vox" was not found in Live.');
    assert.equal(sent.length, beforeMissing + 1);
    assert.equal(sent.at(-1).type, 'get_all_track_names');

    catalogue.tracks[0].name = 'Glass Drums';
    response = { name: 'get_track_info', args: { track_name: 'Glass Drums' } };
    await chat('What about Glass Drums?');
    assert.match(outlets.get('response'), /^Error: More than one track is named "Glass Drums"/);
    assert.equal(sent.at(-1).type, 'get_all_track_names');

    response = { name: 'get_track_info', args: { track_index: 1 } };
    await chat('What about track 2?');
    assert.equal(outlets.get('response'), 'Track 2: Glass Drums (audio)\nMuted: yes. Solo: no. Armed: no.');

    await new Promise(resolve => live.close(resolve));
    response = { name: 'set_tempo', args: { tempo: 139 } };
    await chat('Set the tempo while disconnected');
    assert.match(outlets.get('response'), /Remote Script disconnected/);
    assert.equal(outlets.get('status'), 'error');
});
