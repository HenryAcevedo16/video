import puppeteer from '../phase0-downloads/hyperframes/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { buildChromeLaunchEnv } from '../phase0-downloads/hyperframes/node_modules/hyperframes/dist/chunk-ADJTWK3T.js';
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';

const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const root = path.resolve('e:/proyectos/redes/gemini-phase0-probes');
const tmpDir = mkdtempSync(path.join(root, 'pprobe3-'));
const home = path.join(tmpDir, 'home');
mkdirSync(home, { recursive: true });

async function testEnv(name, env, userDataDir) {
  const t0 = Date.now();
  let browser;
  console.log(`\n=== TEST: ${name} ===`);
  try {
    const opts = {
      executablePath: chrome,
      headless: true,
      pipe: true,
      timeout: 5000,
      protocolTimeout: 5000,
      dumpio: true,
      env,
      args: ['--no-first-run'],
    };
    if (userDataDir) opts.userDataDir = userDataDir;
    browser = await puppeteer.launch(opts);
    console.log(`PASS ${name} in ${Date.now() - t0}ms | ver=${await browser.version()}`);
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

await testEnv('A_filtered_processEnv', buildChromeLaunchEnv(process.env));
await testEnv('B_unfiltered_homeEnv_no_udd', { ...process.env, USERPROFILE: home, APPDATA: home, LOCALAPPDATA: home, TEMP: home, TMP: home });
await testEnv('C_unfiltered_homeEnv_with_udd', { ...process.env, USERPROFILE: home, APPDATA: home, LOCALAPPDATA: home, TEMP: home, TMP: home }, path.join(tmpDir, 'udd_c'));
await testEnv('D_filtered_homeEnv_with_udd', buildChromeLaunchEnv({ ...process.env, USERPROFILE: home, APPDATA: home, LOCALAPPDATA: home, TEMP: home, TMP: home }), path.join(tmpDir, 'udd_d'));
await testEnv('E_compare_missing_keys', (() => {
  const f = buildChromeLaunchEnv(process.env);
  console.log('Missing keys in buildChromeLaunchEnv:', Object.keys(process.env).filter(k => !(k in f)));
  return f;
})());

try { rmSync(tmpDir, { recursive: true, force: true }); } catch {}
