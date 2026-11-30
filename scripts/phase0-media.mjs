import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const directory = mkdtempSync(path.join(root, 'phase0-media-'));
const ffmpeg = process.env.PHASE0_FFMPEG || 'ffmpeg';
const ffprobe = process.env.PHASE0_FFPROBE || 'ffprobe';
const results = {};

function run(program, args, input) {
  console.log(JSON.stringify({ command: program, cwd: directory, args }));
  const result = spawnSync(program, args, { cwd: directory, input, timeout: 30000 });
  if (result.error || result.status !== 0) {
    throw new Error(result.error?.message || result.stderr.toString().trim() || `exit ${result.status}`);
  }
  return result.stdout;
}

function media(args, input) {
  return run(ffmpeg, ['-hide_banner', '-loglevel', 'error', '-filter_complex_threads', '1', '-filter_threads', '1', ...args], input);
}

function requireEvidence(condition, message) {
  if (!condition) throw new Error(message);
}

function check(name, test) {
  try {
    results[name] = { ok: true, ...test() };
  } catch (error) {
    results[name] = { ok: false, error: error.message };
  }
}

function rgba(file) {
  return media(['-i', file, '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', 'pipe:1']);
}

try {
  for (const [kind, required] of Object.entries({
    encoders: ['png', 'libx264', 'aac', 'pcm_s16le', 'prores_ks', 'ffv1', 'libvpx-vp9'],
    decoders: ['png', 'h264', 'aac', 'pcm_s16le', 'prores', 'ffv1', 'libvpx-vp9'],
    filters: ['overlay', 'xfade', 'concat', 'zscale', 'scale', 'format', 'trim', 'setpts', 'fps', 'atrim',
      'aresample', 'adelay', 'anullsrc', 'amix', 'sidechaincompress', 'acrossfade', 'loudnorm', 'ebur128', 'ass', 'alphaextract'],
  })) {
    check(kind, () => {
      const listing = run(ffmpeg, ['-hide_banner', `-${kind}`]).toString();
      const available = listing.split(/\r?\n/).map(line => line.trim().split(/\s+/)[1]);
      return { present: required.filter(name => available.includes(name)), missing: required.filter(name => !available.includes(name)) };
    });
    if (results[kind].missing?.length) results[kind].ok = false;
  }

  const pixels = Buffer.alloc(64 * 112 * 4);
  for (let offset = 0; offset < pixels.length; offset += 4) {
    pixels.set([208, 96, 32, [0, 128, 255][Math.floor((offset / 4 % 64) / 22)]], offset);
  }
  check('png_straight_alpha', () => {
    media(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '64x112', '-i', 'pipe:0', '-frames:v', '1', '-update', '1', 'layer.png'], pixels);
    requireEvidence(rgba('layer.png').equals(pixels), 'PNG did not preserve the RGBA bytes');
    const samples = {};
    for (const background of ['white', 'black']) {
      const decoded = media(['-f', 'lavfi', '-i', `color=${background}:s=64x112:r=30,format=rgb24`, '-i', 'layer.png',
        '-filter_complex', '[0:v][1:v]overlay=format=rgb:alpha=straight', '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1']);
      const sample = [...decoded.subarray(32 * 3, 33 * 3)];
      const base = background === 'white' ? 255 : 0;
      const intended = [208, 96, 32].map(channel => (channel * 128 + base * 127) / 255);
      requireEvidence(sample.length === 3 && sample.every((channel, index) => Math.abs(channel - intended[index]) <= 2), `Unexpected alpha blend on ${background}`);
      samples[background] = sample;
    }
    return { rgba_exact: true, samples };
  });

  check('ffv1_rgba', () => {
    media(['-i', 'layer.png', '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'bgra', 'layer.mkv']);
    requireEvidence(rgba('layer.mkv').equals(pixels), 'FFV1 did not preserve the RGBA bytes');
    return { rgba_exact: true };
  });

  check('prores_4444_alpha', () => {
    media(['-i', 'layer.png', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', 'layer.mov']);
    const decoded = rgba('layer.mov');
    const alpha = [3, 32 * 4 + 3, 63 * 4 + 3].map(offset => decoded[offset]);
    requireEvidence(alpha[0] <= 2 && Math.abs(alpha[1] - 128) <= 2 && alpha[2] >= 253, 'ProRes did not preserve the sampled alpha levels');
    return { alpha };
  });

  check('xfade_color_av_aac', () => {
    const frames = 45;
    const offsetSamples = 24000;
    const sampleCount = 72000;
    const inputA = 'color=red:s=64x112:r=30:d=1,format=gbrp';
    const inputB = 'color=blue:s=64x112:r=30:d=1,format=gbrp';
    const video = '[0:v][1:v]xfade=transition=fade:duration=0.5:offset=0.5,'
      + 'zscale=matrixin=gbr:transferin=iec61966-2-1:primariesin=709:rangein=full:matrix=709:transfer=709:primaries=709:range=limited,format=yuv420p[v]';
    const audio = `[2:a]adelay=${offsetSamples}S:all=1,apad,atrim=end_sample=${sampleCount}[a]`;
    media(['-f', 'lavfi', '-i', inputA, '-f', 'lavfi', '-i', inputB, '-f', 'lavfi', '-i', 'sine=f=1000:r=48000:d=0.1',
      '-filter_complex', `${video};${audio}`, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264',
      '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
      '-c:a', 'aac', 'probe.mp4']);
    const probe = JSON.parse(run(ffprobe, ['-v', 'error', '-count_frames', '-show_streams', '-of', 'json', 'probe.mp4']));
    const picture = probe.streams.find(stream => stream.codec_type === 'video');
    const sound = probe.streams.find(stream => stream.codec_type === 'audio');
    requireEvidence(Number(picture.nb_read_frames) === frames && picture.avg_frame_rate === '30/1' && picture.duration === '1.500000', 'Unexpected output frame count, rate or duration');
    requireEvidence(picture.pix_fmt === 'yuv420p' && picture.color_space === 'bt709' && picture.color_range === 'tv'
      && picture.color_transfer === 'bt709' && picture.color_primaries === 'bt709', 'Incorrect output color tags');
    const packets = JSON.parse(run(ffprobe, ['-v', 'error', '-select_streams', 'a:0', '-read_intervals', '%+#1', '-show_packets', '-of', 'json', 'probe.mp4']));
    const first = packets.packets[0];
    const pcm = media(['-i', 'probe.mp4', '-map', '0:a:0', '-c:a', 'pcm_s16le', '-f', 's16le', 'pipe:1']);
    let onset = -1;
    for (let index = 0; index < pcm.length / 2; index++) {
      if (Math.abs(pcm.readInt16LE(index * 2)) > 1000) {
        onset = index;
        break;
      }
    }
    requireEvidence(sound.sample_rate === '48000' && sound.duration_ts === sampleCount && onset >= 0 && Math.abs(onset - offsetSamples) <= 240, 'AAC decoded tone missed the sample window');
    return { videoFrames: frames, audioDurationSamples: sound.duration_ts, decodedSamples: pcm.length / 2,
      firstAudioPts: first.pts, firstAudioPacketSideData: first.side_data_list, expectedOnset: offsetSamples, decodedOnset: onset };
  });

  check('poc_transition_frame_count', () => {
    const sources = [['red', '5.5'], ['blue', '5.5'], ['lime', '5']].flatMap(([color, duration]) =>
      ['-f', 'lavfi', '-i', `color=${color}:s=64x112:r=30:d=${duration},format=gbrp`]);
    const graph = '[0:v][1:v]xfade=transition=slideleft:duration=0.5:offset=5[first];'
      + '[first][2:v]xfade=transition=fade:duration=0.5:offset=10[out]';
    const frames = media([...sources, '-filter_complex', graph, '-map', '[out]', '-f', 'framemd5', 'pipe:1'])
      .toString().split(/\r?\n/).filter(line => /^\s*0,/.test(line));
    requireEvidence(frames.length === 450, `Expected 450 frames, got ${frames.length}`);
    const hash = index => frames[index].split(',').at(-1).trim();
    requireEvidence(hash(0) === hash(149) && hash(165) === hash(299) && hash(315) === hash(449)
      && hash(0) !== hash(165) && hash(165) !== hash(315), 'Unexpected scene boundaries');
    return { frames: frames.length, secondOffsetSeconds: 10 };
  });
} finally {
  // Remove only files created beneath the freshly allocated probe directory.
  if (path.dirname(directory) !== path.resolve(root) || !path.basename(directory).startsWith('phase0-media-')) {
    throw new Error(`Unexpected probe directory: ${directory}`);
  }
  rmSync(directory, { recursive: true });
}

console.log(JSON.stringify(results, null, 2));
if (Object.values(results).some(result => !result.ok)) process.exitCode = 2;
