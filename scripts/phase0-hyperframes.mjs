import { spawn, spawnSync } from 'node:child_process';
import { copyFileSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const [, , cliArg, chromeArg] = process.argv;
if (!cliArg || !chromeArg) throw new Error('Usage: node phase0-hyperframes.mjs <cli.mjs> <chrome.exe>');
const cli = path.resolve(cliArg);
const chrome = path.resolve(chromeArg);
const root = fileURLToPath(new URL('../', import.meta.url));
const directory = mkdtempSync(path.join(root, 'phase0-hf-'));
const env = {
  ...Object.fromEntries(Object.entries(process.env).filter(([key]) =>
    /^(path|systemroot|windir|systemdrive|comspec|pathext|userprofile|appdata|localappdata|temp|tmp|homedrive|homepath|programfiles(\(x86\))?|programw6432|commonprogramfiles(\(x86\))?|programdata|processor_.*|number_of_processors|os)$/i.test(key))),
  DO_NOT_TRACK: '1',
  HYPERFRAMES_NO_TELEMETRY: '1',
  HYPERFRAMES_CHROME_SANDBOX: '1',
  HYPERFRAMES_BROWSER_PATH: chrome,
  PUPPETEER_EXECUTABLE_PATH: chrome,
};

function run(command, args, timeoutMs = 45000) {
  console.log(JSON.stringify({ command, args }));
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { cwd: directory, env, windowsHide: true });
    let output = '';
    let timedOut = false;
    child.stdout.setEncoding('utf8').on('data', chunk => { output += chunk; });
    child.stderr.pipe(process.stderr, { end: false });
    const timeout = setTimeout(() => {
      timedOut = true;
      // Keep the parent alive until taskkill has identified its browser children.
      const result = spawnSync(path.join(env.SystemRoot, 'System32', 'taskkill.exe'),
        ['/PID', String(child.pid), '/T', '/F'], { windowsHide: true, timeout: 5000 });
      if (result.error || result.status !== 0) child.kill();
    }, timeoutMs);
    child.once('error', error => { clearTimeout(timeout); reject(error); });
    child.once('close', code => {
      clearTimeout(timeout);
      if (code === 0 && !timedOut) resolve(output.trim());
      else {
        process.stderr.write(output);
        reject(new Error(timedOut ? `Diagnostic timed out after ${timeoutMs} ms` : `exit ${code}`));
      }
    });
  });
}

