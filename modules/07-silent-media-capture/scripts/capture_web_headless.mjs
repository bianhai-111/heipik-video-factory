#!/usr/bin/env node
/**
 * VideoFactory v3.0 · 100% Invisible Headless Web Recorder & Screenshotter (capture_web_headless.mjs)
 * ---------------------------------------------------------------------------------------------------
 * Launches an isolated, completely invisible `--headless=new` Chrome process on a random free port:
 *   - ZERO visible windows ever pop onto your desktop!
 *   - ZERO focus stealing!
 *   - ZERO interference with your logged-in Chrome profile!
 *   - Auto-terminates the headless Chrome process and wipes its temp directory on exit.
 *
 * Dependencies: Node.js + `ws` package (resolved via REMOTION_PKG_JSON or ./package.json) + ffmpeg + local Chrome.
 *
 * Usage:
 *   node capture_web_headless.mjs --url "https://example.com" --out demo.mp4 --duration 8 --scroll
 *   node capture_web_headless.mjs --url "https://example.com" --screenshot page.png --width 1280 --height 800
 */

import fs from 'node:fs';
import os from 'node:os';
import net from 'node:net';
import path from 'node:path';
import http from 'node:http';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';

const require = createRequire(process.env.REMOTION_PKG_JSON || path.resolve(process.cwd(), 'package.json'));
const WebSocket = require('ws');

const CHROME_CANDIDATES = [
  process.env.CHROME_BIN || '',
  '/Applications/Google Chrome Beta.app/Contents/MacOS/Google Chrome Beta',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
].filter(Boolean);

function parseArgs(argv) {
  const out = {
    url: '',
    out: '',
    screenshot: '',
    duration: 7,
    width: 1280,
    height: 720,
    waitSec: 2.5,
    scroll: false,
    scrollPx: 1400,
    dpr: 2,
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === '--url') out.url = argv[++i] || '';
    else if (k === '--out') out.out = argv[++i] || '';
    else if (k === '--screenshot') out.screenshot = argv[++i] || '';
    else if (k === '--duration') out.duration = Math.max(1, Number(argv[++i]) || 7);
    else if (k === '--width') out.width = Number(argv[++i]) || 1280;
    else if (k === '--height') out.height = Number(argv[++i]) || 720;
    else if (k === '--wait') out.waitSec = Number(argv[++i]) || 2.5;
    else if (k === '--scroll') out.scroll = true;
    else if (k === '--scroll-px') out.scrollPx = Number(argv[++i]) || 1400;
    else if (k === '--dpr') out.dpr = Number(argv[++i]) || 2;
  }
  if (!out.url || (!out.out && !out.screenshot)) {
    console.error('Usage: node capture_web_headless.mjs --url <URL> (--out <clip.mp4> [--duration 7] [--scroll] | --screenshot <out.png>) [--width 1280] [--height 720]');
    process.exit(1);
  }
  return out;
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, '127.0.0.1', () => {
      const port = srv.address().port;
      srv.close(() => resolve(port));
    });
    srv.on('error', reject);
  });
}

function httpGetJson(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      let data = '';
      res.on('data', (c) => (data += c));
      res.on('end', () => {
        try { resolve(JSON.parse(data)); } catch (e) { reject(e); }
      });
    }).on('error', reject);
  });
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

