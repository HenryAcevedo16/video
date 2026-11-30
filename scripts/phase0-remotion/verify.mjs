import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdirSync, mkdtempSync, readFileSync, readdirSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const fixture = fileURLToPath(new URL('./', import.meta.url));
const cache = fileURLToPath(new URL('../../phase0-downloads/', import.meta.url));
const pkg = JSON.parse(readFileSync(path.join(fixture, 'node_modules/@remotion/cli/package.json'), 'utf8'));
assert.equal(pkg.version, '4.0.547');
const cli = path.resolve(fixture, 'node_modules/@remotion/cli', pkg.bin.remotion);
const chrome = process.argv[2] || path.join(process.env.ProgramFiles, 'Google/Chrome/Application/chrome.exe');
const flags = {
  'no-sandbox': false,
  'disable-setuid-sandbox': false,
  'allow-running-insecure-content': false,
  'disable-web-security': false,
  'disable-site-isolation-trials': false,
  'disable-client-side-phishing-detection': false,
  'disable-ipc-flooding-protection': false,
  'disable-popup-blocking': false,
  'ignore-certificate-errors': false,
};
const features = {IsolateOrigins: true, 'site-per-process': true, LocalNetworkAccessChecks: true};
const env = Object.fromEntries(Object.entries(process.env).filter(([key]) =>
  /^(path|systemroot|windir|comspec|pathext|userprofile|appdata|localappdata|temp|tmp|homedrive|homepath|programfiles(\(x86\))?|programw6432|commonprogramfiles(\(x86\))?|programdata|processor_.*|number_of_processors|os)$/i.test(key)));
mkdirSync(cache, {recursive: true});
const output = mkdtempSync(path.join(cache, 'remotion-render-'));

function run(command, args) {
  const result = spawnSync(command, args, {cwd: fixture, env, windowsHide: true, maxBuffer: 32 * 1024 * 1024, timeout: 180000});
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(result.stderr.toString().slice(-4000) || result.stdout.toString().slice(-4000));
  return result;
}

function render(id, destination, extra) {
  const common = ['--chrome-mode=chrome-for-testing', '--browser-executable=' + chrome,
    '--chromium-flags=' + JSON.stringify(flags), '--chromium-features=' + JSON.stringify(features),
    '--concurrency=1', '--is-production=false', '--log=verbose', '--image-format=png'];
  const result = run(process.execPath, [cli, 'render', 'index.tsx', id, destination, ...common, ...extra]);
  const log = result.stdout.toString() + result.stderr.toString();
  assert.doesNotMatch(log, /Usage event sent successfully/i);
  console.log(JSON.stringify({composition: id, destination, reportedUsageEvent: false}));
}

function probe(file) {
  return JSON.parse(run('ffprobe', ['-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', file]).stdout.toString());
}

const videoFile = path.join(output, 'phase0.mp4');
render('Phase0', videoFile, ['--codec=h264', '--color-space=bt709', '--pixel-format=yuv420p']);
const {streams, format} = probe(videoFile);
const video = streams.find(stream => stream.codec_type === 'video');
const measured = {
  width: video.width, height: video.height, duration: Number(format.duration),
  fps: video.avg_frame_rate, nominalFps: video.r_frame_rate, frames: Number(video.nb_read_frames),
  codec: video.codec_name, pixelFormat: video.pix_fmt, color: video.color_space,
  primaries: video.color_primaries, transfer: video.color_transfer, range: video.color_range,
};
assert.deepEqual(measured, {width: 1080, height: 1920, duration: 3, fps: '30/1', nominalFps: '30/1',
  frames: 90, codec: 'h264', pixelFormat: 'yuv420p', color: 'bt709', primaries: 'bt709', transfer: 'bt709', range: 'tv'});
console.log(JSON.stringify({video: measured}));

const alphaDir = path.join(output, 'rgba');
render('Phase0Alpha', alphaDir, ['--sequence', '--disable-shared-memory-capture']);
const frames = readdirSync(alphaDir).filter(name => /\.png$/i.test(name)).sort();
assert.equal(frames.length, 90);
const samples = [frames[0], frames.at(-1)].map(name => {
  const file = path.join(alphaDir, name);
  const [png] = probe(file).streams;
  assert.deepEqual([png.width, png.height, png.codec_name, png.pix_fmt], [1080, 1920, 'png', 'rgba']);
  const pixels = run('ffmpeg', ['-v', 'error', '-i', file, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', 'pipe:1']).stdout;
  assert.equal(pixels.length, 1080 * 1920 * 4);
  const background = pixels[(20 * 1080 + 20) * 4 + 3];
  const patch = pixels[(1000 * 1080 + 150) * 4 + 3];
  assert.equal(background, 0);
  assert.ok(patch >= 126 && patch <= 130, 'Unexpected semitransparent alpha ' + patch);
  return {frame: name, background, patch};
});
console.log(JSON.stringify({pngFrames: frames.length, pixelFormat: 'rgba', samples, output}));
