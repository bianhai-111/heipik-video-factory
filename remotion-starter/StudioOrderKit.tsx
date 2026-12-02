import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Loop,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  TransitionSeries,
  TransitionPresentation,
  linearTiming,
  springTiming,
} from '@remotion/transitions';
import { fade } from '@remotion/transitions/fade';
import { slide } from '@remotion/transitions/slide';
import { wipe } from '@remotion/transitions/wipe';

/**
 * 黑皮K 4.5 · StudioOrderKit（五大系列差异化秩序美学 & 真 Foley 音效系统）
 * -----------------------------------------------------------------------------
 * 融合 15+ 百万大V（Johnny Harris / Fireship / MagnatesMedia / Starter Story / 小Lin说 /
 * 影视飓风 / 何同学 / GMTK / Dunkey / Ali Abdaal）与 6 套 GitHub 开源源码
 * （remotion-dev/skills / hypit / remotion-motion-replica / remotion-clone-video / hyperframes / openmotion）精髓：
 *
 *   1. 「设计视频不是设计网页」：每帧 1 个绝对视觉主角 + 最多 2 容器 + 留白 >= 38%。
 *   2. 「五大系列各有专属世界观」：绝不只是换个色！每个系列独立定义「明暗基调 + 边角阴影 + 字体气质 + 运动物理（弹性/丝滑/定格）+ 真 Foley 音效组」。
 *   3. 「持续演化的对象关系（Hypit 核心逻辑）」：用 CardMorphBox 与 <OrderTransitionSeries> 保持空间连续性，消灭 0 帧 PPT 硬切。
 *   4. 「真实工作室 Foley WAV 音效库」：全部指向 public/assets/foley_sfx/*.wav，彻底退役 8-bit 正弦波塑料蜂鸣！
 */

export const ORDER_FONT_CN =
  "'PingFang SC', 'Hiragino Sans GB', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif";
export const ORDER_FONT_SERIF =
  "Georgia, 'Songti SC', 'STSong', 'Noto Serif SC', serif";
export const ORDER_FONT_NUM =
  "'DIN Alternate', 'SF Pro Display', 'Helvetica Neue', ui-sans-serif, sans-serif";
export const ORDER_FONT_MONO =
  "'SF Mono', 'JetBrains Mono', 'Menlo', monospace";

/* ============================================================================
   0. REAL STUDIO FOLEY WAV REGISTRY (Replaces 8-bit numpy synthetic beeps!)
   ============================================================================ */
export const FOLEY_SFX = {
  whoosh: 'assets/foley_sfx/whoosh.wav',
  whip: 'assets/foley_sfx/whip.wav',
  pageTurn: 'assets/foley_sfx/page-turn.wav',
  switchTap: 'assets/foley_sfx/switch.wav',
  mouseClick: 'assets/foley_sfx/mouse-click.wav',
  shutterModern: 'assets/foley_sfx/shutter-modern.wav',
  shutterOld: 'assets/foley_sfx/shutter-old.wav',
  ding: 'assets/foley_sfx/ding.wav',
  vineBoom: 'assets/foley_sfx/vine-boom.wav',
  recordScratch: 'assets/foley_sfx/record-scratch.wav',
  dramaticBoom: 'assets/foley_sfx/dramatic-boomer.wav',
  animeWow: 'assets/foley_sfx/anime-wow.wav',
} as const;

export type FoleyKey = keyof typeof FOLEY_SFX;

/** Drop-in studio Foley cue synced to an exact frame. */
export const FoleyCue: React.FC<{
  sfx: FoleyKey;
  from: number;
  volume?: number;
  durationInFrames?: number;
}> = ({ sfx, from, volume = 0.42, durationInFrames = 45 }) => (
  <Sequence from={from} durationInFrames={durationInFrames}>
    <Audio src={staticFile(FOLEY_SFX[sfx])} volume={volume} />
  </Sequence>
);

/* ============================================================================
   1. FIVE SERIES DISTINCT VISUAL & MOTION SYSTEMS (Never copy-paste one style!)
   ============================================================================ */
export type SeriesId =
  | 'indie_revenue'
  | 'indie_games'
  | 'github_tools'
  | 'business_stocks'
  | 'ai_meta';

export interface SeriesTheme {
  id: SeriesId;
  label: string;
  polarity: 'light' | 'dark';
  canvas: string;
  canvasAlt: string;
  surface: string;
  hairline: string;
  ink: string;
  muted: string;
  accent: string;
  accentInk: string; // Ink color when placed ON accent fill
  accentSoft: string;
  danger: string;
  radius: number;
  springConfig: { damping: number; stiffness: number; mass: number };
  defaultTransition: TransitionKind;
  targetAslSec: [number, number]; // Ideal shot pacing window
  signatureSfx: FoleyKey[];
}

export const SERIES_THEMES: Record<SeriesId, SeriesTheme> = {
  // 合集 01：AI 独立开发真实收入榜 —— 瑞士暖纸金融审计风（Starter Story × Motion Replica）
  // 亮暖纸底彻底跳出同质化暗黑视频，收据感 + 手绘圈选 + 高潮切暗黑反转！
  indie_revenue: {
    id: 'indie_revenue',
    label: '黑皮K · 独立开发实收榜',
    polarity: 'light',
    canvas: '#F3EFE7',
    canvasAlt: '#FAF8F3',
    surface: '#FFFFFF',
    hairline: 'rgba(26, 26, 24, 0.12)',
    ink: '#1A1A18',
    muted: '#746F65',
    accent: '#0E9F6E', // 权威翡翠审计绿
    accentInk: '#FFFFFF',
    accentSoft: 'rgba(14, 159, 110, 0.11)',
    danger: '#C0392B', // 朱砂手绘批注红
    radius: 16,
    springConfig: { damping: 20, stiffness: 240, mass: 0.75 },
    defaultTransition: 'slide_up',
    targetAslSec: [2.5, 3.3],
    signatureSfx: ['pageTurn', 'shutterModern', 'ding'],
  },

  // 合集 02：独立开发者 AI 游戏榜 —— 活力玩家实验室（GMTK × Dunkey × 弹性趣味节奏）
  // 轻快深靛灰 + 任天堂活力橙 + Q 弹 Spring + 定格趣味贴标 + 16:9 完整实机戏院窗！
  indie_games: {
    id: 'indie_games',
    label: '黑皮K · 独立 AI 游戏榜',
    polarity: 'dark',
    canvas: '#101522',
    canvasAlt: '#182034',
    surface: 'rgba(24, 32, 52, 0.88)',
    hairline: 'rgba(255, 255, 255, 0.13)',
    ink: '#FFFFFF',
    muted: 'rgba(255, 255, 255, 0.62)',
    accent: '#FF6B2B', // 活力玩家橙（唯一强调色！）
    accentInk: '#0D0E12',
    accentSoft: 'rgba(255, 107, 43, 0.16)',
    danger: '#F43F5E',
    radius: 22,
    springConfig: { damping: 12, stiffness: 280, mass: 0.65 }, // 轻弹 Q 感，更有趣味！
    defaultTransition: 'slide_left',
    targetAslSec: [2.0, 3.0],
    signatureSfx: ['switchTap', 'mouseClick', 'recordScratch', 'animeWow'],
  },

  // 合集 03：GitHub 开源与 AI 实操专题 —— Apple Keynote × Linear 极简工作台（Fireship × 何同学）
  // 干净冷炭 + 冷静冰青 + 光标交互 + Before/After 零废话快节奏！
  github_tools: {
    id: 'github_tools',
    label: '黑皮K · GitHub 开源专题',
    polarity: 'dark',
    canvas: '#0A0D13',
    canvasAlt: '#111622',
    surface: 'rgba(18, 24, 36, 0.88)',
    hairline: 'rgba(255, 255, 255, 0.10)',
    ink: '#F8FAFC',
    muted: 'rgba(248, 250, 252, 0.56)',
    accent: '#38BDF8', // 冷静极客冰蓝
    accentInk: '#06111B',
    accentSoft: 'rgba(56, 189, 248, 0.13)',
    danger: '#F87171',
    radius: 14,
    springConfig: { damping: 26, stiffness: 260, mass: 0.7 }, // 零回弹、极度干脆
    defaultTransition: 'wipe_right',
    targetAslSec: [2.2, 3.2],
    signatureSfx: ['mouseClick', 'switchTap', 'whoosh'],
  },

  // 合集 04：黑皮K 商业与美股深扒 —— Netflix × Johnny Harris × 小Lin说 调查纪录片
  // 电影暗炭 + 象牙编辑白 + 权威暖金 + 3D 剪报/地图/关系线 + 电影慢推与低频张力！
  business_stocks: {
    id: 'business_stocks',
    label: '黑皮K · 商业与美股深扒',
    polarity: 'dark',
    canvas: '#0C0D10',
    canvasAlt: '#15171C',
    surface: 'rgba(22, 24, 30, 0.88)',
    hairline: 'rgba(255, 255, 255, 0.12)',
    ink: '#F7F5EF',
    muted: 'rgba(247, 245, 239, 0.56)',
    accent: '#EAB308', // 金融权威暖金
    accentInk: '#111111',
    accentSoft: 'rgba(234, 179, 8, 0.13)',
    danger: '#DC2626', // 调查红线/预警红
    radius: 10,
    springConfig: { damping: 30, stiffness: 170, mass: 0.95 }, // 电影沉稳阻尼
    defaultTransition: 'fade',
    targetAslSec: [3.2, 4.5],
    signatureSfx: ['shutterOld', 'pageTurn', 'whip', 'dramaticBoom'],
  },

  // 合集 05：我用 AI 全自动运营自媒体实录 —— 造物主透明实验室（Ali Abdaal × 稚晖君）
  // 真实代码与成片分屏对比 + 暖实验室亮灰/终端深色 + 造物主电蓝！
  ai_meta: {
    id: 'ai_meta',
    label: '黑皮K · AI 自动化实录',
    polarity: 'light',
    canvas: '#F5F6F8',
    canvasAlt: '#FFFFFF',
    surface: '#FFFFFF',
    hairline: 'rgba(15, 23, 42, 0.11)',
    ink: '#0F172A',
    muted: '#64748B',
    accent: '#2563EB', // 造物主蓝图电蓝
    accentInk: '#FFFFFF',
    accentSoft: 'rgba(37, 99, 235, 0.10)',
    danger: '#E11D48',
    radius: 14,
    springConfig: { damping: 22, stiffness: 220, mass: 0.8 },
    defaultTransition: 'slide_left',
    targetAslSec: [2.8, 3.8],
    signatureSfx: ['mouseClick', 'pageTurn', 'whoosh'],
  },
};

