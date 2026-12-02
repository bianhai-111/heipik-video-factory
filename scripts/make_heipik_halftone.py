#!/usr/bin/env python3
"""
黑皮K 6.0 · 原创双色报纸网点 IP 吐槽贴纸生成器 (make_heipik_halftone.py)
--------------------------------------------------------------------
把黑皮K 专属透明人物抠图转化为 3 套高对比双色漫画报纸网点贴纸（含粗白撕纸/贴纸描边）：
  - ink       : 经典炭墨双色网点（通用百搭，配暖白棕/复古报刊/发光白！）
  - terracotta: 克劳德陶土棕红网点（系列 01 & 04 专属毒舌吐槽！）
  - cobalt    : 极客电光蓝网点（系列 02 & 03 专属反差吐槽！）
零抄袭任何外部博主形象与配色，100% 属于黑皮K 独家无出镜 IP 视觉灵魂！
"""
import os, math
import numpy as np
from PIL import Image, ImageFilter, ImageOps

SRC_WINK = "${HEIPIK_STUDIO_ROOT:-./heipik-studio}/assets/ip_character/heipik_indie_ep13_wink_cutout.png"
SRC_GAMER = "${HEIPIK_STUDIO_ROOT:-./heipik-studio}/assets/ip_character/heipik_gamer_cutout.png"
OUT_DIR = "${HEIPIK_STUDIO_ROOT:-./heipik-studio}/motion-engine/public/assets/ip_stickers"
os.makedirs(OUT_DIR, exist_ok=True)


def make_halftone_sticker(src_path: str, out_path: str, dark_rgb, light_rgb, dot_step: int = 8, stroke_px: int = 16):
    im = Image.open(src_path).convert("RGBA")
    im.thumbnail((720, 720), Image.LANCZOS)
    # Add padding for thick white die-cut sticker outline
    pad = stroke_px + 12
    canvas = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(im, (pad, pad), im)

    alpha = canvas.split()[3]
    # Crisp white die-cut sticker border via max filter dilation
    dilated = alpha
    for _ in range(max(1, stroke_px // 3)):
        dilated = dilated.filter(ImageFilter.MaxFilter(7))
    dilated = dilated.point(lambda p: 255 if p > 80 else 0)

    # Convert interior to high-contrast grayscale + ordered comic halftone screen
    gray = ImageOps.autocontrast(canvas.convert("L"), cutoff=3)
    arr_g = np.array(gray, dtype=np.float32) / 255.0
    arr_a = np.array(alpha, dtype=np.uint8)
    H, W = arr_g.shape

    # Rotated 45-deg halftone dot lattice
    yy, xx = np.mgrid[0:H, 0:W]
    theta = math.radians(38)
    rx = (xx * math.cos(theta) + yy * math.sin(theta)) / dot_step
    ry = (-xx * math.sin(theta) + yy * math.cos(theta)) / dot_step
    fx = rx - np.floor(rx) - 0.5
    fy = ry - np.floor(ry) - 0.5
    dist = np.sqrt(fx * fx + fy * fy) * 1.414  # 0..1
    # Dark ink appears where pixel darkness > dot radius, keeping crisp dark outlines solid!
    ink_mask = (arr_g < 0.24) | ((1.0 - arr_g) > (dist * 0.92))

    out = np.zeros((H, W, 4), dtype=np.uint8)
    # 1. Lay down pure warm-white sticker border
    arr_d = np.array(dilated, dtype=np.uint8)
    border_px = arr_d > 128
    out[border_px] = [252, 250, 245, 255]

    # 2. Fill interior with duotone halftone
    fg_px = arr_a > 110
    dark_px = fg_px & ink_mask
    light_px = fg_px & (~ink_mask)
    out[light_px] = [light_rgb[0], light_rgb[1], light_rgb[2], 255]
    out[dark_px] = [dark_rgb[0], dark_rgb[1], dark_rgb[2], 255]

    res = Image.fromarray(out, "RGBA")
    res.save(out_path)
    print("Generated:", out_path, res.size)


if __name__ == "__main__":
    # 3 distinct Black-K signature colorways (0% Gbro mustard yellow!)
    make_halftone_sticker(SRC_WINK, f"{OUT_DIR}/heipik_halftone_ink.png", (24, 22, 20), (244, 238, 226))
    make_halftone_sticker(SRC_WINK, f"{OUT_DIR}/heipik_halftone_terracotta.png", (154, 52, 28), (252, 243, 232))
    make_halftone_sticker(SRC_GAMER, f"{OUT_DIR}/heipik_halftone_cobalt.png", (23, 52, 148), (235, 244, 255))
