import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';

const cli = path.resolve('e:/proyectos/redes/phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs');
const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const probeRoot = path.resolve('e:/proyectos/redes/gemini-phase0-probes');
const directory = mkdtempSync(path.join(probeRoot, 'hf-cdp-'));
const home = path.join(directory, 'profile');
mkdirSync(home);

const env = {
  ...process.env,
  USERPROFILE: home,
  APPDATA: home,
  LOCALAPPDATA: home,
  TEMP: home,
  TMP: home,
  DO_NOT_TRACK: '1',
  HYPERFRAMES_NO_TELEMETRY: '1',
  HYPERFRAMES_BROWSER_PATH: chrome,
  PUPPETEER_EXECUTABLE_PATH: chrome,
  HF_DEBUG_RENDER: '1',
  DEBUG: 'puppeteer:*',
};

writeFileSync(path.join(directory, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Phase 0</title></head>
<body style="margin:0;background:transparent">
  <div id="stage" data-composition-id="stage" data-width="64" data-height="112"
       data-start="0" data-duration="0.2" data-fps="30" data-no-timeline>
    <div id="alpha-patch" class="clip" data-start="0" data-duration="0.2" data-track-index="1"
         style="width:32px;height:112px;background:rgba(208,96,32,0.5)"></div>
  </div>
</body></html>`);

const args = [cli, 'render', '--format', 'png-sequence', '--output', 'frames', '--fps', '30', '--workers', '1', '--no-browser-gpu', '--strict'];
const child = spawn(process.execPath, args, { cwd: directory, env, windowsHide: true });
child.stdout.on('data', d => process.stdout.write(`[STDOUT ${Date.now()}] ${d}`));
child.stderr.on('data', d => process.stderr.write(`[STDERR ${Date.now()}] ${d}`));

const timer = setTimeout(() => {
  console.error('TIMEOUT 15s reached, killing tree...');
  spawnSync('taskkill.exe', ['/PID', String(child.pid), '/T', '/F'], { windowsHide: true, timeout: 5000 });
}, 15000);

child.on('close', (code, signal) => {
  clearTimeout(timer);
  let frames = [];
  try { frames = readdirSync(path.join(directory, 'frames')); } catch {}
  console.log('EXIT:', { code, signal, framesCount: frames.length, frames });
  try { rmSync(directory, { recursive: true, force: true }); } catch (e) { console.error('Cleanup:', e.message); }
});