/* ============================================================================
   2. UNIFIED CINEMATIC MOTION PHYSICS (Official Remotion Bezier + Spring)
   ============================================================================ */
export const EASE_APPLE_OUT = Easing.bezier(0.16, 1, 0.3, 1);

export const easeAppleOut = (t: number): number => {
  const x = Math.max(0, Math.min(1, t));
  return x === 1 ? 1 : 1 - Math.pow(2, -10 * x);
};

export const easeCubicInOut = (t: number): number => {
  const x = Math.max(0, Math.min(1, t));
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};

export const SPRING_CRISP = { damping: 22, stiffness: 260, mass: 0.75 };
export const SPRING_PLAYFUL = { damping: 12, stiffness: 280, mass: 0.65 };
export const SPRING_CINEMA = { damping: 30, stiffness: 170, mass: 0.95 };

/* ============================================================================
   3. SPATIAL TRANSITIONS (Fixes 0-frame PPT hard-cuts across all episodes!)
   ============================================================================ */
export type TransitionKind = 'slide_left' | 'slide_up' | 'fade' | 'wipe_right';

export const getOrderPresentation = (
  kind: TransitionKind,
): TransitionPresentation<Record<string, unknown>> => {
  switch (kind) {
    case 'slide_left':
      return slide({ direction: 'from-right' }) as unknown as TransitionPresentation<Record<string, unknown>>;
    case 'slide_up':
      return slide({ direction: 'from-bottom' }) as unknown as TransitionPresentation<Record<string, unknown>>;
    case 'wipe_right':
      return wipe({ direction: 'from-left' }) as unknown as TransitionPresentation<Record<string, unknown>>;
    case 'fade':
    default:
      return fade() as unknown as TransitionPresentation<Record<string, unknown>>;
  }
};

export interface OrderedSceneSpec {
  id: string;
  durationInFrames: number;
  transition?: TransitionKind;
  transitionFrames?: number;
  render: () => React.ReactNode;
}

export const OrderTransitionSeries: React.FC<{ scenes: OrderedSceneSpec[] }> = ({ scenes }) => (
  <TransitionSeries>
    {scenes.map((scene, idx) => (
      <React.Fragment key={scene.id}>
        <TransitionSeries.Sequence durationInFrames={scene.durationInFrames}>
          {scene.render()}
        </TransitionSeries.Sequence>
        {idx < scenes.length - 1 && (
          <TransitionSeries.Transition
            presentation={getOrderPresentation(scene.transition ?? 'slide_left')}
            timing={
              (scene.transition ?? 'slide_left') === 'fade'
                ? linearTiming({ durationInFrames: scene.transitionFrames ?? 10 })
                : springTiming({
                    config: { damping: 200 },
                    durationInFrames: scene.transitionFrames ?? 12,
                  })
            }
          />
        )}
      </React.Fragment>
    ))}
  </TransitionSeries>
);

/* ============================================================================
   4. CALM EDITORIAL STAGE (Supports BOTH Light Paper & Dark Cinema Polarity!)
   ============================================================================ */
