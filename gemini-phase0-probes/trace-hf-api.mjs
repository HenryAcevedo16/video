import Module from 'node:module';
import path from 'node:path';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

// Hook child_process.spawn & spawnSync to trace every subprocess launched by HyperFrames
const cp = Module.createRequire(import.meta.url)('node:child_process');
const origSpawn = cp.spawn;
const origSpawnSync = cp.spawnSync;
cp.spawn = function(cmd, args, opts) {
  console.error(`[TRACE spawn] ${cmd} ${JSON.stringify(args)} opts=${JSON.stringify({ cwd: opts?.cwd, stdio: opts?.stdio, envKeys: opts?.env ? Object.keys(opts.env).length : 'inherited' })}`);
  const child = origSpawn.apply(this, arguments);
  console.error(`[TRACE spawn pid] ${child.pid}`);
  child.on('exit', (c, s) => console.error(`[TRACE spawn exit] pid=${child.pid} code=${c} sig=${s}`));
  child.on('error', e => console.error(`[TRACE spawn error] pid=${child.pid} err=${e.message}`));
  if (child.stderr) child.stderr.on('data', d => console.error(`[TRACE child stderr ${child.pid}] ${d}`));
  return child;
};
cp.spawnSync = function(cmd, args, opts) {
  console.error(`[TRACE spawnSync] ${cmd} ${JSON.stringify(args)}`);
  const res = origSpawnSync.apply(this, arguments);
  console.error(`[TRACE spawnSync done] status=${res.status} err=${res.error?.message}`);
  return res;
};

const probeRoot = path.resolve('e:/proyectos/redes/gemini-phase0-probes');
const directory = mkdtempSync(path.join(probeRoot, 'hf-trace-'));
const home = path.join(directory, 'profile');
mkdirSync(home);
process.chdir(directory);
process.env.USERPROFILE = home;
process.env.APPDATA = home;
process.env.LOCALAPPDATA = home;
process.env.TEMP = home;
process.env.TMP = home;
process.env.DO_NOT_TRACK = '1';
process.env.HYPERFRAMES_NO_TELEMETRY = '1';
process.env.HYPERFRAMES_BROWSER_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
process.env.PUPPETEER_EXECUTABLE_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
process.env.HF_DEBUG_RENDER = '1';

writeFileSync(path.join(directory, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Phase 0</title></head>
<body style="margin:0;background:transparent">
  <div id="stage" data-composition-id="stage" data-width="64" data-height="112"
       data-start="0" data-duration="0.2" data-fps="30" data-no-timeline>
    <div id="alpha-patch" class="clip" data-start="0" data-duration="0.2" data-track-index="1"
         style="width:32px;height:112px;background:rgba(208,96,32,0.5)"></div>
  </div>
</body></html>`);

setTimeout(() => {
  console.error('[TRACE] 12s timeout reached, exiting');
  process.exit(99);
}, 12000).unref();

process.argv = [process.execPath, 'hyperframes', 'render', '--format', 'png-sequence', '--output', 'frames', '--fps', '30', '--workers', '1', '--no-browser-gpu', '--strict'];
await import('../phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs');