class CDP {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.id = 0;
    this.pending = new Map();
    this.listeners = new Map();
  }
  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(fn);
  }
  off(method, fn) {
    const arr = this.listeners.get(method);
    if (!arr) return;
    this.listeners.set(method, arr.filter((x) => x !== fn));
  }
  async connect() {
    await new Promise((res, rej) => {
      this.ws = new WebSocket(this.wsUrl, { maxPayload: 100 * 1024 * 1024 });
      this.ws.once('open', res);
      this.ws.once('error', rej);
      this.ws.on('message', (buf) => {
        let msg;
        try { msg = JSON.parse(buf.toString()); } catch { return; }
        if (msg.id && this.pending.has(msg.id)) {
          const { res: r, rej: j } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) j(new Error(msg.error.message || JSON.stringify(msg.error)));
          else r(msg.result);
        } else if (msg.method && this.listeners.has(msg.method)) {
          for (const fn of this.listeners.get(msg.method)) fn(msg.params || {});
        }
      });
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() {
    try { this.ws?.close(); } catch {}
  }
}

async function main() {
  const args = parseArgs(process.argv);
  const chromeBin = CHROME_CANDIDATES.find((p) => fs.existsSync(p));
  if (!chromeBin) throw new Error('Chrome/Chromium binary not found (set CHROME_BIN env var).');

  const port = await getFreePort();
  const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'vf_headless_cap_'));
  const profileDir = path.join(tmpRoot, 'profile');
  const framesDir = path.join(tmpRoot, 'frames');
  fs.mkdirSync(profileDir, { recursive: true });
  fs.mkdirSync(framesDir, { recursive: true });

  const chrome = spawn(chromeBin, [
    '--headless=new',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profileDir}`,
    `--window-size=${args.width},${args.height}`,
    '--mute-audio',
    '--hide-scrollbars',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-background-networking',
    '--disable-extensions',
    'about:blank',
  ], { stdio: 'ignore' });

  let cdp = null;
  try {
    let pages = null;
    for (let i = 0; i < 40; i++) {
      try {
        pages = await httpGetJson(`http://127.0.0.1:${port}/json/list`);
        if (Array.isArray(pages) && pages.find((p) => p.type === 'page')) break;
      } catch {}
      await sleep(200);
    }
    const page = (pages || []).find((p) => p.type === 'page');
    if (!page?.webSocketDebuggerUrl) throw new Error('Headless Chrome startup timed out');

    cdp = new CDP(page.webSocketDebuggerUrl);
    await cdp.connect();
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: args.width,
      height: args.height,
      deviceScaleFactor: args.screenshot ? args.dpr : 1,
      mobile: false,
    });

    await cdp.send('Page.navigate', { url: args.url });
    await sleep(Math.round(args.waitSec * 1000));

    if (args.screenshot) {
      const outPng = path.resolve(args.screenshot);
      fs.mkdirSync(path.dirname(outPng), { recursive: true });
      const shot = await cdp.send('Page.captureScreenshot', { format: 'png' });
      fs.writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
      console.log(JSON.stringify({ ok: true, mode: 'screenshot', out: outPng, width: args.width, height: args.height }));
    }

    if (args.out) {
      const outMp4 = path.resolve(args.out);
      fs.mkdirSync(path.dirname(outMp4), { recursive: true });
      let frameCount = 0;
      const onFrame = (params) => {
        frameCount++;
        const fn = path.join(framesDir, `f_${String(frameCount).padStart(5, '0')}.jpg`);
        fs.writeFileSync(fn, Buffer.from(params.data, 'base64'));
        cdp.send('Page.screencastFrameAck', { sessionId: params.sessionId }).catch(() => {});
      };
      cdp.on('Page.screencastFrame', onFrame);
      await cdp.send('Page.startScreencast', {
        format: 'jpeg',
        quality: 92,
        maxWidth: args.width,
        maxHeight: args.height,
        everyNthFrame: 1,
      });

      const durMs = Math.round(args.duration * 1000);
      if (args.scroll) {
        const steps = Math.max(20, Math.round(args.duration * 25));
        const stepMs = durMs / steps;
        for (let i = 1; i <= steps; i++) {
          const y = Math.round((args.scrollPx * i) / steps);
          await cdp.send('Runtime.evaluate', { expression: `window.scrollTo(0, ${y})` }).catch(() => {});
          await sleep(stepMs);
        }
      } else {
        await sleep(durMs);
      }

      await cdp.send('Page.stopScreencast').catch(() => {});
      cdp.off('Page.screencastFrame', onFrame);

      if (frameCount < 5) {
        const shot = await cdp.send('Page.captureScreenshot', { format: 'png' });
        const staticPng = path.join(framesDir, 'static.png');
        fs.writeFileSync(staticPng, Buffer.from(shot.data, 'base64'));
        execFileSync('ffmpeg', [
          '-y', '-loop', '1', '-i', staticPng,
          '-t', String(args.duration), '-vf', `scale=${args.width}:${args.height},fps=30`,
          '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p',
          outMp4,
        ], { stdio: 'ignore' });
      } else {
        const estFps = Math.max(8, Math.min(30, frameCount / args.duration));
        execFileSync('ffmpeg', [
          '-y', '-framerate', estFps.toFixed(2), '-i', path.join(framesDir, 'f_%05d.jpg'),
          '-vf', `scale=${args.width}:${args.height}:force_original_aspect_ratio=decrease,pad=${args.width}:${args.height}:(ow-iw)/2:(oh-ih)/2,fps=30`,
          '-t', String(args.duration),
          '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p',
          outMp4,
        ], { stdio: 'ignore' });
      }
      console.log(JSON.stringify({ ok: true, mode: 'video', out: outMp4, frames: frameCount, duration: args.duration }));
    }
  } finally {
    try { cdp?.close(); } catch {}
    try { chrome.kill('SIGTERM'); } catch {}
    await sleep(300);
    try { fs.rmSync(tmpRoot, { recursive: true, force: true }); } catch {}
  }
}

main().catch((e) => {
  console.error('[capture_web_headless ERROR]', e.message);
  process.exit(1);
});
