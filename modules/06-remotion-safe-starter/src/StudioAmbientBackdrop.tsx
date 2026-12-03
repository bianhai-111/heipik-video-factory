import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';

/**
 * Apple Keynote 级流动建筑环境光背景 (StudioAmbientBackdrop.tsx)
 * ---------------------------------------------------------------------
 * 彻底告别呆板死白/死黑纯色边框，用纯 CSS 线性/径向建筑光晕随帧平滑呼吸移动，
 * 零 <feTurbulence> / 零重滤镜 / 零 GPU 瓦片花屏风险，兼具高级质感与防固定边框！
 */
export const StudioAmbientBackdrop: React.FC<{
  mode?: 'porcelain' | 'obsidian' | 'warm';
}> = ({ mode = 'porcelain' }) => {
  const frame = useCurrentFrame();
  // Smooth continuous orbital light drift (perceptibly calm & luxurious, ~14-20 RGB shift over 2s!)
  const p1x = 50 + Math.sin(frame * 0.055) * 44;
  const p1y = 14 + Math.cos(frame * 0.048) * 16;
  const p2x = 50 + Math.cos(frame * 0.052) * 44;
  const p2y = 86 + Math.sin(frame * 0.045) * 14;
  const angle = 118 + Math.sin(frame * 0.042) * 42;

  if (mode === 'obsidian') {
    return (
      <AbsoluteFill
        style={{
          backgroundColor: '#0B0F1A',
          backgroundImage: `
            radial-gradient(circle 760px at ${p1x.toFixed(1)}% ${p1y.toFixed(1)}%, rgba(56, 189, 248, 0.28) 0%, rgba(11, 15, 26, 0) 70%),
            radial-gradient(circle 780px at ${p2x.toFixed(1)}% ${p2y.toFixed(1)}%, rgba(245, 158, 11, 0.26) 0%, rgba(11, 15, 26, 0) 72%),
            linear-gradient(${angle.toFixed(1)}deg, #090D16 0%, #111A2E 50%, #0D1322 100%)
          `,
          pointerEvents: 'none',
        }}
      />
    );
  }

  if (mode === 'warm') {
    return (
      <AbsoluteFill
        style={{
          backgroundColor: '#FAF6F0',
          backgroundImage: `
            radial-gradient(circle 780px at ${p1x.toFixed(1)}% ${p1y.toFixed(1)}%, rgba(251, 146, 60, 0.28) 0%, rgba(250, 246, 240, 0) 70%),
            radial-gradient(circle 800px at ${p2x.toFixed(1)}% ${p2y.toFixed(1)}%, rgba(56, 189, 248, 0.24) 0%, rgba(250, 246, 240, 0) 72%),
            linear-gradient(${angle.toFixed(1)}deg, #FFF7ED 0%, #F8FAFC 52%, #EFF6FF 100%)
          `,
          pointerEvents: 'none',
        }}
      />
    );
  }

  // Default: 'porcelain' (Apple Studio Bright Porcelain + Sapphire/Amber Sheen)
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F5F7FC',
        backgroundImage: `
          radial-gradient(circle 780px at ${p1x.toFixed(1)}% ${p1y.toFixed(1)}%, rgba(59, 130, 246, 0.26) 0%, rgba(245, 247, 252, 0) 70%),
          radial-gradient(circle 820px at ${p2x.toFixed(1)}% ${p2y.toFixed(1)}%, rgba(139, 92, 246, 0.22) 0%, rgba(245, 247, 252, 0) 72%),
          linear-gradient(${angle.toFixed(1)}deg, #EFF6FF 0%, #F8FAFC 48%, #EEF2FF 100%)
        `,
        pointerEvents: 'none',
      }}
    />
  );
};
