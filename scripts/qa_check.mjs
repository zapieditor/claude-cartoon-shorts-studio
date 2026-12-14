#!/usr/bin/env node
/**
 * Automated Headless-Chrome WebGL Visual QA Checker.
 * Captures evenly spaced beat screenshots, verifies 0 console/WebGL errors,
 * and reports PASS / FAIL for review before final render.
 */
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, v, i, arr) => {
    if (v.startsWith('--')) acc.push([v.slice(2), arr[i + 1] ?? 'true']);
    return acc;
  }, [])
);

const url = args.url || 'http://localhost:5173/';
const timingsPath = args.timings;
const width = Number(args.width || 1080);
const height = Number(args.height || 1920);
const outDir = args.out || 'qa/pass1';
const samples = Number(args.samples || 10);

const findChrome = () => {
  const candidates = [
    process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium-browser',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ].filter(Boolean);
  const found = candidates.find((p) => fs.existsSync(p));
  if (!found) throw new Error('Chrome/Chromium not found. Set CHROME_PATH env variable.');
  return found;
};

fs.mkdirSync(outDir, { recursive: true });
const duration = timingsPath && fs.existsSync(timingsPath)
  ? Number(JSON.parse(fs.readFileSync(timingsPath, 'utf8')).duration || 45)
  : Number(args.duration || 45);

const browser = await puppeteer.launch({
  executablePath: findChrome(),
  headless: 'new',
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--use-gl=angle'],
});

const page = await browser.newPage();
await page.setViewport({ width, height, deviceScaleFactor: 1 });

const errors = [];
page.on('console', (msg) => {
  if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
});
page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));

await page.goto(url, { waitUntil: 'networkidle0' });

const hasSetTime = await page.evaluate(() => typeof window.setTime === 'function');
if (!hasSetTime) {
  errors.push('Missing deterministic window.setTime(t) API on page.');
}

for (let i = 0; i < samples; i++) {
  const t = Number(((i + 0.5) * (duration / samples)).toFixed(2));
  if (hasSetTime) {
    await page.evaluate((sec) => window.setTime(sec), t);
  }
  const pngPath = path.join(outDir, `beat_${String(i + 1).padStart(2, '0')}_${t.toFixed(1)}s.png`);
  await page.screenshot({ path: pngPath, type: 'png' });
}

await browser.close();

console.log(`Captured ${samples} QA frames -> ${outDir} (${width}x${height})`);
console.log(`Console/WebGL errors: ${errors.length}`);
if (errors.length > 0) {
  errors.forEach((e) => console.error('  FAIL:', e));
  console.log('RESULT: FAIL');
  process.exit(1);
}
console.log('RESULT: PASS');
