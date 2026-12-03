#!/usr/bin/env python3
"""
VideoFactory 全链路合规与零返工静态预检器 (lint_subtitles.py) — 0.1秒 / 0 Token 拦截：
1. 字幕行宽与孤字换行校验（按抖音 1080×1920 实测安全宽度 856px，主字幕 78px / 高亮爆词 90px）
2. 抖音作品标题硬限校验（严格 <= 30 字，推荐 <= 28 字）
3. 抖音 & 抖音精选「四维联审」违禁词 / 极限词 / 搞钱暴富诱导词 / 站外导流词 自动扫描
   （覆盖文本、封面、TSX 画面大字、口播脚本 JSON、发布包 Markdown）

用法:
  python3 lint_subtitles.py --tsx <Comp.tsx> --title "<抖音标题>" --compliance <file1> <file2> ...
"""
import argparse
import re
import sys

MAX_LINE_PX = 856.0
BASE_FONT = 78.0
HL_FONT = 90.0

# 抖音 & 抖音精选高危词库（四维联审：标题/文案/OCR封面字幕/ASR口播均拦截！）
COMPLIANCE_RULES = [
    (
        "极限词/绝对化词（广告法与精选池高危）",
        [
            r"最火", r"最强", r"最好", r"最佳", r"最优", r"最高", r"最低", r"最大", r"最便宜",
            r"最新", r"最赚钱", r"最有效", r"最安全", r"最炸裂", r"最离谱", r"最牛", r"最狠", r"最绝",
            r"全网第一", r"行业第一", r"销量第一", r"史上第一", r"世界第一", r"第1名", r"第一名",
            r"唯一", r"独家", r"首家", r"首个", r"全网首发", r"顶级", r"顶尖", r"极致", r"极品",
            r"天花板", r"遥遥领先", r"史无前例", r"绝无仅有", r"颠覆人类", r"彻底改变",
            r"100%有效", r"百分之百", r"绝对有效", r"永久有效", r"零风险", r"万能",
        ],
    ),
    (
        "搞钱/暴富/金融收益诱导词（科技知识号头号限流雷区）",
        [
            r"狂赚", r"暴富", r"躺赚", r"稳赚", r"赚大钱", r"轻松月入", r"月入过万", r"日入过千",
            r"零成本月入", r"零成本暴富", r"财富自由", r"被动收入", r"快速致富", r"绝对暴利",
            r"稳赚不赔", r"保本", r"高回报", r"内幕消息", r"荐股", r"必涨", r"杀疯", r"杀穿",
        ],
    ),
    (
        "站外导流与谐音规避词（一级违规，必限流/封号）",
        [
            r"加微信", r"微信号", r"加微", r"威信", r"扣Q", r"加QQ", r"私信领", r"私聊领",
            r"赚米", r"挣米", r"扫码加", r"外部链接",
        ],
    ),
]


def char_width_px(ch: str, font_px: float) -> float:
    code = ord(ch)
    if code <= 0x7F:
        if ch == " ":
            return font_px * 0.28
        if ch in ".,!|:;iIl1'\"":
            return font_px * 0.34
        return font_px * 0.58
    if ch in "，。！？：；、（）《》「」·":
        return font_px * 0.85
    return font_px * 1.02


def estimate_px(text: str, highlight: str = "") -> float:
    total = 0.0
    if highlight and highlight in text:
        parts = text.split(highlight)
        for idx, p in enumerate(parts):
            total += sum(char_width_px(c, BASE_FONT) for c in p)
            if idx < len(parts) - 1:
                total += sum(char_width_px(c, HL_FONT) for c in highlight) + 10.0
    else:
        total = sum(char_width_px(c, BASE_FONT) for c in text)
    return total


def scan_compliance_text(label: str, content: str) -> int:
    hits = []
    for cat, patterns in COMPLIANCE_RULES:
        for pat in patterns:
            for m in re.finditer(pat, content, flags=re.IGNORECASE):
                start = max(0, m.start() - 12)
                end = min(len(content), m.end() + 12)
                snippet = content[start:end].replace("\n", " ")
                hits.append((cat, m.group(0), snippet))
    print(f"=== Douyin / 精选 Compliance Audit: {label} ===")
    if not hits:
        print("  [PASS] 零极限词、零暴富诱导词、零导流词！")
        return 0
    for cat, word, snippet in hits:
        print(f"  [RISK] {cat} -> 命中「{word}」 | 上下文: ...{snippet}...")
    return len(hits)


def lint_tsx(tsx_path: str) -> int:
    with open(tsx_path, encoding="utf-8") as f:
        src = f.read()

    pat = re.compile(
        r"text:\s*['\"]([^'\"]+)['\"](?:[^}\n]*?highlight:\s*['\"]([^'\"]*)['\"])?"
    )
    issues = 0
    matches = pat.findall(src)
    print(f"=== Subtitle Width Audit ({len(matches)} cues | Safe Width {int(MAX_LINE_PX)}px) ===")
    for text, hl in matches:
        px = estimate_px(text, hl)
        if px > MAX_LINE_PX:
            overflow = px - MAX_LINE_PX
            kind = "ORPHAN-WRAP RISK" if overflow < 200 else "2-LINE WRAP"
            print(f"  [WARN {kind}] {px:.0f}px (> {int(MAX_LINE_PX)}px) | \"{text}\" (hl=\"{hl}\")")
            if overflow < 200:
                issues += 1
    if issues == 0:
        print("  [PASS] Zero single/double-char orphan-wrap risks detected!")
    issues += scan_compliance_text(tsx_path, src)
    return issues


def lint_title(title: str) -> int:
    n = len(title)
    print(f"=== Douyin Title Length Audit ({n}/30 chars) ===")
    errs = 0
    if n > 30:
        print(f"  [FAIL] Title exceeds Douyin 30-char hard limit by {n - 30} chars: \"{title}\"")
        errs += 1
    elif n > 28:
        print(f"  [WARN] Title is {n}/30 chars (tight; recommend <= 28 chars): \"{title}\"")
    else:
        print(f"  [PASS] Crisp Douyin title ({n}/30 chars): \"{title}\"")
    errs += scan_compliance_text("Douyin Title", title)
    return errs


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tsx", help="Path to Remotion TSX file (subtitles + compliance scan)")
    p.add_argument("--title", help="Douyin title string (<= 30 chars + compliance scan)")
    p.add_argument("--compliance", nargs="*", default=[], help="Extra files (JSON/MD/TSX) to scan for Douyin compliance")
    args = p.parse_args()

    errs = 0
    if args.tsx:
        errs += lint_tsx(args.tsx)
    if args.title:
        errs += lint_title(args.title)
    for fp in args.compliance:
        with open(fp, encoding="utf-8") as f:
            errs += scan_compliance_text(fp, f.read())
    sys.exit(1 if errs > 0 else 0)


if __name__ == "__main__":
    main()
