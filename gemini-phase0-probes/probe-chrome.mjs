import puppeteer from '../phase0-downloads/hyperframes/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';

const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const root = path.resolve('e:/proyectos/redes/gemini-phase0-probes');
const tmpDir = mkdtempSync(path.join(root, 'pprobe-'));

async function testLaunch(name, opts) {
  const userDataDir = path.join(tmpDir, name.replace(/[^a-z0-9_-]/gi, '_'));
  mkdirSync(userDataDir, { recursive: true });
  const t0 = Date.now();
  let browser;
  console.log(`\n=== TEST: ${name} ===`);
  try {
    browser = await puppeteer.launch({
      executablePath: chrome,
      userDataDir,
      timeout: 10000,
      protocolTimeout: 10000,
      dumpio: true,
      ...opts,
    });
    const ver = await browser.version();
    const page = await browser.newPage();
    await page.setContent('<div style="width:64px;height:64px;background:rgba(208,96,32,0.5)">hi</div>');
    const shot = await page.screenshot({ type: 'png', omitBackground: true });
    console.log(`PASS ${name} in ${Date.now() - t0}ms | ver=${ver} | pngBytes=${shot.length}`);
  } catch (err) {
    console.error(`FAIL ${name} in ${Date.now() - t0}ms:`, err.message);
  } finally {
    if (browser) {
      const pid = browser.process()?.pid;
      await Promise.race([browser.close().catch(() => {}), new Promise(r => setTimeout(r, 1500))]);
      if (pid) spawnSync('taskkill', ['/PID', String(pid), '/T', '/F'], { stdio: 'ignore', windowsHide: true });
    }
  }
}

const hfCoreArgs = [
  '--disable-dev-shm-usage',
  '--enable-features=CanvasDrawElement',
  '--enable-webgl',
  '--ignore-gpu-blocklist',
  '--use-gl=angle',
  '--use-angle=swiftshader',
  '--font-render-hinting=none',
  '--disable-lcd-text',
  '--force-color-profile=srgb',
  '--force-device-scale-factor=1',
  '--window-size=64,112',
  '--disable-background-timer-throttling',
  '--disable-backgrounding-occluded-windows',
  '--disable-renderer-backgrounding',
  '--disable-background-media-suspend',
  '--disable-breakpad',
  '--disable-component-extensions-with-background-pages',
  '--disable-default-apps',
  '--disable-extensions',
  '--disable-hang-monitor',
  '--disable-ipc-flooding-protection',
  '--disable-popup-blocking',
  '--disable-sync',
  '--disable-component-update',
  '--disable-domain-reliability',
  '--disable-print-preview',
  '--no-pings',
  '--disable-features=AudioServiceOutOfProcess,IsolateOrigins,site-per-process,Translate,BackForwardCache,IntensiveWakeUpThrottling',
  '--autoplay-policy=no-user-gesture-required',
  '--disable-gpu-compositing',
  '--disable-partial-raster',
  '--disable-gpu',
];

await testLaunch('ws_minimal', { headless: true, pipe: false, args: ['--no-first-run'] });
await testLaunch('pipe_minimal', { headless: true, pipe: true, args: ['--no-first-run'] });
await testLaunch('pipe_hf_args', { headless: true, pipe: true, args: hfCoreArgs });
await testLaunch('ws_hf_args', { headless: true, pipe: false, args: hfCoreArgs });

try { rmSync(tmpDir, { recursive: true, force: true }); } catch {}
