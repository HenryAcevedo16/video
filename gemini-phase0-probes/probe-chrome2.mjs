import puppeteer from '../phase0-downloads/hyperframes/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { buildChromeLaunchEnv } from '../phase0-downloads/hyperframes/node_modules/hyperframes/dist/chunk-ADJTWK3T.js';
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';

const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const root = path.resolve('e:/proyectos/redes/gemini-phase0-probes');
const tmpDir = mkdtempSync(path.join(root, 'pprobe2-'));

async function testCase(name, { env, userDataDir, extraArgs = [], ignoreDefaultArgs = false }) {
  const t0 = Date.now();
  let browser;
  console.log(`\n=== TEST: ${name} ===`);
  try {
    const launchOpts = {
      executablePath: chrome,
      headless: true,
      pipe: true,
      timeout: 6000,
      protocolTimeout: 6000,
      dumpio: true,
      env,
      ignoreDefaultArgs,
      args: [
        '--disable-dev-shm-usage',
        '--enable-features=CanvasDrawElement',
        '--enable-webgl',
        '--ignore-gpu-blocklist',
        '--use-gl=angle',
        '--use-angle=swiftshader',
        '--enable-unsafe-swiftshader',
        '--font-render-hinting=none',
        '--disable-lcd-text',
        '--force-color-profile=srgb',
        '--force-device-scale-factor=1',
        '--window-size=64,112',
        '--disable-gpu-compositing',
        '--disable-partial-raster',
        ...extraArgs,
      ],
    };
    if (userDataDir) launchOpts.userDataDir = userDataDir;
    browser = await puppeteer.launch(launchOpts);
    const ver = await browser.version();
    console.log(`PASS ${name} in ${Date.now() - t0}ms | ver=${ver}`);
  } catch (err) {
    console.error(`FAIL ${name} in ${Date.now() - t0}ms:`, err.message);
  } finally {
    if (browser) {
      const pid = browser.process()?.pid;
      await Promise.race([browser.close().catch(() => {}), new Promise(r => setTimeout(r, 1000))]);
      if (pid) spawnSync('taskkill', ['/PID', String(pid), '/T', '/F'], { stdio: 'ignore', windowsHide: true });
    }
  }
}

const home = path.join(tmpDir, 'home');
mkdirSync(home, { recursive: true });
const customEnv = {
  ...process.env,
  USERPROFILE: home,
  APPDATA: home,
  LOCALAPPDATA: home,
  TEMP: home,
  TMP: home,
};
const filteredEnv = buildChromeLaunchEnv(customEnv);

await testCase('1_no_userDataDir_processEnv', { env: process.env });
await testCase('2_no_userDataDir_filteredEnv', { env: filteredEnv });
await testCase('3_with_marker_and_gpu_mem', {
  env: filteredEnv,
  extraArgs: ['--force-gpu-mem-available-mb=15951', '--disk-cache-size=268435456', '--hyperframes-owned-browser'],
});
await testCase('4_with_full_hf_disable_features', {
  env: filteredEnv,
  extraArgs: [
    '--disable-features=AudioServiceOutOfProcess,IsolateOrigins,site-per-process,Translate,BackForwardCache,IntensiveWakeUpThrottling',
    '--force-gpu-mem-available-mb=15951',
    '--disk-cache-size=268435456',
    '--hyperframes-owned-browser',
  ],
});

try { rmSync(tmpDir, { recursive: true, force: true }); } catch {}