export const EditorialStage: React.FC<{
  theme: SeriesTheme;
  chapterLabels?: string[];
  activeChapter?: number;
  sourceNote?: string;
  darkFlip?: boolean; // Climax high-contrast dark flip (inspired by motion-replica!)
  showTopBreadcrumb?: boolean; // v5.5: default false to eliminate 24px micro-clutter!
  showSourceNote?: boolean; // v5.5: default false to eliminate 22px ant-text!
  children: React.ReactNode;
}> = ({
  theme,
  chapterLabels = [],
  activeChapter = 0,
  sourceNote,
  darkFlip = false,
  showTopBreadcrumb = false,
  showSourceNote = false,
  children,
}) => {
  const frame = useCurrentFrame();
  const isLight = theme.polarity === 'light' && !darkFlip;
  const bgMain = darkFlip ? '#111214' : theme.canvas;
  const bgAlt = darkFlip ? '#191B20' : theme.canvasAlt;
  const lineCol = isLight ? 'rgba(26,26,24,0.045)' : 'rgba(255,255,255,0.032)';
  const navBorder = darkFlip ? 'rgba(255,255,255,0.12)' : theme.hairline;
  const mutedInk = darkFlip ? 'rgba(255,255,255,0.56)' : theme.muted;

  const orbX = 50 + 5 * Math.sin(frame * 0.016);
  const orbY = 22 + 4 * Math.cos(frame * 0.013);

  return (
    <AbsoluteFill style={{ backgroundColor: bgMain, overflow: 'hidden', fontFamily: ORDER_FONT_CN }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${orbX}% ${orbY}%, ${theme.accentSoft} 0%, transparent 56%), linear-gradient(180deg, ${bgAlt} 0%, ${bgMain} 70%)`,
          pointerEvents: 'none',
        }}
      />
      <AbsoluteFill
        style={{
          backgroundImage: `linear-gradient(to right, ${lineCol} 1px, transparent 1px)`,
          backgroundSize: '216px 100%',
          pointerEvents: 'none',
        }}
      />

      {/* v5.5: Top breadcrumb is opt-in only & strictly dead-center (left:44, right:44 — zero -68px left shift!) */}
      {showTopBreadcrumb && (
        <div
          style={{
            position: 'absolute',
            top: 152,
            left: 44,
            right: 44,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: `1px solid ${navBorder}`,
            paddingBottom: 14,
            zIndex: 50,
          }}
        >
          <span
            style={{
              fontSize: 27,
              fontWeight: 700,
              color: mutedInk,
              letterSpacing: 0.4,
              whiteSpace: 'nowrap',
            }}
          >
            {theme.label}
          </span>

          {chapterLabels.length > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
              {chapterLabels.map((lbl, idx) => {
                const active = idx === activeChapter;
                return (
                  <span
                    key={lbl}
                    style={{
                      fontSize: 24,
                      fontWeight: active ? 800 : 500,
                      color: active ? theme.accent : mutedInk,
                      borderBottom: active ? `2.5px solid ${theme.accent}` : '2.5px solid transparent',
                      paddingBottom: 2,
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {lbl}
                  </span>
                );
              })}
            </div>
          )}
        </div>
      )}

      {children}

      {showSourceNote && sourceNote && (
        <div
          style={{
            position: 'absolute',
            left: 160,
            right: 160,
            bottom: 458,
            textAlign: 'center',
            fontSize: 26,
            fontWeight: 600,
            color: mutedInk,
            letterSpacing: 0.3,
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            zIndex: 45,
          }}
        >
          {sourceNote}
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ============================================================================
   5. SIGNATURE SERIES CRAFT PRIMITIVES (Stolen & evolved from 6 GitHub repos!)
   ============================================================================ */

/** Apple Keynote mask-reveal headline */
export const MaskRevealText: React.FC<{
  text: string;
  delayFrames?: number;
  fontSize?: number;
  color?: string;
  fontWeight?: number;
  letterSpacing?: number;
  style?: React.CSSProperties;
}> = ({
  text,
  delayFrames = 0,
  fontSize = 68,
  color = '#F8FAFC',
  fontWeight = 800,
  letterSpacing = -1,
  style,
}) => {
  const frame = useCurrentFrame();
  const f = Math.max(0, frame - delayFrames);
  const p = easeAppleOut(f / 16);
  const y = interpolate(p, [0, 1], [108, 0]);
  const op = interpolate(f, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <div style={{ overflow: 'hidden', display: 'block', ...style }}>
      <div
        style={{
          fontFamily: ORDER_FONT_CN,
          fontSize,
          fontWeight,
          color,
          letterSpacing,
          lineHeight: 1.16,
          transform: `translateY(${y}%)`,
          opacity: op,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Hand-drawn italic serif editorial side-note (from remotion-motion-replica — adds human voice!) */
export const EditorialAside: React.FC<{
  text: string;
  color: string;
  startFrame: number;
  rotateDeg?: number;
  fontSize?: number;
  style?: React.CSSProperties;
}> = ({ text, color, startFrame, rotateDeg = -2.5, fontSize = 32, style }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [startFrame, startFrame + 14], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE_APPLE_OUT,
  });
  return (
    <div
      style={{
        fontFamily: ORDER_FONT_SERIF,
        fontStyle: 'italic',
        fontSize,
        color,
        opacity: p,
        transform: `rotate(${rotateDeg}deg) translateY(${(1 - p) * 14}px)`,
        lineHeight: 1.4,
        ...style,
      }}
    >
      {text}
    </div>
  );
};

/** Hand-drawn SVG ink circle highlight (for Series 01 receipts / Series 04 docs / Series 05 metrics) */
export const RoughCircle: React.FC<{
  cx: number;
  cy: number;
  rx: number;
  ry: number;
  startFrame: number;
  color: string;
  strokeWidth?: number;
}> = ({ cx, cy, rx, ry, startFrame, color, strokeWidth = 5 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [startFrame, startFrame + 20], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE_APPLE_OUT,
  });
  const len = 2 * Math.PI * ((rx + ry) / 2) * 1.08;
  return (
    <svg style={{ position: 'absolute', inset: 0, width: 1080, height: 1920, pointerEvents: 'none', zIndex: 42 }}>
      <ellipse
        cx={cx}
        cy={cy}
        rx={rx}
        ry={ry}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        transform={`rotate(-2 ${cx} ${cy})`}
        strokeDasharray={len}
        strokeDashoffset={len * (1 - p)}
        opacity={0.92}
      />
      <ellipse
        cx={cx + 3}
        cy={cy + 2}
        rx={Math.max(4, rx - 4)}
        ry={Math.max(4, ry - 3)}
        fill="none"
        stroke={color}
        strokeWidth={2}
        strokeLinecap="round"
        transform={`rotate(1.5 ${cx} ${cy})`}
        strokeDasharray={len}
        strokeDashoffset={len * (1 - Math.max(0, p - 0.08))}
        opacity={0.45}
      />
    </svg>
  );
};

/** Draw-on hand-drawn underline */
export const DrawOnUnderline: React.FC<{
  width: number;
  color: string;
  startFrame: number;
  durationFrames?: number;
  strokeWidth?: number;
}> = ({ width, color, startFrame, durationFrames = 18, strokeWidth = 6 }) => {
  const frame = useCurrentFrame();
  const t = easeAppleOut((frame - startFrame) / durationFrames);
  const pathLen = width * 1.15;
  const d = `M 4 10 Q ${Math.round(width * 0.5)} 3 ${width - 4} 9`;
  return (
    <svg width={width} height={18} viewBox={`0 0 ${width} 18`} style={{ display: 'block', marginTop: 4 }}>
      <path
        d={d}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeDasharray={pathLen}
        strokeDashoffset={pathLen * (1 - t)}
      />
    </svg>
  );
};

/** Playful stop-motion posterized badge (Ali Abdaal / Spider-Verse feel — ideal for Series 02 Games!) */
export const PosterizedGameBadge: React.FC<{
  label: string;
  theme: SeriesTheme;
  startFrame: number;
  style?: React.CSSProperties;
}> = ({ label, theme, startFrame, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const steppedFrame = Math.floor(Math.max(0, frame - startFrame) / 3) * 3; // 10fps tactile jitter!
  const pop = spring({ frame: steppedFrame, fps, config: SPRING_PLAYFUL });
  const wobble = Math.sin(steppedFrame * 0.25) * 1.8;
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        padding: '10px 22px',
        borderRadius: 14,
        backgroundColor: theme.accent,
        color: theme.accentInk,
        fontFamily: ORDER_FONT_CN,
        fontSize: 34,
        fontWeight: 900,
        boxShadow: '0 8px 0 rgba(0,0,0,0.45)',
        transform: `scale(${pop}) rotate(${wobble}deg)`,
        ...style,
      }}
    >
      {label}
    </div>
  );
};

/** Precision SVG Cursor with click-dip (ideal for Series 03 GitHub tools & Series 05 Demos!) */
export const AnimatedCursor: React.FC<{
  fromX: number;
  fromY: number;
  toX: number;
  toY: number;
  moveStart: number;
  moveFrames?: number;
  clickFrame?: number;
}> = ({ fromX, fromY, toX, toY, moveStart, moveFrames = 18, clickFrame }) => {
  const frame = useCurrentFrame();
  if (frame < moveStart) return null;
  const t = easeCubicInOut((frame - moveStart) / moveFrames);
  const x = fromX + (toX - fromX) * t;
  const y = fromY + (toY - fromY) * t;
  const dip =
    clickFrame !== undefined
      ? interpolate(frame, [clickFrame, clickFrame + 3, clickFrame + 7], [1, 0.84, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 1;
  return (
    <svg
      width={36}
      height={42}
      viewBox="0 0 32 40"
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `scale(${dip})`,
        transformOrigin: '3px 2px',
        filter: 'drop-shadow(0 6px 12px rgba(0,0,0,0.45))',
        pointerEvents: 'none',
        zIndex: 70,
      }}
    >
      <path
        d="M 3 2 L 3 34 L 11 26.5 L 16.2 38.5 L 22 36 L 16.8 24.3 L 27 24.3 Z"
        fill="#0b0b0b"
        stroke="#ffffff"
        strokeWidth={2.6}
        strokeLinejoin="round"
      />
    </svg>
  );
};

/** Clean Uncropped 16:9 Cinema Window with 1px hairline */
export const CleanMediaFrame: React.FC<{
  src: string;
  type: 'image' | 'video';
  theme: SeriesTheme;
  caption?: string;
  top?: number;
  height?: number;
  startFrom?: number;
  objectFit?: 'contain' | 'cover';
  slowPush?: boolean;
}> = ({
  src,
  type,
  theme,
  caption,
  top = 400,
  height = 610,
  startFrom = 0,
  objectFit = 'contain',
  slowPush = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: theme.springConfig });
  const push = slowPush ? interpolate(frame, [0, 180], [1.0, 1.045], { extrapolateRight: 'clamp' }) : 1.0;

  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 36,
        right: 36,
        height,
        borderRadius: theme.radius,
        overflow: 'hidden',
        backgroundColor: '#050608',
        border: `1px solid ${theme.hairline}`,
        boxShadow:
          theme.polarity === 'light'
            ? '0 22px 54px rgba(15, 23, 42, 0.16)'
            : '0 28px 80px rgba(0, 0, 0, 0.65)',
        opacity: Math.min(1, enter),
        transform: `translateY(${interpolate(enter, [0, 1], [24, 0])}px)`,
        zIndex: 25,
      }}
    >
      {objectFit === 'contain' && type === 'image' && (
        <Img
          src={staticFile(src)}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: 'blur(26px) brightness(0.28)',
            transform: 'scale(1.15)',
          }}
        />
      )}

      <div style={{ position: 'relative', width: '100%', height: '100%', transform: `scale(${push})` }}>
        {type === 'video' ? (
          <OffthreadVideo
            src={staticFile(src)}
            startFrom={startFrom}
            muted
            style={{ width: '100%', height: '100%', objectFit }}
          />
        ) : (
          <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit }} />
        )}
      </div>

      {caption && (
        <div
          style={{
            position: 'absolute',
            left: 18,
            bottom: 16,
            padding: '8px 16px',
            borderRadius: 8,
            backgroundColor: 'rgba(10, 12, 16, 0.80)',
            border: '1px solid rgba(255,255,255,0.14)',
            fontSize: 28,
            fontWeight: 600,
            color: '#FFFFFF',
          }}
        >
          {caption}
        </div>
      )}
    </div>
  );
};

/** Clean Rolling Number (ZERO broken `¥ ---,---` placeholders!) */
export const CleanNumberRoll: React.FC<{
  target: number;
  prefix?: string;
  suffix?: string;
  startFrame: number;
  durationFrames?: number;
  fontSize?: number;
  color: string;
  decimals?: number;
}> = ({
  target,
  prefix = '',
  suffix = '',
  startFrame,
  durationFrames = 26,
  fontSize = 112,
  color,
  decimals = 0,
}) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) return null;

  const lf = frame - startFrame;
  const p = easeAppleOut(lf / durationFrames);
  const val = target * p;
  const formatted = decimals > 0 ? val.toFixed(decimals) : Math.round(val).toLocaleString('en-US');

  const settle = interpolate(lf, [0, 8], [16, 0], { extrapolateRight: 'clamp' });
  const op = interpolate(lf, [0, 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <span
      style={{
        display: 'inline-block',
        fontFamily: ORDER_FONT_NUM,
        fontSize,
        fontWeight: 900,
        color,
        letterSpacing: -2,
        fontVariantNumeric: 'tabular-nums',
        transform: `translateY(${settle}px)`,
        opacity: op,
      }}
    >
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
};

/** Non-Intrusive Mid-Video Floating Interaction Pill (4–6s max, replaces 17s yellow boxes!) */
export const SubtleVoteToast: React.FC<{
  theme: SeriesTheme;
  question: string;
  options: [string, string];
  startFrame: number;
  durationFrames?: number;
}> = ({ theme, question, options, startFrame, durationFrames = 110 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < startFrame || frame > startFrame + durationFrames) return null;

  const lf = frame - startFrame;
  const enter = spring({ frame: lf, fps, config: theme.springConfig });
  const exit = interpolate(lf, [durationFrames - 12, durationFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        top: 196,
        left: 44,
        right: 44,
        backgroundColor: theme.surface,
        border: `1px solid ${theme.hairline}`,
        borderLeft: `4px solid ${theme.accent}`,
        borderRadius: theme.radius,
        padding: '16px 22px',
        opacity: Math.min(1, enter) * exit,
        transform: `translateY(${interpolate(enter, [0, 1], [-18, 0])}px)`,
        boxShadow:
          theme.polarity === 'light'
            ? '0 14px 36px rgba(15,23,42,0.12)'
            : '0 16px 40px rgba(0,0,0,0.45)',
        zIndex: 55,
      }}
    >
      <div style={{ fontSize: 31, fontWeight: 800, color: theme.ink, marginBottom: 10 }}>
        {question}
      </div>
      <div style={{ display: 'flex', gap: 14 }}>
        {options.map((opt, i) => (
          <div
            key={opt}
            style={{
              flex: 1,
              padding: '8px 14px',
              borderRadius: 10,
              backgroundColor: i === 0 ? theme.accentSoft : 'rgba(128,128,128,0.08)',
              border: `1px solid ${i === 0 ? theme.accent : theme.hairline}`,
              fontSize: 27,
              fontWeight: 700,
              color: i === 0 ? theme.accent : theme.ink,
            }}
          >
            {opt}
          </div>
        ))}
      </div>
    </div>
  );
};

/** Unified Order Subtitle (Adapts automatically to light-paper OR dark-cinema polarity!) */
export interface OrderSubCue {
  startFrame: number;
  endFrame: number;
  text: string;
  highlight?: string;
}

export const OrderSubtitle: React.FC<{
  cues: OrderSubCue[];
  theme: SeriesTheme;
  darkFlip?: boolean;
}> = ({ cues, theme, darkFlip = false }) => {
  const frame = useCurrentFrame();
  const active = cues.find((c) => frame >= c.startFrame && frame < c.endFrame);
  if (!active) return null;

  const isLight = theme.polarity === 'light' && !darkFlip;
  const lf = frame - active.startFrame;
  const p = easeAppleOut(lf / 7);
  const y = interpolate(p, [0, 1], [12, 0]);
  const parts =
    active.highlight && active.text.includes(active.highlight)
      ? active.text.split(active.highlight)
      : [active.text];

  return (
    <div
      style={{
        position: 'absolute',
        left: 150,
        right: 150,
        bottom: 525,
        textAlign: 'center',
        zIndex: 65,
        transform: `translateY(${y}px)`,
        opacity: Math.min(1, lf / 4),
      }}
    >
      <div
        style={{
          fontFamily: ORDER_FONT_CN,
          fontSize: 66,
          fontWeight: 900,
          lineHeight: 1.15,
          color: isLight ? '#181816' : '#FFFFFF',
          letterSpacing: -0.3,
          whiteSpace: 'nowrap',
          textShadow: isLight
            ? '0 2px 14px rgba(243,239,231,0.95), 0 0 2px rgba(255,255,255,0.9)'
            : '0 4px 20px rgba(0,0,0,0.92), 0 1px 2px rgba(0,0,0,0.95)',
        }}
      >
        {parts.length > 1 ? (
          <>
            <span>{parts[0]}</span>
            <span style={{ color: theme.accent, fontSize: 76 }}>{active.highlight}</span>
            <span>{parts[1]}</span>
          </>
        ) : (
          active.text
        )}
      </div>
    </div>
  );
};

/** Per-character blur-stagger reveal */
export const BlurStaggerTitle: React.FC<{
  text: string;
  startFrame?: number;
  staggerFrames?: number;
  fontSize?: number;
  color?: string;
  fontWeight?: number;
  style?: React.CSSProperties;
}> = ({
  text,
  startFrame = 0,
  staggerFrames = 2.2,
  fontSize = 72,
  color = '#F8FAFC',
  fontWeight = 900,
  style,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        fontFamily: ORDER_FONT_CN,
        fontSize,
        fontWeight,
        color,
        lineHeight: 1.16,
        letterSpacing: -1,
        ...style,
      }}
    >
      {text.split('').map((ch, i) => {
        const s = startFrame + i * staggerFrames;
        const p = interpolate(frame, [s, s + 12], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        const y = interpolate(p, [0, 1], [14, 0]);
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              opacity: p,
              filter: p < 0.99 ? `blur(${((1 - p) * 10).toFixed(1)}px)` : 'none',
              transform: `translateY(${y}px)`,
              whiteSpace: 'pre',
            }}
          >
            {ch}
          </span>
        );
      })}
    </div>
  );
};

/** Shared-element Morphing Container (Hypit Continuing Objects + remotion-clone-video Card Morph) */
export interface MorphRect {
  x: number;
  y: number;
  w: number;
  h: number;
  radius?: number;
}

export const CardMorphBox: React.FC<{
  from: MorphRect;
  to: MorphRect;
  startFrame: number;
  durationFrames?: number;
  theme: SeriesTheme;
  children: React.ReactNode;
}> = ({ from, to, startFrame, durationFrames = 20, theme, children }) => {
  const frame = useCurrentFrame();
  const t = easeCubicInOut((frame - startFrame) / durationFrames);
  const lerp = (a: number, b: number) => a + (b - a) * t;
  return (
    <div
      style={{
        position: 'absolute',
        left: lerp(from.x, to.x),
        top: lerp(from.y, to.y),
        width: lerp(from.w, to.w),
        height: lerp(from.h, to.h),
        borderRadius: lerp(from.radius ?? theme.radius, to.radius ?? theme.radius),
        backgroundColor: theme.surface,
        border: `1px solid ${theme.hairline}`,
        boxShadow:
          theme.polarity === 'light'
            ? '0 20px 50px rgba(15,23,42,0.14)'
            : '0 24px 70px rgba(0,0,0,0.55)',
        overflow: 'hidden',
        zIndex: 30,
      }}
    >
      {children}
    </div>
  );
};

/* ============================================================================
   5.3 综合进化版核心组件套件（秩序骨架 × 电影级视觉张力 × 全片高清零冻帧）
   基于主理人双盲对比实测（告别旧 3.4 太花太乱 & 纯 5.0 太单调太平）与 Ep03 V3 固化！
   ============================================================================ */

/** 3+1 单峰电影级冲击高亮金（仅用于高潮巨字、核爆印章与压轴爆点，严禁大面积滥用） */
export const STRIKE_GOLD = '#FACC15';
export const HYBRID_DEEP_BG = '#070A10';
export const HYBRID_ALERT_RED = '#F87171';

/** 动态赛博/影院光栅托底（彻底替代把 <720p 低分小动图 cover 拉伸 5 倍造成的糊块！） */
export const CyberStudioBackdrop: React.FC<{
  accent?: string;
  bg?: string;
}> = ({ accent = '#38BDF8', bg = HYBRID_DEEP_BG }) => {
  const frame = useCurrentFrame();
  const gridShiftY = (frame * 2.4) % 72;
  const beamX = interpolate(Math.sin(frame * 0.045), [-1, 1], [16, 82]);
  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: 'hidden' }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${beamX}% 22%, ${accent}2E 0%, rgba(250,204,21,0.09) 34%, rgba(7,10,16,0.96) 72%)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: -120,
          backgroundImage:
            'linear-gradient(rgba(56,189,248,0.075) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.075) 1px, transparent 1px)',
          backgroundSize: '72px 72px',
          transform: `perspective(820px) rotateX(48deg) translateY(${gridShiftY}px)`,
          transformOrigin: 'center 72%',
          opacity: 0.72,
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(7,10,16,0.68) 0%, rgba(7,10,16,0.08) 38%, rgba(7,10,16,0.12) 66%, rgba(7,10,16,0.94) 92%, rgba(7,10,16,1) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

/** 零冻帧安全循环视频容器（凡短于所在场景的实机视频必须用本组件或 <Loop>，彻底消灭播完卡死！） */
export const SafeLoopVideo: React.FC<{
  src: string;
  loopFrames: number;
  startFrom?: number;
  style?: React.CSSProperties;
  muted?: boolean;
}> = ({ src, loopFrames, startFrom = 0, style, muted = true }) => (
  <Loop durationInFrames={Math.max(10, loopFrames)}>
    <OffthreadVideo
      src={src}
      startFrom={startFrom}
      muted={muted}
      style={{ width: '100%', height: '100%', objectFit: 'cover', ...style }}
    />
  </Loop>
);

/** Fireship 风格手绘弯曲高对比指向白箭头 */
export const FireshipArrow: React.FC<{
  d: string;
  tipX: number;
  tipY: number;
  tipAngleDeg: number;
  startFrame: number;
  color?: string;
}> = ({ d, tipX, tipY, tipAngleDeg, startFrame, color = '#FFFFFF' }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) return null;
  const p = easeAppleOut((frame - startFrame) / 14);
  const len = 380;
  return (
    <svg
      width={1080}
      height={1920}
      viewBox="0 0 1080 1920"
      style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 52 }}
    >
      <path
        d={d}
        fill="none"
        stroke={color}
        strokeWidth={6}
        strokeLinecap="round"
        strokeDasharray={len}
        strokeDashoffset={len * (1 - p)}
        style={{ filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.8))' }}
      />
      <g
        transform={`translate(${tipX}, ${tipY}) rotate(${tipAngleDeg}) scale(${Math.max(0, (p - 0.55) / 0.45)})`}
        style={{ filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.8))' }}
      >
        <path
          d="M -18 -13 L 4 0 L -18 13"
          fill="none"
          stroke={color}
          strokeWidth={6}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </g>
    </svg>
  );
};

/** 高反差反色编辑标签（Fireship 黑字白底 / 黑字金底 / 黑字青底，克制干净且冲击力强） */
export const EditorialTag: React.FC<{
  text: string;
  tone?: 'white' | 'gold' | 'cyan' | 'red';
  accentColor?: string;
  fontSize?: number;
  style?: React.CSSProperties;
}> = ({ text, tone = 'white', accentColor = '#38BDF8', fontSize = 30, style }) => {
  const bg =
    tone === 'gold'
      ? STRIKE_GOLD
      : tone === 'cyan'
        ? accentColor
        : tone === 'red'
          ? HYBRID_ALERT_RED
          : '#FFFFFF';
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        backgroundColor: bg,
        color: '#070A10',
        padding: '8px 18px',
        borderRadius: 8,
        fontFamily: ORDER_FONT_CN,
        fontSize,
        fontWeight: 900,
        letterSpacing: -0.3,
        boxShadow: '0 10px 28px rgba(0,0,0,0.55)',
        whiteSpace: 'nowrap',
        ...style,
      }}
    >
      {text}
    </div>
  );
};

export interface HybridSubCue {
  startFrame: number;
  endFrame: number;
  text: string;
  highlight?: string;
  gold?: boolean;
}

/** 5.5 正中轴无偏左单行冲击字幕（严丝合缝 X=50% 居中，left:150 / right:150，bottom:525 零遮挡右侧 UI！） */
export const HybridOrderSubtitle: React.FC<{
  cues: HybridSubCue[];
  accentColor?: string;
  goldColor?: string;
  lightMode?: boolean;
}> = ({ cues, accentColor = '#38BDF8', goldColor = STRIKE_GOLD, lightMode = false }) => {
  const frame = useCurrentFrame();
  const active = cues.find((c) => frame >= c.startFrame && frame < c.endFrame);
  if (!active) return null;

  const lf = frame - active.startFrame;
  const p = easeAppleOut(lf / 6);
  const y = interpolate(p, [0, 1], [14, 0]);
  const hiColor = active.gold ? goldColor : accentColor;
  const parts =
    active.highlight && active.text.includes(active.highlight)
      ? active.text.split(active.highlight)
      : [active.text];

  return (
    <div
      style={{
        position: 'absolute',
        left: 150,
        right: 150,
        bottom: 525,
        textAlign: 'center',
        zIndex: 70,
        transform: `translateY(${y}px)`,
        opacity: Math.min(1, lf / 3),
      }}
    >
      <div
        style={{
          fontFamily: ORDER_FONT_CN,
          fontSize: 66,
          fontWeight: 900,
          lineHeight: 1.15,
          whiteSpace: 'nowrap',
          color: lightMode ? '#0F172A' : '#FFFFFF',
          letterSpacing: -0.3,
          textShadow: lightMode
            ? '0 4px 18px rgba(255,255,255,0.95), 0 0 3px #FFFFFF'
            : '0 5px 22px rgba(0,0,0,0.96), 0 2px 4px rgba(0,0,0,0.98)',
        }}
      >
        {parts.length > 1 ? (
          <>
            <span>{parts[0]}</span>
            <span
              style={{
                color: hiColor,
                fontSize: 76,
                textShadow: lightMode
                  ? '0 4px 18px rgba(255,255,255,0.95)'
                  : active.gold
                    ? '0 5px 24px rgba(0,0,0,0.96), 0 0 20px rgba(250,204,21,0.32)'
                    : '0 5px 24px rgba(0,0,0,0.96), 0 0 20px rgba(56,189,248,0.32)',
              }}
            >
              {active.highlight}
            </span>
            <span>{parts[1]}</span>
          </>
        ) : (
          active.text
        )}
      </div>
    </div>
  );
};

/* ============================================================================
   5.5 多色系美学 × 100% 正中轴居中 × 四画幅 A/B 赛马引擎
   基于 40 位短视频顶流实测（抖音20 + TikTok/Shorts 20）与主理人已批 6 套高定风格：
   A 发光柔白光晕 | B 克劳德暖白棕撕纸 | C 复古潮玩波普窗 | D 复古华尔街报刊撕页
   E 电影通透暗金(新居中) | F 高透雾灰蓝微光
   ============================================================================ */

export type V55StyleId =
  | 'A_luminous_glow'
  | 'B_claude_oat_paper'
  | 'C_retro_pop_os'
  | 'D_vintage_broadsheet'
  | 'E_obsidian_gold'
  | 'F_soft_frost_aura';

export type V55AspectMode = '9:16' | '4:3' | '16:9' | '1:1';

export interface V55AspectSpec {
  mode: V55AspectMode;
  width: number;
  height: number;
  safeTop: number;
  safeBottom: number;
  subBottom: number;
  sidePad: number;
  subSidePad: number;
  heroFontSize: number;
  subFontSize: number;
  subHighlightSize: number;
  mediaHeight: number;
}

export const V55_ASPECT_SPECS: Record<V55AspectMode, V55AspectSpec> = {
  '9:16': {
    mode: '9:16',
    width: 1080,
    height: 1920,
    safeTop: 168,
    safeBottom: 465,
    subBottom: 522,
    sidePad: 44,
    subSidePad: 150,
    heroFontSize: 120,
    subFontSize: 64,
    subHighlightSize: 74,
    mediaHeight: 500,
  },
  '4:3': {
    mode: '4:3',
    width: 1920,
    height: 1440,
    safeTop: 52,
    safeBottom: 120,
    subBottom: 42,
    sidePad: 64,
    subSidePad: 120,
    heroFontSize: 96,
    subFontSize: 58,
    subHighlightSize: 68,
    mediaHeight: 740,
  },
  '16:9': {
    mode: '16:9',
    width: 1920,
    height: 1080,
    safeTop: 40,
    safeBottom: 102,
    subBottom: 32,
    sidePad: 72,
    subSidePad: 140,
    heroFontSize: 84,
    subFontSize: 54,
    subHighlightSize: 64,
    mediaHeight: 560,
  },
  '1:1': {
    mode: '1:1',
    width: 1080,
    height: 1080,
    safeTop: 46,
    safeBottom: 112,
    subBottom: 38,
    sidePad: 44,
    subSidePad: 90,
    heroFontSize: 88,
    subFontSize: 56,
    subHighlightSize: 66,
    mediaHeight: 520,
  },
};

export interface V55StylePreset {
  id: V55StyleId;
  nameCn: string;
  polarity: 'light' | 'mid' | 'dark';
  bgBase: string;
  ink: string;
  muted: string;
  accent: string;
  accentSecondary: string;
  highlightBg?: string;
  highlightInk: string;
  paperGrainOpacity: number;
  recommendedSeries: SeriesId[];
}

export const V55_STYLE_PRESETS: Record<V55StyleId, V55StylePreset> = {
  A_luminous_glow: {
    id: 'A_luminous_glow',
    nameCn: '风格A · 发光柔白光晕风',
    polarity: 'light',
    bgBase: '#F4F8FF',
    ink: '#0B1220',
    muted: '#475569',
    accent: '#1D4ED8',
    accentSecondary: '#0EA5E9',
    highlightBg: 'rgba(147, 197, 253, 0.52)',
    highlightInk: '#1D4ED8',
    paperGrainOpacity: 0,
    recommendedSeries: ['github_tools', 'ai_meta'],
  },
  B_claude_oat_paper: {
    id: 'B_claude_oat_paper',
    nameCn: '风格B · 克劳德暖白棕撕纸复古风',
    polarity: 'light',
    bgBase: '#EDE3D4',
    ink: '#201A15',
    muted: '#6D5D4E',
    accent: '#C45832',
    accentSecondary: '#166534',
    highlightBg: '#C45832',
    highlightInk: '#FFFBF5',
    paperGrainOpacity: 0.36,
    recommendedSeries: ['indie_revenue'],
  },
  C_retro_pop_os: {
    id: 'C_retro_pop_os',
    nameCn: '风格C · 复古潮玩波普窗风',
    polarity: 'light',
    bgBase: '#F4F1E8',
    ink: '#111111',
    muted: '#333333',
    accent: '#FF5C28',
    accentSecondary: '#2CF58F',
    highlightBg: '#FFE44D',
    highlightInk: '#111111',
    paperGrainOpacity: 0,
    recommendedSeries: ['indie_games'],
  },
  D_vintage_broadsheet: {
    id: 'D_vintage_broadsheet',
    nameCn: '风格D · 复古华尔街报刊撕页风',
    polarity: 'light',
    bgBase: '#E4D8C3',
    ink: '#1A1612',
    muted: '#5A4B3C',
    accent: '#B91C1C',
    accentSecondary: '#FACC15',
    highlightBg: 'rgba(250, 204, 21, 0.78)',
    highlightInk: '#B91C1C',
    paperGrainOpacity: 0.42,
    recommendedSeries: ['business_stocks'],
  },
  E_obsidian_gold: {
    id: 'E_obsidian_gold',
    nameCn: '风格E · 电影通透暗金风(新居中版)',
    polarity: 'dark',
    bgBase: '#121724',
    ink: '#F8F5EE',
    muted: 'rgba(248, 245, 238, 0.76)',
    accent: '#F5C451',
    accentSecondary: '#DC2626',
    highlightInk: '#F5C451',
    paperGrainOpacity: 0,
    recommendedSeries: ['business_stocks', 'indie_games'],
  },
  F_soft_frost_aura: {
    id: 'F_soft_frost_aura',
    nameCn: '风格F · 高透雾灰蓝微光风',
    polarity: 'mid',
    bgBase: '#DCE5F2',
    ink: '#0F172A',
    muted: '#475569',
    accent: '#4338CA',
    accentSecondary: '#0284C7',
    highlightInk: '#4338CA',
    paperGrainOpacity: 0,
    recommendedSeries: ['github_tools', 'indie_revenue'],
  },
};

export interface SeriesAbPlan {
  primaryStyle: V55StyleId;
  challengerStyle: V55StyleId;
  abAspects: V55AspectMode[];
  shortTrackSec: [number, number];
  deepTrackSec: [number, number];
}

export const SERIES_AB_DEFAULTS: Record<SeriesId, SeriesAbPlan> = {
  indie_revenue: {
    primaryStyle: 'B_claude_oat_paper',
    challengerStyle: 'F_soft_frost_aura',
    abAspects: ['9:16', '4:3'],
    shortTrackSec: [45, 65],
    deepTrackSec: [140, 190],
  },
  indie_games: {
    primaryStyle: 'C_retro_pop_os',
    challengerStyle: 'E_obsidian_gold',
    abAspects: ['9:16', '1:1'],
    shortTrackSec: [38, 55],
    deepTrackSec: [140, 185],
  },
  github_tools: {
    primaryStyle: 'A_luminous_glow',
    challengerStyle: 'F_soft_frost_aura',
    abAspects: ['9:16', '4:3', '16:9'],
    shortTrackSec: [35, 55],
    deepTrackSec: [150, 200],
  },
  business_stocks: {
    primaryStyle: 'D_vintage_broadsheet',
    challengerStyle: 'E_obsidian_gold',
    abAspects: ['9:16', '16:9'],
    shortTrackSec: [55, 75],
    deepTrackSec: [160, 210],
  },
  ai_meta: {
    primaryStyle: 'A_luminous_glow',
    challengerStyle: 'B_claude_oat_paper',
    abAspects: ['9:16', '16:9'],
    shortTrackSec: [45, 65],
    deepTrackSec: [150, 195],
  },
};

const TORN_CLIP_OUTER =
  'polygon(0% 2.2%, 3% 0.3%, 6% 2.4%, 10% 0.5%, 14% 2.5%, 19% 0.4%, 24% 2.2%, 29% 0.2%, 35% 2.3%, 41% 0.6%, 47% 2.4%, 53% 0.4%, 59% 2.1%, 65% 0.3%, 71% 2.5%, 77% 0.5%, 83% 2.2%, 89% 0.4%, 95% 2.0%, 100% 0.6%, 100% 97.6%, 96% 99.7%, 91% 97.5%, 86% 99.5%, 81% 97.4%, 75% 99.6%, 69% 97.6%, 63% 99.7%, 57% 97.5%, 51% 99.5%, 45% 97.4%, 39% 99.6%, 33% 97.7%, 27% 99.7%, 21% 97.5%, 15% 99.5%, 9% 97.6%, 4% 99.6%, 0% 97.8%)';

const TORN_CLIP_UNDER =
  'polygon(0% 2.5%, 4% 0.2%, 9% 2.8%, 15% 0.5%, 22% 2.4%, 29% 0.3%, 37% 2.6%, 45% 0.6%, 53% 2.5%, 61% 0.4%, 70% 2.7%, 78% 0.5%, 86% 2.4%, 93% 0.6%, 100% 2.2%, 100% 97.5%, 94% 99.6%, 86% 97.2%, 78% 99.5%, 70% 97.4%, 61% 99.6%, 53% 97.5%, 45% 99.5%, 36% 97.3%, 28% 99.6%, 20% 97.5%, 12% 99.4%, 5% 97.6%, 0% 99.2%)';

const PAPER_GRAIN_SVG_DATA =
  'url("data:image/svg+xml,%3Csvg viewBox=\'0 0 220 220\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cfilter id=\'n\'%3E%3CfeTurbulence type=\'fractalNoise\' baseFrequency=\'0.88\' numOctaves=\'3\' stitchTiles=\'stitch\'/%3E%3C/filter%3E%3Crect width=\'100%25\' height=\'100%25\' filter=\'url(%23n)\' opacity=\'0.58\'/%3E%3C/svg%3E")';

/** 5.5 动态多色系舞台底板（全片持续呼吸流动，杜绝静止 > 1.0s 与沉闷死黑！） */
export const V55StageBackdrop: React.FC<{
  styleId: V55StyleId;
  children?: React.ReactNode;
}> = ({ styleId, children }) => {
  const frame = useCurrentFrame();
  const preset = V55_STYLE_PRESETS[styleId];
  const driftA = Math.sin(frame * 0.028) * 55;
  const driftB = Math.cos(frame * 0.022) * 48;
  const dotShift = (frame * 0.65) % 34;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: preset.bgBase,
        color: preset.ink,
        fontFamily: ORDER_FONT_CN,
        overflow: 'hidden',
      }}
    >
      {styleId === 'A_luminous_glow' && (
        <>
          <AbsoluteFill
            style={{
              background: 'linear-gradient(165deg, #FFFFFF 0%, #F4F8FF 48%, #ECF3FF 100%)',
            }}
          />
          <div
            style={{
              position: 'absolute',
              width: 960,
              height: 960,
              left: -180 + driftA,
              top: -120 + driftB * 0.6,
              borderRadius: '50%',
              background:
                'radial-gradient(circle, rgba(96,165,250,0.36) 0%, rgba(167,139,250,0.18) 45%, rgba(255,255,255,0) 72%)',
              filter: 'blur(28px)',
              pointerEvents: 'none',
            }}
          />
          <div
            style={{
              position: 'absolute',
              width: 900,
              height: 900,
              right: -220 - driftA * 0.8,
              top: 520 + driftB,
              borderRadius: '50%',
              background:
                'radial-gradient(circle, rgba(56,189,248,0.32) 0%, rgba(196,181,253,0.20) 45%, rgba(255,255,255,0) 74%)',
              filter: 'blur(36px)',
              pointerEvents: 'none',
            }}
          />
        </>
      )}

      {styleId === 'B_claude_oat_paper' && (
        <>
          <AbsoluteFill
            style={{
              background: `radial-gradient(ellipse at ${22 + Math.sin(frame * 0.02) * 6}% 16%, rgba(255,250,240,0.85) 0%, transparent 55%), radial-gradient(ellipse at 85% 82%, rgba(196,174,145,0.55) 0%, transparent 60%), #EDE3D4`,
            }}
          />
          <AbsoluteFill
            style={{
              opacity: 0.16,
              backgroundImage:
                'linear-gradient(to right, #8A7660 1px, transparent 1px), linear-gradient(to bottom, #8A7660 1px, transparent 1px)',
              backgroundSize: '60px 60px',
              backgroundPosition: `0px ${dotShift * 0.5}px`,
              pointerEvents: 'none',
            }}
          />
          {/* GPU-safe subtle tactile paper stipple (replaces <feTurbulence>+multiply that caused Chromium Metal tile dropouts!) */}
          <AbsoluteFill
            style={{
              opacity: 0.24,
              backgroundImage:
                'radial-gradient(rgba(122,98,72,0.22) 1px, transparent 1px), radial-gradient(rgba(160,132,100,0.14) 1px, transparent 1px)',
              backgroundSize: '18px 18px, 29px 29px',
              backgroundPosition: `0 0, 9px 11px`,
              pointerEvents: 'none',
            }}
          />
        </>
      )}

      {styleId === 'C_retro_pop_os' && (
        <AbsoluteFill
          style={{
            backgroundColor: '#F4F1E8',
            backgroundImage: 'radial-gradient(#C6C1B3 2px, transparent 2px)',
            backgroundSize: '34px 34px',
            backgroundPosition: `${dotShift}px ${dotShift}px`,
            pointerEvents: 'none',
          }}
        />
      )}

      {styleId === 'D_vintage_broadsheet' && (
        <>
          <AbsoluteFill
            style={{
              background: `radial-gradient(circle at ${50 + Math.sin(frame * 0.02) * 5}% 22%, rgba(252,246,232,0.70) 0%, transparent 65%), linear-gradient(180deg, rgba(160,136,102,0.08) 0%, rgba(110,86,56,0.24) 100%), #E4D8C3`,
            }}
          />
          <AbsoluteFill
            style={{
              opacity: 0.28,
              backgroundImage:
                'radial-gradient(rgba(96,74,50,0.24) 1px, transparent 1px), radial-gradient(rgba(128,104,76,0.16) 1px, transparent 1px)',
              backgroundSize: '16px 16px, 27px 27px',
              backgroundPosition: '0 0, 8px 12px',
              pointerEvents: 'none',
            }}
          />
        </>
      )}

      {styleId === 'E_obsidian_gold' && (
        <>
          <AbsoluteFill
            style={{
              background: 'radial-gradient(ellipse at 50% 28%, #22293D 0%, #121724 58%, #0B0E16 100%)',
            }}
          />
          <div
            style={{
              position: 'absolute',
              width: 960,
              height: 640,
              left: 60 + driftA * 0.6,
              top: 240 + driftB * 0.5,
              borderRadius: '50%',
              background:
                'radial-gradient(circle, rgba(245,196,81,0.24) 0%, rgba(234,179,8,0.07) 45%, transparent 72%)',
              filter: 'blur(42px)',
              pointerEvents: 'none',
            }}
          />
        </>
      )}

      {styleId === 'F_soft_frost_aura' && (
        <>
          <AbsoluteFill
            style={{
              background: 'linear-gradient(155deg, #E2E9F5 0%, #D5DFEE 48%, #E7EBF5 100%)',
            }}
          />
          <div
            style={{
              position: 'absolute',
              width: 880,
              height: 880,
              left: 100 + driftA,
              top: 120 + driftB * 0.7,
              borderRadius: '50%',
              background:
                'radial-gradient(circle, rgba(255,255,255,0.88) 0%, rgba(186,230,253,0.45) 45%, transparent 72%)',
              filter: 'blur(36px)',
              pointerEvents: 'none',
            }}
          />
          <div
            style={{
              position: 'absolute',
              width: 760,
              height: 760,
              right: -140 - driftA * 0.7,
              bottom: 260 - driftB * 0.6,
              borderRadius: '50%',
              background:
                'radial-gradient(circle, rgba(165,180,252,0.44) 0%, rgba(255,255,255,0) 72%)',
              filter: 'blur(42px)',
              pointerEvents: 'none',
            }}
          />
        </>
      )}

      {children}
    </AbsoluteFill>
  );
};

