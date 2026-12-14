#!/usr/bin/env node
/**
 * Deterministic 30fps WebGL -> FFmpeg 1080p H.264/AAC MP4 Renderer.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import puppeteer from 'puppeteer-core';

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, v, i, arr) => {
    if (v.startsWith('--')) acc.push([v.slice(2), arr[i + 1] ?? 'true']);
    return acc;
  }, [])
);

const url = args.url || 'http://localhost:5173/';
const audioPath = args.audio;
const outMp4 = args.out || 'out/short_final.mp4';
const width = Number(args.width || 1080);
const height = Number(args.height || 1920);
const fps = Number(args.fps || 30);

if (!audioPath || !fs.existsSync(audioPath)) {
  throw new Error(`Audio file not found: ${audioPath}`);
}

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

const duration = Number(
  execFileSync('ffprobe', [
    '-v', 'error', '-show_entries', 'format=duration',
    '-of', 'default=noprint_wrappers=1:nokey=1', audioPath,
  ]).toString().trim()
);

fs.mkdirSync(path.dirname(path.resolve(outMp4)), { recursive: true });
const totalFrames = Math.round(duration * fps);

const browser = await puppeteer.launch({
  executablePath: findChrome(),
  headless: 'new',
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--use-gl=angle'],
});
const page = await browser.newPage();
await page.setViewport({ width, height, deviceScaleFactor: 1 });
await page.goto(url, { waitUntil: 'networkidle0' });

const ff = spawn('ffmpeg', [
  '-y', '-v', 'error',
  '-f', 'image2pipe', '-vcodec', 'png', '-r', String(fps), '-i', '-',
  '-i', audioPath,
  '-map', '0:v', '-map', '1:a',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '18',
  '-r', String(fps), '-c:a', 'copy',
  '-t', String(duration),
  '-movflags', '+faststart',
  outMp4,
], { stdio: ['pipe', 'ignore', 'inherit'] });

for (let i = 0; i < totalFrames; i++) {
  const t = i / fps;
  await page.evaluate((sec) => window.setTime(sec), t);
  const png = await page.screenshot({ type: 'png' });
  if (!ff.stdin.write(png)) {
    await new Promise((r) => ff.stdin.once('drain', r));
  }
  if ((i + 1) % 150 === 0 || i + 1 === totalFrames) {
    console.log(`Rendered ${i + 1}/${totalFrames} frames (${(((i + 1) / totalFrames) * 100).toFixed(0)}%)`);
  }
}

ff.stdin.end();
await new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error(`ffmpeg exit ${c}`)))));
await browser.close();

const mb = (fs.statSync(outMp4).size / 1048576).toFixed(2);
console.log(`DONE! ${outMp4} (${duration.toFixed(2)}s, ${width}x${height} @ ${fps}fps, ${mb} MB)`);
