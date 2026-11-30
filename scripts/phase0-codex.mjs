import { spawn, spawnSync } from 'node:child_process';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';

const root = path.resolve(fileURLToPath(new URL('../', import.meta.url)));
const useWorkspaceConfig = process.argv.includes('--workspace');
const cli = process.argv.slice(2).find(arg => arg !== '--workspace')
  || path.join(process.env.APPDATA, 'npm/node_modules/@openai/codex/bin/codex.js');
const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => !/^(OPENAI|CODEX)_API_KEY$/i.test(key)));

function codex(args, input) {
  const result = spawnSync(process.execPath, [cli, ...args], {
    cwd: root, env, encoding: 'utf8', timeout: 120000, input, windowsHide: true,
  });
  if (result.error) throw result.error;
  return result;
}

const auth = codex(['login', 'status']);
if (auth.status !== 0 || !/logged in using chatgpt/i.test(auth.stdout + auth.stderr)) {
  throw new Error('Codex CLI did not confirm ChatGPT login. Verify official CLI login before retrying.');
}
console.log('ChatGPT login confirmed');

// Process-only trust override so Codex can load this workspace MCP configuration.
const trust = ['-c', `projects.${JSON.stringify(root)}.trust_level="trusted"`];
const options = [...trust,
  '-c', 'mcp_servers.phase0.command=' + JSON.stringify(path.join(root, '.venv/Scripts/python.exe')),
  '-c', 'mcp_servers.phase0.args=' + JSON.stringify(['-B', path.join(root, 'scripts/phase0-mcp.py'), '--actor', 'codex']),
  '-c', 'mcp_servers.phase0.enabled_tools=["phase0_echo"]'];
console.log(JSON.stringify({ configuration: useWorkspaceConfig ? 'workspace' : 'process-only' }));

const app = spawn(process.execPath, [cli, ...(useWorkspaceConfig ? trust : options), 'app-server'], {
  cwd: root, env, windowsHide: true, stdio: ['pipe', 'pipe', 'ignore'],
});
const input = createInterface({ input: app.stdout })[Symbol.asyncIterator]();
let requestId = 0;
const timeout = setTimeout(() => {
  spawnSync(path.join(env.SystemRoot, 'System32', 'taskkill.exe'),
    ['/PID', String(app.pid), '/T', '/F'], { windowsHide: true, timeout: 5000 });
}, 60000);
function send(message) {
  app.stdin.write(JSON.stringify(message) + '\n');
}
async function request(method, params) {
  const id = ++requestId;
  send({ id, method, params });
  for (;;) {
    const line = await input.next();
    if (line.done) throw new Error('App Server closed during ' + method);
    const response = JSON.parse(line.value);
    if (response.id !== id) continue;
    if (response.error) throw new Error(method + ': ' + response.error.message);
    return response.result;
  }
}

try {
  await request('initialize', { clientInfo: { name: 'phase0_diagnostic', version: '1.0.0' } });
  send({ method: 'initialized' });
  const skills = await request('skills/list', { cwds: [root], forceReload: true });
  const discovered = skills.data.some(entry => entry.skills.some(skill => skill.name === 'phase0-test' && skill.enabled));
  console.log(JSON.stringify({ skill: 'phase0-test', discovered }));
  if (!discovered) throw new Error('App Server did not discover phase0-test');

  const { thread } = await request('thread/start', { cwd: root, ephemeral: true, sandbox: 'read-only' });
  const call = await request('mcpServer/tool/call', {
    threadId: thread.id, server: 'phase0', tool: 'phase0_echo', arguments: { text: 'áñ€🎬' },
  });
  const content = call.content?.find(item => item.type === 'text')?.text;
  const echo = call.structuredContent ?? (content && JSON.parse(content));
  if (call.isError || echo?.actor !== 'codex' || echo?.text !== 'áñ€🎬') {
    throw new Error('App Server returned an unexpected phase0_echo result');
  }
  console.log(JSON.stringify({ tool: 'phase0_echo', echo }));
} finally {
  clearTimeout(timeout);
  app.stdin.end();
}
