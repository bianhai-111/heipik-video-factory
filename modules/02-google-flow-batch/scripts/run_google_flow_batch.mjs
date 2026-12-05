#!/usr/bin/env node
/**
 * VideoFactory · Google Flow 网页端零Token轮询批量出片脚本 (run_google_flow_batch.mjs)
 * -------------------------------------------------------------------------------
 * 核心省 Token & 零爆内存设计：
 *   1. 后台静默直连本机已登录的持久化 Chrome (`http://127.0.0.1:9322`，绝不新开第二个 Chrome，内存仅 ~20 MB，绝不弹窗抢焦点！)；
 *   2. 读取 `ai_video_shots.json`，本地自动填提示词 -> 触发生成 -> 本地静默轮询等出片
 *      -> 自动收集新生成的 mp4 并下载到本地 `out_dir` -> 自动调用 `make_contact_sheet.py` 拼 1 张验收联系表！
 *   3. 彻底消灭过去大模型调用 `chrome-devtools` MCP 来回点击等待的 30–60 轮空转 Token！
 *   4. 严格只用 Google AI Pro/Ultra 网页端自带免费额度（零真钱 API 扣费）。
 *
 * 用法：
 *   node run_google_flow_batch.mjs --shots ai_video_shots.json --out-dir ./real_assets/flow_clips [--project-url https://flow.google.com/...] [--timeout-sec 300]
 *
 * ai_video_shots.json 示例：
 *   [
 *     { "shot_id": "flow_01_office", "flow_prompt_en": "Cinematic handheld 9:16 vertical ...", "aspect": "9:16" }
 *   ]
 */
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { execSync, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';

const __HERE = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(process.env.REMOTION_PKG_JSON || path.resolve(process.cwd(), 'package.json'));
const WebSocket = require('ws');

const CDP_HOST = 'http://127.0.0.1:9322';
const ENSURE_CHROME = path.join(__HERE, 'ensure_chrome_ops.sh');
const SHEET_SCRIPT = process.env.CONTACT_SHEET_SCRIPT || path.resolve(__HERE, '../../06-remotion-safe-starter/scripts/make_contact_sheet.py');

function parseArgs(argv) {
  const out = { timeoutSec: 300, pollSec: 8, dryRun: false };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === '--shots') out.shots = argv[++i];
    else if (k === '--out-dir') out.outDir = argv[++i];
    else if (k === '--project-url') out.projectUrl = argv[++i];
    else if (k === '--timeout-sec') out.timeoutSec = Number(argv[++i]);
    else if (k === '--dry-run') out.dryRun = true;
  }
  if (!out.shots || !out.outDir) {
    console.error('Usage: node run_google_flow_batch.mjs --shots <ai_video_shots.json> --out-dir <dir> [--project-url <url>] [--dry-run]');
    process.exit(1);
  }
  return out;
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

async function ensureChromeReady() {
  try {
    return await httpGetJson(`${CDP_HOST}/json/list`);
  } catch {
    if (fs.existsSync(ENSURE_CHROME)) {
      execSync(`bash "${ENSURE_CHROME}"`, { stdio: 'inherit' });
      await new Promise((r) => setTimeout(r, 2500));
      return await httpGetJson(`${CDP_HOST}/json/list`);
    }
    throw new Error('Chrome Beta CDP 9322 not reachable');
  }
}

