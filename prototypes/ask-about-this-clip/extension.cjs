const {initialize, MidiClip, Track} = require('./sdk.cjs');
const net = require('node:net');

// The Remote Script checks the captured Set instance again inside the mutation.
function live(type, params = {}) {
  return new Promise((resolve, reject) => {
    const socket = net.createConnection(9877, '127.0.0.1');
    socket.setEncoding('utf8');
    socket.setTimeout(4000, () => socket.destroy(new Error('Live bridge timed out')));
    socket.on('error', reject);
    socket.on('close', () => reject(new Error('Live bridge disconnected')));
    socket.on('connect', () => socket.write(JSON.stringify({type, params})));
    let data = '';
    socket.on('data', chunk => {
      data += chunk;
      let reply;
      try { reply = JSON.parse(data); } catch { return; }
      if (reply.status === 'success') resolve(reply.result);
      else reject(new Error(reply.message || 'Live rejected the request'));
      socket.end();
    });
  });
}

function describe(api, handle) {
  const clip = api.getObjectFromHandle(handle, MidiClip);
  let track = clip.parent;
  while (track && !(track instanceof Track)) track = track.parent;
  if (!track) throw new Error('The selected clip has no track.');
  return {clip: clip.name, track: track.name, trackId: track.handle.id,
    clipId: clip.handle.id, beats: clip.duration, notes: clip.notes.length};
}

function escapeText(value) {
  return String(value).replace(/[&<>"]/g, ch => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'}[ch]));
}

function dialog(api, text, preview = false, chat = false) {
  const html = `<!doctype html><meta charset="utf-8"><style>body{font:16px system-ui;margin:22px}p{white-space:pre-line}button{padding:7px;margin-right:8px}</style>
    <h3>Ask about this clip</h3><p>${escapeText(text)}</p>
    ${chat ? '<button onclick="finish(\'chat\')">Ask in Set chat</button>' : ''}
    <button onclick="finish('close')">Close</button>
    ${preview ? '<button onclick="finish(\'preview\')">Preview track mute</button>' : ''}
    <script>function finish(choice){const m={method:'close_and_send',params:[choice]};if(window.webkit)window.webkit.messageHandlers.live.postMessage(m);else window.chrome.webview.postMessage(m)}</script>`;
  return api.ui.showModalDialog('data:text/html,' + encodeURIComponent(html), 440, 240);
}

module.exports.activate = activation => {
  const api = initialize(activation, '1.0.0');
  let pending;
  api.commands.registerCommand('abletonmcp.inspect', async handle => {
    pending = undefined;
    try {
      const first = describe(api, handle);
      const context = await live('get_chat_context');
      const current = describe(api, handle);
      if (first.clipId !== current.clipId || first.trackId !== current.trackId ||
          first.track !== current.track || !context.tracks.includes(current.track))
        throw new Error('Selection changed. Ask again.');
      const text = `${current.clip}\nTrack: ${current.track}\nLength: ${current.beats} beats\nNotes: ${current.notes}`;
      const unique = context.tracks.filter(name => name === current.track).length === 1;
      const choice = await dialog(api, text, unique, true);
      if (choice === 'chat') {
        const snapshot = {
          target: context.target, name: current.clip, track: current.track,
          beats: current.beats, notes: current.notes
        };
        const url = 'abletonmcp-clip://chat?snapshot=' + encodeURIComponent(JSON.stringify(snapshot));
        await new Promise((resolve, reject) => {
          require('node:child_process').execFile('/usr/bin/open',
            [url],
            error => error ? reject(new Error('Open the local clip-enabled AbletonMCP Setup app once, then try again.')) : resolve());
        });
      } else if (choice === 'preview') {
        pending = {target: context.target, clipId: current.clipId, trackId: current.trackId, track: current.track};
        await dialog(api, `Preview: mute “${current.track}” in “${context.name}”. Right-click this clip and choose Apply pending track mute to confirm.`);
      }
    } catch (error) { await dialog(api, error.message); }
  });
  api.commands.registerCommand('abletonmcp.apply', async handle => {
    const edit = pending;
    pending = undefined;
    try {
      if (!edit) throw new Error('No pending edit. Ask about the clip first.');
      const context = await live('get_chat_context');
      if (context.target.instance !== edit.target.instance || context.target.path !== edit.target.path)
        throw new Error('Set changed. The pending edit was stopped.');
      const current = describe(api, handle);
      if (current.clipId !== edit.clipId || current.trackId !== edit.trackId || current.track !== edit.track)
        throw new Error('Clip or track changed. The pending edit was stopped.');
      const result = await live('apply_chat_mute', {target: edit.target, track: edit.track, mute: true});
      if (result.mute !== true) throw new Error('Live did not confirm the mute.');
      await dialog(api, `Live muted “${edit.track}”.`);
    } catch (error) { await dialog(api, error.message); }
  });
  api.ui.registerContextMenuAction('MidiClip', 'Ask about this clip', 'abletonmcp.inspect');
  api.ui.registerContextMenuAction('MidiClip', 'Apply pending track mute', 'abletonmcp.apply');
};
