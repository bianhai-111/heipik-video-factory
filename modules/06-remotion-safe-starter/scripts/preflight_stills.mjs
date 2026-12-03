#!/usr/bin/env node
/**
 * VideoFactory 渲染前 10 秒静帧预检工具 (preflight_stills.mjs)
 * 在跑 6 分钟全片 MP4 渲染【之前】，复用单次 bundle + 单浏览器实例，
 * 10 秒内直出全片所有关键分镜的高清预览图，并可选叠加抖音真实 UI 安全区红框（避开顶 145px / 右 170px / 底 430px）！
 * 彻底消灭「全片渲完发现遮挡/换行又全片重渲」的时间与 Token 浪费，同时保证质量第一！
 *
 * 用法（在 motion-engine 目录下运行）：
 *   node ../pipeline/scripts/preflight_stills.mjs <CompositionId> <OutDir> <frames_csv> [--safe-zone]
 * 示例：
 *   node ../pipeline/scripts/preflight_stills.mjs GamesEp01Full /tmp/qa_pre 15,54,114,204,780,1500,3750 --safe-zone
 */
import path from 'path';
import fs from 'fs';
import { execSync } from 'child_process';
import { createRequire } from 'module';

const MOTION_ROOT = process.env.REMOTION_PROJECT_DIR || process.cwd();
const require = createRequire(path.join(MOTION_ROOT, 'package.json'));
const { bundle } = require('@remotion/bundler');
const { selectComposition, renderStill, openBrowser } = require('@remotion/renderer');

const CHROME_PATH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

async function main() {
  const args = process.argv.slice(2);
  const compId = args[0];
  const outDir = args[1];
  const framesArg = args[2];
  const drawSafeZone = args.includes('--safe-zone');

  if (!compId || !outDir || !framesArg) {
    console.error('Usage: node preflight_stills.mjs <CompId> <OutDir> <f1,f2,f3,...> [--safe-zone]');
    process.exit(1);
  }

  fs.mkdirSync(outDir, { recursive: true });
  const frames = framesArg.split(',').map((s) => parseInt(s.trim(), 10)).filter((n) => !Number.isNaN(n));

  const t0 = Date.now();
  console.log(`[Preflight] Bundling ${compId} (${frames.length} keyframes)...`);
  const serveUrl = await bundle({
    entryPoint: path.join(MOTION_ROOT, 'src/index.ts'),
    publicDir: path.join(MOTION_ROOT, 'public'),
  });

  const browser = await openBrowser('chrome', {
    browserExecutable: CHROME_PATH,
  });

  try {
    const composition = await selectComposition({
      serveUrl,
      id: compId,
      puppeteerInstance: browser,
    });

    for (const f of frames) {
      const clamped = Math.min(Math.max(0, f), composition.durationInFrames - 1);
      const sec = (clamped / composition.fps).toFixed(1);
      const rawOut = path.join(outDir, `pre_f${clamped}_${sec}s.jpg`);
      await renderStill({
        composition,
        serveUrl,
        puppeteerInstance: browser,
        frame: clamped,
        output: rawOut,
        imageFormat: 'jpeg',
        jpegQuality: 88,
      });

      if (drawSafeZone && composition.width === 1080 && composition.height === 1920) {
        // Burn translucent red Douyin UI occlusion zones directly onto QA still (never affects actual video!)
        // Top: 0..145px | Right rail: x=910..1080, y=720..1760 | Bottom caption/progress: y=1490..1920
        const maskedOut = path.join(outDir, `pre_f${clamped}_${sec}s_safezone.jpg`);
        const vf = [
          'drawbox=x=0:y=0:w=1080:h=145:color=red@0.28:t=fill',
          'drawbox=x=910:y=720:w=170:h=1040:color=red@0.28:t=fill',
          'drawbox=x=0:y=1490:w=1080:h=430:color=red@0.32:t=fill',
          'drawbox=x=0:y=1490:w=1080:h=4:color=yellow@0.9:t=fill',
          'drawbox=x=910:y=720:w=4:h=1040:color=yellow@0.9:t=fill',
        ].join(',');
        execSync(`ffmpeg -y -v error -i "${rawOut}" -vf "${vf}" -q:v 3 "${maskedOut}"`);
        fs.renameSync(maskedOut, rawOut);
      }
      console.log(`  -> frame ${clamped} (${sec}s) OK`);
    }

    // Also build a 1-image 3-column contact sheet so agent can inspect all keyframes in 1-2 read_file calls!
    const cols = 4;
    const rows = Math.ceil(frames.length / cols);
    const listFile = path.join(outDir, '_list.txt');
    const files = frames.map((f) => {
      const clamped = Math.min(Math.max(0, f), composition.durationInFrames - 1);
      const sec = (clamped / composition.fps).toFixed(1);
      return path.join(outDir, `pre_f${clamped}_${sec}s.jpg`);
    });
    const sheetPath = path.join(outDir, '_contact_sheet.jpg');
    const inputs = files.map((p) => `-i "${p}"`).join(' ');
    const filter = `concat=n=${files.length}:v=1:a=0,scale=360:-1,tile=${cols}x${rows}`;
    execSync(`ffmpeg -y -v error ${inputs} -filter_complex "${filter}" -q:v 3 "${sheetPath}"`);
    console.log(`[Preflight DONE] ${frames.length} stills + contact sheet in ${((Date.now() - t0) / 1000).toFixed(1)}s -> ${sheetPath}`);
  } finally {
    await browser.close({ silent: true });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
