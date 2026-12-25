#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_video_spec.py — 零依赖 9:16 2K 短视频分镜与红线质检器"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Tuple

BANNED_TOKENS = ["cinetic", "sfx_xiaolin_uvr", "video-talkcraft", "onetake", "edge-tts", "make_harmonic_bed"]  # license-banlist


def validate_spec(spec: dict, catalog_ids: set) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    raw_blob = json.dumps(spec, ensure_ascii=False).lower()
    for tok in BANNED_TOKENS:
        if tok.lower() in raw_blob:
            errors.append(f"[红线] 检测到禁用依赖/音频/函数引用「{tok}」")

    if spec.get("aspect") != "9:16":
        errors.append(f"[画幅] 严禁非竖屏画幅，aspect 必须为 '9:16'（当前：{spec.get('aspect')!r}）")

    w = int(spec.get("width") or 0)
    h = int(spec.get("height") or 0)
    if w < 1080 or h < 1920 or h <= w:
        errors.append(f"[分辨率] 竖屏最低 1080×1920（推荐 2K 1440×2560），当前：{w}×{h}")
    elif w < 1440:
        warnings.append(f"[分辨率] 当前 {w}×{h}，推荐升级为真 2K 1440×2560")

    f0 = spec.get("frame0_cover") or {}
    if not f0.get("enabled") or not str(f0.get("headline") or "").strip():
        errors.append("[首帧封面] frame0_cover.enabled 必须为 true 且包含醒目 headline（严禁黑帧开局）")

    audio = spec.get("audio") or {}
    speed = float(audio.get("speed") or 0)
    if abs(speed - 1.0) > 0.02:
        errors.append(f"[配音] 强制保持正常语速 speed=1.0（当前：{speed}）")
    gap = float(audio.get("gap_seconds") or 0)
    if not (0.45 <= gap <= 0.75):
        warnings.append(f"[配音] 句间气口推荐 0.50–0.70s（当前：{gap}s）")
    if audio.get("continuous_sine_hum"):
        errors.append("[声场] 绝对禁止 continuous_sine_hum=true（禁连续 50–120Hz 正弦波嗡鸣底噪）")
    lufs = float(audio.get("target_lufs") or 0)
    if not (-17.5 <= lufs <= -14.5):
        warnings.append(f"[响度] 建议混音目标锚定 -16.0 LUFS（当前：{lufs}）")

    sz = spec.get("safe_zone") or {}
    if int(sz.get("card_top_px") or 0) < int(sz.get("top_avoid_px") or 152):
        errors.append("[安全区] 主卡片 card_top_px 侵入顶部状态栏禁区")
    if int(sz.get("subtitle_top_px") or 9999) > 1440:
        errors.append("[安全区] subtitle_top_px 过于靠下，易被视频号底部文案区遮挡（推荐 <= 1372）")
    if int(sz.get("right_avoid_x_px") or 1080) > 930:
        errors.append("[安全区] right_avoid_x_px 超过 930px，易被右侧点赞/「弹」键遮挡")

    segs = spec.get("segments") or []
    if len(segs) < 4:
        errors.append(f"[分镜] segments 至少需要 4 镜（当前：{len(segs)}）")

    for i, s in enumerate(segs, start=1):
        sid = s.get("id", f"s{i:02d}")
        ctype = str(s.get("card_type") or "")
        if catalog_ids and ctype not in catalog_ids:
            warnings.append(f"[{sid}] card_type '{ctype}' 不在标准目录 cards_catalog.json 中")
        dur = float(s.get("duration_sec") or 0)
        if s.get("is_broll_only") and dur > 4.0:
            errors.append(f"[{sid}] 纯 B-roll 镜头超过 4.0s 硬上限（当前：{dur}s）")
        if dur <= 0.6 or dur > 6.5:
            warnings.append(f"[{sid}] 单镜时长 {dur}s 偏离建议区间 (1.7–4.0s)")
        cue = str(s.get("cue_keyword") or "").strip()
        nar = str(s.get("narration") or "").strip()
        if not cue:
            errors.append(f"[{sid}] 缺少 cue_keyword（词锁同步必填）")
        elif cue not in nar:
            errors.append(f"[{sid}] cue_keyword「{cue}」未出现在当句 narration 中（违背 1:1 词锁铁律）")

    if prev_len := len(segs):
        avg_dur = sum(float(s.get("duration_sec") or 0) for s in segs) / prev_len
        types = [str(s.get("card_type") or "") for s in segs]
        for i in range(len(types) - 2):
            if types[i] and types[i] == types[i + 1] == types[i + 2]:
                warnings.append(f"[节奏] 连续 3 镜重复使用同一种卡片「{types[i]}」，建议穿插实拍或换卡型呼吸")
                break
        if float(segs[0].get("duration_sec") or 0) > 2.8:
            warnings.append(f"[钩子] 首镜时长 {segs[0].get('duration_sec')}s 偏长（建议 ≤2.6s 快速抛反差）")
        if avg_dur > 3.8:
            warnings.append(f"[留存] 平均镜长 {avg_dur:.2f}s 偏慢（建议 2.0–3.2s 刷新一次信息）")

    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="校验 9:16 2K topic_spec.json 分镜与声场红线")
    ap.add_argument("spec", help="topic_spec.json 路径")
    ap.add_argument("--catalog", default="", help="可选 cards_catalog.json 路径")
    args = ap.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    cat_path = Path(args.catalog) if args.catalog else Path(__file__).resolve().parent.parent / "assets" / "cards_catalog.json"
    cat_ids = set()
    if cat_path.exists():
        cat = json.loads(cat_path.read_text(encoding="utf-8-sig"))
        cat_ids = {c["id"] for c in (cat.get("cards") or []) if isinstance(c, dict) and c.get("id")}

    errors, warnings = validate_spec(spec, cat_ids)
    status = "PASS" if not errors else "FAIL"
    print(f"[{status}] {args.spec} | segments={len(spec.get('segments', []))} | ERROR={len(errors)} | WARN={len(warnings)}")
    for e in errors:
        print(f"  ERROR: {e}")
    for w in warnings:
        print(f"  WARN:  {w}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