class CDPClient {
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
  async connect() {
    await new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.wsUrl, { maxPayload: 64 * 1024 * 1024 });
      this.ws.once('open', resolve);
      this.ws.once('error', reject);
      this.ws.on('message', (buf) => {
        const msg = JSON.parse(buf.toString());
        if (msg.id && this.pending.has(msg.id)) {
          const { res, rej } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) rej(new Error(msg.error.message || JSON.stringify(msg.error)));
          else res(msg.result);
        } else if (msg.method && this.listeners.has(msg.method)) {
          for (const fn of this.listeners.get(msg.method)) {
            try { fn(msg.params || {}); } catch {}
          }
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
  async eval(fnBody) {
    const r = await this.send('Runtime.evaluate', {
      expression: `(${fnBody})()`,
      awaitPromise: true,
      returnByValue: true,
    });
    if (r.exceptionDetails) {
      throw new Error(r.exceptionDetails.text || JSON.stringify(r.exceptionDetails));
    }
    return r.result?.value;
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

async function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function main() {
  const args = parseArgs(process.argv);
  const raw = JSON.parse(fs.readFileSync(args.shots, 'utf-8'));
  const shots = Array.isArray(raw) ? raw : (raw.ai_video_shots || raw.shots || []);
  if (!shots.length) {
    console.log(JSON.stringify({ status: 'EMPTY', downloaded: [] }));
    return;
  }
  fs.mkdirSync(args.outDir, { recursive: true });

  const targets = await ensureChromeReady();
  let page = targets.find((t) => t.type === 'page' && (t.url || '').includes('flow.google.com'));
  if (!page) {
    const targetUrl = args.projectUrl || 'https://flow.google.com/';
    // 严格通过浏览器级 WS 在后台静默开页（background: true），绝不弹窗抢占桌面焦点！
    const ver = await httpGetJson(`${CDP_HOST}/json/version`);
    const bcdp = new CDPClient(ver.webSocketDebuggerUrl);
    await bcdp.connect();
    const created = await bcdp.send('Target.createTarget', { url: targetUrl, background: true });
    bcdp.close();
    await sleep(4500);
    const after = await httpGetJson(`${CDP_HOST}/json/list`);
    page = after.find((t) => t.id === created.targetId) || after.find((t) => t.type === 'page' && (t.url || '').includes('flow.google.com'));
  }

  const cdp = new CDPClient(page.webSocketDebuggerUrl);
  await cdp.connect();
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Network.enable');
  await cdp.send('Emulation.setFocusEmulationEnabled', { enabled: true }).catch(() => {});
  // Capture signed Flow CDN video URLs directly from Chrome network layer (works with 2026+ Flow thumbnail UI!)
  const cdnVideoUrls = new Map();
  const recordCdn = (url) => {
    if (!url || !url.includes('flow-content.google/video/')) return;
    const m = url.match(/flow-content\.google\/video\/([a-zA-Z0-9_-]+)/);
    if (m) cdnVideoUrls.set(m[1], url);
  };
  cdp.on('Network.requestWillBeSent', (p) => recordCdn(p?.request?.url));
  cdp.on('Network.responseReceived', (p) => recordCdn(p?.response?.url));
  // Direct downloads cleanly into args.outDir!
  await cdp.send('Browser.setDownloadBehavior', {
    behavior: 'allow',
    downloadPath: path.resolve(args.outDir),
  }).catch(() => {});

  if (args.projectUrl && !(page.url || '').startsWith(args.projectUrl)) {
    await cdp.send('Page.navigate', { url: args.projectUrl });
    await sleep(4500);
  } else if ((page.url || '').includes('/edit/')) {
    // Go back from clip editor to project timeline/prompt view
    const baseProj = page.url.split('/edit/')[0];
    await cdp.send('Page.navigate', { url: baseProj });
    await sleep(3500);
  }

  const probe = await cdp.eval(`() => {
    const box = document.querySelector('[role="textbox"], textarea');
    const vids = [...document.querySelectorAll('video')].map(v => v.currentSrc || v.src).filter(Boolean);
    return { url: location.href, hasTextbox: !!box, existingVideos: vids.length };
  }`);

  if (args.dryRun) {
    console.log(JSON.stringify({ status: 'DRY_RUN_OK', probe, shotsCount: shots.length }, null, 2));
    cdp.close();
    return;
  }

  // Snapshot existing video URLs, CDN IDs, and /edit/ links before submitting new shots
  const seenUrls = new Set(
    await cdp.eval(`() => [...document.querySelectorAll('video')].map(v => v.currentSrc || v.src).filter(Boolean)`)
  );
  const seenEditHrefs = new Set(
    await cdp.eval(`() => [...document.querySelectorAll('a[href*="/edit/"]')].map(a => a.href).filter(Boolean)`)
  );
  const seenCdnIds = new Set([...cdnVideoUrls.keys()]);

  const submitted = [];
  for (const shot of shots) {
    const sid = shot.shot_id || shot.id || `flow_${submitted.length + 1}`;
    const prompt = shot.flow_prompt_en || shot.prompt_en || shot.prompt || '';
    if (!prompt.trim()) continue;

    // Focus multiline prompt textbox, clear, insert prompt via CDP Input.insertText (works with Slate/ProseMirror!)
    const focused = await cdp.eval(`() => {
      const el =
        document.querySelector('[role="textbox"][aria-multiline="true"]') ||
        document.querySelector('[contenteditable="true"][role="textbox"]') ||
        [...document.querySelectorAll('[role="textbox"], textarea')].pop();
      if (!el) return false;
      el.focus();
      if (el.tagName === 'TEXTAREA') {
        el.value = '';
      } else {
        document.execCommand('selectAll', false, null);
        document.execCommand('delete', false, null);
      }
      return true;
    }`);
    if (!focused) {
      throw new Error(`Google Flow prompt box not found on ${probe.url} — ensure a Flow project page is open.`);
    }
    await cdp.send('Input.insertText', { text: prompt });
    await sleep(700);

    // Click the ACTUAL generate button (开始生成 / arrow_forward / Generate — NEVER sidebar 创建集合/创建工具!)
    const clicked = await cdp.eval(`() => {
      const btns = [...document.querySelectorAll('button')];
      const submit =
        btns.find(b => {
          const t = (b.innerText || '') + ' ' + (b.getAttribute('aria-label') || '');
          return !b.disabled && /(开始生成|arrow_forward|Generate)/i.test(t) && !/(集合|工具|项目|Collection|Tool|Project)/i.test(t);
        }) ||
        btns.find(b => {
          const t = (b.innerText || '') + ' ' + (b.getAttribute('aria-label') || '');
          return !b.disabled && /(生成|Send|Submit)/i.test(t) && !/(集合|工具|项目|Collection|Tool|Project|AI)/i.test(t);
        });
      if (submit) { submit.click(); return true; }
      return false;
    }`);
    if (!clicked) {
      await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
      await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
    }
    submitted.push({ shot_id: sid, prompt_head: prompt.slice(0, 60) });
    console.error(`[FlowBatch] Submitted ${sid} (${submitted.length}/${shots.length})`);
    await sleep(2200);
  }

  // Local silent wait for new <video> OR signed flow-content.google/video CDN URLs (ZERO LLM token burn!)
  const downloadDirect = (url, outMp4) => {
    const r = spawnSync('curl', ['-fsSL', '-o', outMp4, url], { encoding: 'utf-8' });
    return r.status === 0 && fs.existsSync(outMp4) && fs.statSync(outMp4).size > 100 * 1024;
  };

  const deadline = Date.now() + args.timeoutSec * 1000;
  const collected = [];
  const downloadedIds = new Set();
  const visitedEdits = new Set();

  while (Date.now() < deadline && collected.length < submitted.length) {
    await sleep(args.pollSec * 1000);

    // Path A: Direct signed CDN URLs captured passively from Network events
    for (const [vid, url] of cdnVideoUrls.entries()) {
      if (seenCdnIds.has(vid) || downloadedIds.has(vid)) continue;
      const idx = collected.length;
      const sid = submitted[idx]?.shot_id || `flow_${idx + 1}`;
      const outMp4 = path.join(path.resolve(args.outDir), `${sid}.mp4`);
      if (downloadDirect(url, outMp4)) {
        downloadedIds.add(vid);
        collected.push({ shot_id: sid, path: outMp4, cdn_id: vid, size_kb: Math.round(fs.statSync(outMp4).size / 1024) });
        console.error(`[FlowBatch] Downloaded via CDN ${sid} -> ${outMp4} (${collected[collected.length - 1].size_kb} KB)`);
      }
    }
    if (collected.length >= submitted.length) break;

    // Path B: Legacy inline <video> elements on project page
    const cur = await cdp.eval(`() => [...document.querySelectorAll('video')].map(v => ({
      src: v.currentSrc || v.src || '', w: v.videoWidth || 0, h: v.videoHeight || 0
    })).filter(x => x.src && x.src.startsWith('http') && x.w >= 480)`);
    for (const v of cur) {
      if (!seenUrls.has(v.src)) {
        seenUrls.add(v.src);
        const idx = collected.length;
        const sid = submitted[idx]?.shot_id || `flow_${idx + 1}`;
        const outMp4 = path.join(path.resolve(args.outDir), `${sid}.mp4`);
        const b64 = await cdp.eval(`async () => {
          const r = await fetch(${JSON.stringify(v.src)});
          const buf = await r.arrayBuffer();
          let bin = '';
          const u = new Uint8Array(buf);
          const chunk = 0x8000;
          for (let i = 0; i < u.length; i += chunk) {
            bin += String.fromCharCode.apply(null, u.subarray(i, i + chunk));
          }
          return btoa(bin);
        }`);
        fs.writeFileSync(outMp4, Buffer.from(b64, 'base64'));
        collected.push({ shot_id: sid, path: outMp4, w: v.w, h: v.h, size_kb: Math.round(fs.statSync(outMp4).size / 1024) });
        console.error(`[FlowBatch] Downloaded ${sid} -> ${outMp4} (${v.w}x${v.h})`);
      }
    }
    if (collected.length >= submitted.length) break;

    // Path C: 2026+ Flow thumbnail grid -> click new completed /edit/ links to trigger CDN stream URLs automatically!
    const newEdits = await cdp.eval(`() => [...document.querySelectorAll('a[href*="/edit/"]')].map(a => a.href).filter(Boolean)`);
    const pendingEdits = newEdits.filter((h) => !seenEditHrefs.has(h) && !visitedEdits.has(h));
    if (pendingEdits.length > 0 && pendingEdits.length + visitedEdits.size >= submitted.length) {
      for (const href of pendingEdits) {
        visitedEdits.add(href);
        await cdp.send('Page.navigate', { url: href });
        await sleep(5000);
        // Trigger play/download stream request if CDN URL hasn't fired yet
        await cdp.eval(`() => {
          const play = [...document.querySelectorAll('button')].find(b => /(播放|Play)/i.test((b.innerText || '') + ' ' + (b.getAttribute('aria-label') || '')));
          if (play) play.click();
        }`).catch(() => {});
        await sleep(2500);
        for (const [vid, url] of cdnVideoUrls.entries()) {
          if (seenCdnIds.has(vid) || downloadedIds.has(vid)) continue;
          const idx = collected.length;
          const sid = submitted[idx]?.shot_id || `flow_${idx + 1}`;
          const outMp4 = path.join(path.resolve(args.outDir), `${sid}.mp4`);
          if (downloadDirect(url, outMp4)) {
            downloadedIds.add(vid);
            collected.push({ shot_id: sid, path: outMp4, cdn_id: vid, size_kb: Math.round(fs.statSync(outMp4).size / 1024) });
            console.error(`[FlowBatch] Downloaded via /edit/ CDN ${sid} -> ${outMp4} (${collected[collected.length - 1].size_kb} KB)`);
          }
        }
        if (collected.length >= submitted.length) break;
      }
    }
  }

  cdp.close();

  // Auto-generate 1 single contact sheet of all downloaded Flow clips for 1-image LLM inspection!
  let sheetPath = null;
  if (collected.length > 0 && fs.existsSync(SHEET_SCRIPT)) {
    const outSheet = path.join(path.resolve(args.outDir), '_flow_clips_sheet.jpg');
    const r = spawnSync('python3', [
      SHEET_SCRIPT, '--videos', ...collected.map((c) => c.path),
      '--max-per-video', '3', '--out', outSheet, '--title', 'Google Flow 批量生成镜头抽帧验收表',
    ], { encoding: 'utf-8' });
    if (r.status === 0 && fs.existsSync(outSheet)) sheetPath = outSheet;
  }

  console.log(JSON.stringify({
    status: collected.length === submitted.length ? 'ALL_DONE' : 'PARTIAL',
    submitted: submitted.length,
    downloaded_count: collected.length,
    downloaded: collected,
    contact_sheet: sheetPath,
  }, null, 2));
}

main().catch((err) => {
  console.error(JSON.stringify({ status: 'ERROR', error: String(err) }));
  process.exit(2);
});