try {
  writeFileSync(path.join(directory, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Phase 0</title></head>
<body style="margin:0;background:transparent">
  <div id="stage" data-composition-id="stage" data-width="64" data-height="112"
       data-start="0" data-duration="0.2" data-fps="30" data-no-timeline>
    <div id="alpha-patch" class="clip" data-start="0" data-duration="0.2" data-track-index="1"
         style="width:32px;height:112px;background:rgba(208,96,32,0.5)"></div>
  </div>
</body></html>`);
  console.log(await run(process.execPath, [cli, '--version']));
  const telemetry = JSON.parse(await run(process.execPath, [cli, 'telemetry', 'status', '--json']));
  console.log(JSON.stringify({ telemetryEnabled: telemetry.enabled, source: telemetry.source }));
  if (telemetry.enabled !== false) throw new Error('Telemetry was not disabled');
  const lint = JSON.parse(await run(process.execPath, [cli, 'lint', '--json']));
  if (!lint.ok) throw new Error(`Lint failed: ${JSON.stringify(lint.findings)}`);
  console.log(JSON.stringify({ lintErrors: lint.errorCount, lintWarnings: lint.warningCount }));
  console.log(await run(process.execPath, [cli, 'render', '--format', 'png-sequence', '--output', 'frames', '--fps', '30', '--workers', '1', '--no-browser-gpu', '--strict']));
  const frames = readdirSync(path.join(directory, 'frames')).filter(name => name.endsWith('.png'));
  if (frames.length !== 6) throw new Error(`Expected six frames, got ${frames.length}`);
  const raw = spawnSync('ffmpeg', ['-v', 'error', '-i', path.join('frames', frames[0]), '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', 'pipe:1'],
    { cwd: directory, env, timeout: 10000, windowsHide: true });
  if (raw.error || raw.status !== 0) throw new Error(raw.error?.message || raw.stderr.toString());
  const alpha = [raw.stdout[3], raw.stdout[63 * 4 + 3]];
  if (alpha[0] < 126 || alpha[0] > 130 || alpha[1] !== 0) throw new Error(`Unexpected alpha ${alpha}`);
  console.log(JSON.stringify({ frames: frames.length, alpha }));

  mkdirSync(path.join(directory, 'assets'));
  const gsap = path.resolve(path.dirname(cli), '../dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js');
  copyFileSync(gsap, path.join(directory, 'assets', 'gsap.min.js'));
  writeFileSync(path.join(directory, 'index.html'), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Phase 0 vertical</title>
<style>
html,body { margin:0; color:#f8fafc; font:700 72px sans-serif; }
#stage { position:relative; width:1080px; height:1920px; overflow:hidden; background:#0f172a; }
#card { position:absolute; left:90px; top:760px; width:900px; height:400px; border-radius:32px;
        margin:0; display:grid; place-items:center; background:#1e40af; }
</style></head><body>
<div id="stage" data-composition-id="stage" data-width="1080" data-height="1920" data-start="0" data-duration="3" data-fps="30">
  <h1 id="card" class="clip" data-start="0" data-duration="3" data-track-index="1">Phase 0</h1>
</div>
<script src="assets/gsap.min.js"></script>
<script>
const timeline = gsap.timeline({paused:true});
timeline.from('#card', {y:120, opacity:0, duration:0.6, ease:'power2.out'});
timeline.to('#card', {scale:1.04, duration:2.4, ease:'none'});
window.__timelines = {stage:timeline};
</script></body></html>`);
  const videoLint = JSON.parse(await run(process.execPath, [cli, 'lint', '--json']));
  if (!videoLint.ok) throw new Error(`Vertical fixture lint failed: ${JSON.stringify(videoLint.findings)}`);
  const start = Date.now();
  await run(process.execPath, [cli, 'render', '--format', 'mp4', '--output', 'vertical.mp4',
    '--fps', '30', '--workers', '1', '--no-browser-gpu', '--strict'], 90000);
  const { streams, format } = JSON.parse(await run('ffprobe', ['-v', 'error', '-count_frames',
    '-show_streams', '-show_format', '-of', 'json', 'vertical.mp4']));
  const video = streams.find(stream => stream.codec_type === 'video');
  const summary = {
    elapsedMs: Date.now() - start, duration: Number(format.duration), width: video.width, height: video.height,
    frames: Number(video.nb_read_frames), fps: video.avg_frame_rate, nominalFps: video.r_frame_rate,
    codec: video.codec_name, pixelFormat: video.pix_fmt, space: video.color_space, range: video.color_range,
    primaries: video.color_primaries, transfer: video.color_transfer,
  };
  console.log(JSON.stringify(summary));
  if (summary.duration !== 3 || summary.width !== 1080 || summary.height !== 1920 || summary.frames !== 90
      || summary.fps !== '30/1' || summary.nominalFps !== '30/1' || summary.codec !== 'h264' || summary.pixelFormat !== 'yuv420p'
      || [summary.space, summary.primaries, summary.transfer].some(value => value !== 'bt709') || summary.range !== 'tv') {
    throw new Error('Unexpected vertical output profile');
  }
} finally {
  if (path.dirname(directory) !== path.resolve(root) || !path.basename(directory).startsWith('phase0-hf-')) {
    throw new Error(`Unexpected probe directory: ${directory}`);
  }
  try {
    rmSync(directory, { recursive: true, maxRetries: 3, retryDelay: 250 });
  } catch (error) {
    console.error(`Could not remove the disposable browser profile: ${error.message}`);
    process.exitCode = 1;
  }
}