/** 风格 A / F 专用：发光悬浮磨砂白玻璃演示框（100% 正中轴对称） */
export const V55LuminousGlassFrame: React.FC<{
  top?: number;
  width?: number;
  badgeText?: string;
  frostMode?: boolean;
  children: React.ReactNode;
}> = ({ top = 556, width = 992, badgeText, frostMode = false, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SPRING_CRISP });
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        zIndex: 25,
        opacity: Math.min(1, enter),
        transform: `translateY(${interpolate(enter, [0, 1], [28, 0])}px)`,
      }}
    >
      <div
        style={{
          position: 'relative',
          width,
          borderRadius: 34,
          padding: 18,
          background: frostMode ? 'rgba(255,255,255,0.56)' : 'rgba(255,255,255,0.82)',
          border: '2.5px solid rgba(255,255,255,0.96)',
          boxShadow: frostMode
            ? '0 32px 80px rgba(30,41,59,0.14), inset 0 2px 10px rgba(255,255,255,0.92)'
            : '0 36px 95px rgba(37,99,235,0.18), 0 0 65px rgba(147,197,253,0.48), inset 0 2px 0 #FFFFFF',
        }}
      >
        {badgeText && (
          <div
            style={{
              position: 'absolute',
              right: 32,
              top: -28,
              padding: '12px 26px',
              borderRadius: 18,
              background: '#0F172A',
              color: '#FFFFFF',
              fontFamily: ORDER_FONT_NUM,
              fontSize: 34,
              fontWeight: 800,
              boxShadow: '0 18px 40px rgba(15,23,42,0.28)',
              zIndex: 10,
            }}
          >
            {badgeText}
          </div>
        )}
        <div style={{ borderRadius: 22, overflow: 'hidden', border: '1px solid rgba(15,23,42,0.08)' }}>
          {children}
        </div>
      </div>
    </div>
  );
};

