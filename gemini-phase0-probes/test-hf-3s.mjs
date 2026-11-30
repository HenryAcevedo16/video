import { spawnSync, spawn } from 'node:child_process';
import { copyFileSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';

const cli = path.resolve('e:/proyectos/redes/phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs');
const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const probeRoot = path.resolve('e:/proyectos/redes/gemini-phase0-probes');
const workDir = mkdtempSync(path.join(probeRoot, 'hf-3s-'));

const env = {
  ...process.env,
  DO_NOT_TRACK: '1',
  HYPERFRAMES_NO_TELEMETRY: '1',
  HYPERFRAMES_BROWSER_PATH: chrome,
  PUPPETEER_EXECUTABLE_PATH: chrome,
};

function runNode(args, timeoutMs = 60000) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, args, { cwd: workDir, env, windowsHide: true });
    let stdout = '';
    let stderr = '';
    let timedOut = false;
    child.stdout.setEncoding('utf8').on('data', d => { stdout += d; });
    child.stderr.setEncoding('utf8').on('data', d => { stderr += d; });
    const timer = setTimeout(() => {
      timedOut = true;
      spawnSync('taskkill.exe', ['/PID', String(child.pid), '/T', '/F'], { windowsHide: true, timeout: 5000 });
    }, timeoutMs);
    child.once('error', err => { clearTimeout(timer); reject(err); });
    child.once('close', code => {
      clearTimeout(timer);
      if (code === 0 && !timedOut) resolve({ stdout, stderr });
      else reject(new Error(timedOut ? `Timed out after ${timeoutMs}ms` : `Exit ${code}\nSTDOUT:\n${stdout.slice(-1500)}\nSTDERR:\n${stderr.slice(-1500)}`));
    });
  });
}

try {
  // 1. Test Codex's 6-frame alpha composition WITHOUT redirecting LOCALAPPDATA/USERPROFILE
  writeFileSync(path.join(workDir, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Phase 0 Alpha</title></head>
<body style="margin:0;background:transparent">
  <div id="stage" data-composition-id="stage" data-width="64" data-height="112"
       data-start="0" data-duration="0.2" data-fps="30" data-no-timeline>
    <div id="alpha-patch" class="clip" data-start="0" data-duration="0.2" data-track-index="1"
         style="width:32px;height:112px;background:rgba(208,96,32,0.5)"></div>
  </div>
</body></html>`);

  const t0 = Date.now();
  await runNode([cli, 'render', '--format', 'png-sequence', '--output', 'alpha_frames', '--fps', '30', '--workers', '1', '--no-browser-gpu', '--strict']);
  const alphaFiles = readdirSync(path.join(workDir, 'alpha_frames')).filter(f => f.endsWith('.png'));
  const raw = spawnSync('ffmpeg', ['-v', 'error', '-i', path.join(workDir, 'alpha_frames', alphaFiles[0]), '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', 'pipe:1'], { encoding: null, windowsHide: true });
  const alphaSample = [raw.stdout[3], raw.stdout[63 * 4 + 3]];
  console.log('ALPHA_FIXTURE_RESULT:', JSON.stringify({ elapsedMs: Date.now() - t0, frames: alphaFiles.length, alphaSample }));

  // 2. Test 3-second (90 frames @ 30 FPS) 1080x1920 vertical animated composition -> MP4
  const gsapSrc = path.resolve('e:/proyectos/redes/phase0-downloads/hyperframes/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js');
  mkdirSync(path.join(workDir, 'assets'), { recursive: true });
  copyFileSync(gsapSrc, path.join(workDir, 'assets', 'gsap.min.js'));

  writeFileSync(path.join(workDir, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Phase 0 3s Vertical</title>
<style>
  html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0f172a; font-family: sans-serif; }
  #stage { position: relative; width: 1080px; height: 1920px; background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%); }
  #card { position: absolute; left: 90px; top: 760px; width: 900px; height: 400px; border-radius: 32px; background: #1e40af; color: #f8fafc; display: flex; flex-direction: column; justify-content: center; align-items: center; }
  #title { font-size: 64px; font-weight: 700; margin: 0; }
  #bar { position: absolute; left: 90px; bottom: 320px; width: 900px; height: 24px; border-radius: 12px; background: #38bdf8; transform-origin: left center; }
</style>
</head>
<body>
  <div id="stage" data-composition-id="stage" data-width="1080" data-height="1920" data-start="0" data-duration="3" data-fps="30">
    <div id="card" class="clip" data-start="0" data-duration="3" data-track-index="1"><h1 id="title">HyperFrames Phase 0</h1></div>
    <div id="bar" class="clip" data-start="0.1" data-duration="2.9" data-track-index="2"></div>
  </div>
  <script src="assets/gsap.min.js"></script>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.from('#card', { y: 120, opacity: 0, duration: 0.6, ease: 'power2.out' }, 0);
    tl.fromTo('#bar', { scaleX: 0 }, { scaleX: 1, duration: 2.8, ease: 'none' }, 0.1);
    window.__timelines = window.__timelines || {};
    window.__timelines['stage'] = tl;
  </script>
</body></html>`);

  const lintRes = await runNode([cli, 'lint', '--json']);
  console.log('LINT_3S:', lintRes.stdout.trim());

  const t1 = Date.now();
  await runNode([cli, 'render', '--format', 'mp4', '--output', 'out_3s.mp4', '--fps', '30', '--workers', '1', '--no-browser-gpu', '--strict'], 90000);
  const mp4Elapsed = Date.now() - t1;

  const probe = spawnSync('ffprobe', ['-v', 'error', '-count_frames', '-show_format', '-show_streams', '-of', 'json', path.join(workDir, 'out_3s.mp4')], { encoding: 'utf8', windowsHide: true });
  const parsed = JSON.parse(probe.stdout);
  const v = parsed.streams.find(s => s.codec_type === 'video');
  console.log('FFPROBE_3S_MP4:', JSON.stringify({
    elapsedMs: mp4Elapsed,
    sizeBytes: Number(parsed.format.size),
    duration: parsed.format.duration,
    width: v.width,
    height: v.height,
    r_frame_rate: v.r_frame_rate,
    avg_frame_rate: v.avg_frame_rate,
    nb_read_frames: Number(v.nb_read_frames),
    pix_fmt: v.pix_fmt,
    codec_name: v.codec_name,
    color_space: v.color_space,
    color_range: v.color_range,
  }, null, 2));
} finally {
  try { rmSync(workDir, { recursive: true, force: true }); } catch (e) { console.error('Cleanup error:', e.message); }
}
