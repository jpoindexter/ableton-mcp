'use strict';

const http = require('http');
const profiles = Object.freeze({
    ollama: 'http://127.0.0.1:11434',
    'LM Studio': 'http://127.0.0.1:1234',
    Bionic: '',
    'Local API': ''
});

function localURL(value) {
    let url;
    try { url = new URL(value); } catch { throw new Error('Enter the local server URL.'); }
    if (url.protocol !== 'http:' || !['localhost', '127.0.0.1', '[::1]'].includes(url.hostname)
        || url.username || url.password || url.search || url.hash
        || !['/', '/v1', '/v1/'].includes(url.pathname)) {
        throw new Error('Use an HTTP loopback server URL, optionally ending in /v1.');
    }
    if (url.hostname === 'localhost') url.hostname = '127.0.0.1';
    return url.origin;
}

function request(origin, path, body) {
    return new Promise((resolve, reject) => {
        const req = http.request(localURL(origin) + path, {
            method: body ? 'POST' : 'GET',
            headers: body ? { 'Content-Type': 'application/json' } : {}
        }, res => {
            const chunks = [];
            let size = 0;
            res.on('data', chunk => {
                size += chunk.length;
                if (size > 16 * 1024 * 1024) req.destroy(new Error('Local response too large.'));
                else chunks.push(chunk);
            });
            res.on('error', reject);
            res.on('end', () => {
                try {
                    const value = JSON.parse(Buffer.concat(chunks).toString());
                    if (res.statusCode !== 200 || value.error) {
                        throw new Error(value.error?.message || value.error || `Local server HTTP ${res.statusCode}.`);
                    }
                    resolve(value);
                } catch (error) { reject(error); }
            });
        });
        req.setTimeout(path.endsWith('chat') || path.endsWith('completions') ? 180000 : 10000,
            () => req.destroy(new Error('Local server timed out.')));
        req.on('error', error => reject(['ECONNREFUSED','ECONNRESET'].includes(error.code) ?
            new Error('Local server offline. Start it and refresh.') : error));
        req.end(body ? JSON.stringify(body) : undefined);
    });
}

const remote = (m, id) => /(?:^|[:/@_-])cloud(?:$|[:/@_-])/i.test(id) || Boolean(
    m.remote_model || m.remote_host || m.remote || m.cloud || m.type === 'remote' || m.source === 'cloud');

const localFormat = format => ['gguf', 'mlx', 'safetensors'].includes(format?.toLowerCase());

async function catalog(profile, origin) {
    if (profile === 'ollama') {
        const { models } = await request(origin, '/api/tags');
        return models.filter(m => !remote(m, m.name) && m.size > 0 && localFormat(m.details?.format))
            .map(m => ({ id: m.name }));
    }
    const { data } = await request(origin, '/v1/models');
    const served = data.filter(m => typeof m.id === 'string' && !remote(m, m.id));
    if (profile === 'Local API' && served.every(m => m.owned_by === 'llamacpp' && m.meta?.n_params > 0 && m.meta?.size > 0)) {
        return served.map(m => ({ id: m.id }));
    }
    // A generic OpenAI ID at a loopback URL could still represent a hosted model.
    const { models } = await request(origin, '/api/v1/models');
    const rows = [];
    for (const m of models) {
        if (m.type !== 'llm' || !localFormat(m.format)
            || !(m.size_bytes > 0) || remote(m, m.key)) continue;
        const ids = new Set([m.key, ...(m.loaded_instances || []).map(x => x.id)]);
        for (const { id } of served.filter(x => ids.has(x.id))) {
            rows.push({ id, tools: m.capabilities?.trained_for_tool_use, reasoning: m.capabilities?.reasoning?.allowed_options || [] });
        }
    }
    return rows;
}

async function chat(profile, origin, model, messages, tools, reasoning) {
    const row = (await catalog(profile, origin)).find(item => item.id === model);
    if (!row) throw new Error('Model is missing or is not local. Refresh and select a served model.');
    if (profile === 'ollama') {
        const details = await request(origin, '/api/show', { model });
        if (remote(details, model) || !localFormat(details.details?.format)) throw new Error('Cloud-backed models cannot use a local profile.');
        if (!details.capabilities?.includes('tools')) throw new Error('This model has no Live tool support.');
        return request(origin, '/api/chat', { model, messages, tools, stream: false, options: { temperature: 0 } });
    }
    if (row.tools === false) throw new Error('This model has no Live tool support.');
    const body = { model, messages, tools, stream: false, temperature: 0 };
    if (reasoning && row.reasoning?.includes(reasoning)) body.reasoning_effort = reasoning;
    return request(origin, '/v1/chat/completions', body);
}

module.exports = { profiles, localURL, catalog, chat };