/** 风格 B 专用：克劳德暖白棕双层撕纸卡片（牛皮纸衬底 + 燕麦撕纸 + 美纹纸胶带 + 核验印章） */
export const V55TornPaperCard: React.FC<{
  top?: number;
  width?: number;
  stampText?: string;
  showTape?: boolean;
  children: React.ReactNode;
}> = ({ top = 536, width = 956, stampText, showTape = true, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SPRING_CRISP });
  const sway = Math.sin(frame * 0.025) * 0.35;
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        zIndex: 25,
        opacity: Math.min(1, enter),
        transform: `translateY(${interpolate(enter, [0, 1], [34, 0])}px)`,
      }}
    >
      <div style={{ position: 'relative', width }}>
        {/* Deterministic offset soft shadow layer (ZERO CSS filter:drop-shadow + clipPath Skia tile dropout!) */}
        <div
          style={{
            position: 'absolute',
            inset: '16px -14px -18px 18px',
            backgroundColor: 'rgba(58,42,24,0.16)',
            transform: `rotate(${1.8 - sway}deg)`,
            clipPath: TORN_CLIP_UNDER,
          }}
        />
        {/* Underlying kraft torn paper scrap */}
        <div
          style={{
            position: 'absolute',
            inset: '6px -6px -10px 10px',
            backgroundColor: '#D5C2A8',
            transform: `rotate(${2.1 - sway}deg)`,
            clipPath: TORN_CLIP_UNDER,
          }}
        />
        {/* Primary cream oat torn sheet shadow */}
        <div
          style={{
            position: 'absolute',
            inset: '14px -4px -12px 8px',
            backgroundColor: 'rgba(42,30,18,0.15)',
            transform: `rotate(${-1.1 + sway}deg)`,
            clipPath: TORN_CLIP_OUTER,
          }}
        />
        {/* Primary cream oat torn sheet */}
        <div
          style={{
            position: 'relative',
            transform: `rotate(${-1.1 + sway}deg)`,
          }}
        >
          {showTape && (
            <div
              style={{
                position: 'absolute',
                top: -24,
                left: '50%',
                transform: 'translateX(-50%) rotate(2.2deg)',
                width: 230,
                height: 50,
                background: 'rgba(212,186,146,0.78)',
                borderLeft: '2px dashed rgba(118,92,62,0.42)',
                borderRight: '2px dashed rgba(118,92,62,0.42)',
                zIndex: 12,
              }}
            />
          )}
          <div
            style={{
              backgroundColor: '#FAF5EC',
              padding: '36px 38px 46px 38px',
              clipPath: TORN_CLIP_OUTER,
              position: 'relative',
            }}
          >
            {stampText && (
              <div
                style={{
                  position: 'absolute',
                  right: 32,
                  top: 26,
                  transform: 'rotate(8deg)',
                  border: '4px solid #B84226',
                  color: '#B84226',
                  padding: '6px 18px',
                  borderRadius: 10,
                  fontSize: 30,
                  fontWeight: 900,
                  letterSpacing: 2,
                  backgroundColor: 'rgba(250,245,236,0.92)',
                  zIndex: 10,
                }}
              >
                {stampText}
              </div>
            )}
            {children}
          </div>
        </div>
      </div>
    </div>
  );
};

/** 风格 C 专用：差评君×玩家实验室 复古波普 OS 视窗（正中轴 + 硬黑投影 + 16:9 完整实机区） */
export const V55RetroPopWindow: React.FC<{
  top?: number;
  width?: number;
  barTitle?: string;
  footerLeft?: string;
  footerBadge?: string;
  children: React.ReactNode;
}> = ({
  top = 508,
  width = 976,
  barTitle = 'HEIPIK.OS // LIVE_DEMO',
  footerLeft,
  footerBadge,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SPRING_PLAYFUL });
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        zIndex: 25,
        opacity: Math.min(1, enter),
        transform: `scale(${interpolate(enter, [0, 1], [0.92, 1])})`,
      }}
    >
      <div
        style={{
          width,
          backgroundColor: '#FFFFFF',
          border: '6px solid #111111',
          borderRadius: 26,
          boxShadow: '16px 16px 0px #111111',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            height: 68,
            backgroundColor: '#111111',
            color: '#FFFFFF',
            padding: '0 26px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            fontFamily: ORDER_FONT_MONO,
            fontSize: 30,
            fontWeight: 800,
            letterSpacing: 1,
          }}
        >
          <span>{barTitle}</span>
          <div style={{ display: 'flex', gap: 12 }}>
            <div style={{ width: 24, height: 24, borderRadius: 6, background: '#2CF58F' }} />
            <div style={{ width: 24, height: 24, borderRadius: 6, background: '#FFE44D' }} />
            <div style={{ width: 24, height: 24, borderRadius: 6, background: '#FF5C28' }} />
          </div>
        </div>
        {children}
        {(footerLeft || footerBadge) && (
          <div
            style={{
              padding: '18px 28px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              backgroundColor: '#FFFFFF',
            }}
          >
            <div style={{ fontSize: 38, fontWeight: 900, color: '#111111' }}>{footerLeft}</div>
            {footerBadge && (
              <div
                style={{
                  backgroundColor: '#111111',
                  color: '#2CF58F',
                  padding: '7px 20px',
                  borderRadius: 10,
                  fontSize: 30,
                  fontWeight: 900,
                }}
              >
                {footerBadge}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

/** 风格 D 专用：华尔街复古报刊双层撕页剪报框 */
export const V55BroadsheetClipping: React.FC<{
  top?: number;
  width?: number;
  redTag?: string;
  children: React.ReactNode;
}> = ({ top = 528, width = 968, redTag, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SPRING_CINEMA });
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        zIndex: 25,
        opacity: Math.min(1, enter),
        transform: `translateY(${interpolate(enter, [0, 1], [30, 0])}px)`,
      }}
    >
      <div style={{ position: 'relative', width }}>
        <div
          style={{
            position: 'absolute',
            inset: '6px -4px -8px 8px',
            backgroundColor: '#CDBB9F',
            transform: 'rotate(1.8deg)',
            clipPath: TORN_CLIP_UNDER,
            filter: 'drop-shadow(0 18px 24px rgba(45,32,16,0.20))',
          }}
        />
        <div
          style={{
            position: 'relative',
            transform: 'rotate(-0.8deg)',
            filter: 'drop-shadow(0 28px 34px rgba(45,32,16,0.28))',
          }}
        >
          {redTag && (
            <div
              style={{
                position: 'absolute',
                left: 36,
                top: -22,
                backgroundColor: '#B91C1C',
                color: '#FFF9F0',
                padding: '9px 24px',
                fontSize: 32,
                fontWeight: 900,
                letterSpacing: 2,
                transform: 'rotate(-2deg)',
                boxShadow: '0 10px 22px rgba(185,28,28,0.32)',
                zIndex: 10,
              }}
            >
              {redTag}
            </div>
          )}
          <div style={{ backgroundColor: '#F6EFE2', padding: '24px 24px 32px 24px', clipPath: TORN_CLIP_OUTER }}>
            {children}
          </div>
        </div>
      </div>
    </div>
  );
};

/** 5.5 通用正中轴单行字幕（全自动适配 6 套视觉风格 × 4 种画幅 × 暗色反切场景，彻底告别 -68px 左偏与暗底黑字！） */
export const V55CenteredSubtitle: React.FC<{
  cues: HybridSubCue[];
  styleId: V55StyleId;
  aspect?: V55AspectMode;
  forceDarkBg?: boolean;
}> = ({ cues, styleId, aspect = '9:16', forceDarkBg = false }) => {
  const frame = useCurrentFrame();
  const active = cues.find((c) => frame >= c.startFrame && frame < c.endFrame);
  if (!active) return null;

  const preset = V55_STYLE_PRESETS[styleId];
  const spec = V55_ASPECT_SPECS[aspect];
  const lf = frame - active.startFrame;
  const y = interpolate(easeAppleOut(lf / 6), [0, 1], [12, 0]);
  const parts =
    active.highlight && active.text.includes(active.highlight)
      ? active.text.split(active.highlight)
      : [active.text];

  const isDark = preset.polarity === 'dark' || forceDarkBg;
  const hiStyle: React.CSSProperties = isDark
    ? {
        color: active.gold ? '#FACC15' : '#60A5FA',
        fontSize: spec.subHighlightSize,
        backgroundColor: active.gold ? 'rgba(250, 204, 21, 0.16)' : 'rgba(59, 130, 246, 0.24)',
        padding: '2px 14px',
        borderRadius: 12,
        textShadow: '0 4px 18px rgba(0,0,0,0.95)',
      }
    : styleId === 'B_claude_oat_paper'
      ? {
          color: '#FFFBF5',
          backgroundColor: '#C45832',
          padding: '4px 16px',
          borderRadius: 12,
          fontSize: spec.subHighlightSize,
          boxShadow: '0 8px 20px rgba(196,88,50,0.32)',
        }
      : styleId === 'C_retro_pop_os'
        ? {
            backgroundColor: '#FFE44D',
            color: '#111111',
            padding: '2px 16px',
            border: '4px solid #111111',
            borderRadius: 12,
            boxShadow: '6px 6px 0 #111111',
            fontSize: spec.subHighlightSize,
          }
        : styleId === 'A_luminous_glow'
          ? {
              color: '#1D4ED8',
              fontSize: spec.subHighlightSize,
              background: 'linear-gradient(transparent 56%, rgba(147,197,253,0.58) 56%)',
              padding: '0 8px',
            }
          : styleId === 'D_vintage_broadsheet'
            ? {
                color: '#B91C1C',
                fontSize: spec.subHighlightSize,
                textDecoration: 'underline',
                textDecorationThickness: 7,
                textUnderlineOffset: 8,
              }
            : {
                color: active.gold ? STRIKE_GOLD : preset.highlightInk,
                fontSize: spec.subHighlightSize,
              };

  return (
    <div
      style={{
        position: 'absolute',
        left: spec.subSidePad,
        right: spec.subSidePad,
        bottom: spec.subBottom,
        textAlign: 'center',
        zIndex: 75,
        transform: `translateY(${y}px)`,
        opacity: Math.min(1, lf / 3),
      }}
    >
      <div
        style={{
          fontFamily: ORDER_FONT_CN,
          fontSize: spec.subFontSize,
          fontWeight: 900,
          lineHeight: 1.15,
          whiteSpace: 'nowrap',
          color: isDark ? '#FFFFFF' : preset.ink,
          textShadow: isDark
            ? '0 6px 24px rgba(0,0,0,0.95), 0 0 4px #000'
            : styleId === 'C_retro_pop_os'
              ? '-3px -3px 0 #FFF, 3px -3px 0 #FFF, -3px 3px 0 #FFF, 3px 3px 0 #FFF'
              : '0 4px 18px rgba(255,255,255,0.92)',
        }}
      >
        {parts.length > 1 ? (
          <>
            <span>{parts[0]}</span>
            <span style={hiStyle}>{active.highlight}</span>
            <span>{parts[1]}</span>
          </>
        ) : (
          active.text
        )}
      </div>
    </div>
  );
};

/** 5.5 中段合规微浮条（2.0s 居中轻提示「先收藏防找不到」，彻底替代求留言扣 123！） */
export const V55SavePill: React.FC<{
  startFrame: number;
  durationFrames?: number;
  text?: string;
  styleId: V55StyleId;
  aspect?: V55AspectMode;
}> = ({
  startFrame,
  durationFrames = 65,
  text = '★ 先收藏防找不到 · 压轴在后面',
  styleId,
  aspect = '9:16',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < startFrame || frame > startFrame + durationFrames) return null;
  const lf = frame - startFrame;
  const enter = spring({ frame: lf, fps, config: SPRING_CRISP });
  const exit = interpolate(lf, [durationFrames - 10, durationFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const preset = V55_STYLE_PRESETS[styleId];
  const spec = V55_ASPECT_SPECS[aspect];
  const isDark = preset.polarity === 'dark';

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: spec.subBottom + 96,
        display: 'flex',
        justifyContent: 'center',
        zIndex: 72,
        opacity: Math.min(1, enter) * exit,
        transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
      }}
    >
      <div
        style={{
          padding: '10px 28px',
          borderRadius: 999,
          backgroundColor: isDark ? 'rgba(245,196,81,0.18)' : 'rgba(15,23,42,0.88)',
          border: isDark ? '2px solid rgba(245,196,81,0.65)' : '2px solid rgba(255,255,255,0.22)',
          color: isDark ? '#F5C451' : '#FFFFFF',
          fontSize: 30,
          fontWeight: 800,
          letterSpacing: 0.5,
          boxShadow: '0 14px 34px rgba(0,0,0,0.24)',
        }}
      >
        {text}
      </div>
    </div>
  );
};
