#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""safe_zone_overlay.py — 零依赖生成 9:16 微信视频号防遮挡安全区透明遮罩 PNG（1440×2560 或 1080×1920）

用法：
    python scripts/safe_zone_overlay.py -o out/safe_zone_2k.png --width 1440 --height 2560
说明：
    仅使用 Python 标准库 (struct/zlib)，无需 Pillow/OpenCV。
    半透明红区 = 平台 UI 遮挡禁区（顶部状态栏 0–152px / 底部文案区 1515–1920px / 右侧点赞「弹」栏 x>930px，按逻辑 1080×1920 等比缩放）。
    透明中心区 = 安全内容区域（主卡 254–1332px，字幕 top=1372px）。
"""

from __future__ import annotations

import argparse
import struct
import zlib
from pathlib import Path


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def generate_overlay_png(out_path: Path, width: int = 1440, height: int = 2560) -> None:
    sx = width / 1080.0
    sy = height / 1920.0
    top_avoid = int(round(152 * sy))
    bot_avoid = int(round(1515 * sy))
    right_avoid = int(round(930 * sx))
    cap_top = int(round(162 * sy))
    card_top = int(round(254 * sy))
    card_bot = int(round(1332 * sy))
    sub_top = int(round(1372 * sy))
    left_safe = int(round(64 * sx))

    red_fill = bytes((220, 38, 38, 92))      # semi-transparent crimson forbidden zone
    green_line = bytes((15, 118, 110, 210)) # crisp teal safe guide line
    clear = bytes((0, 0, 0, 0))

    raw_rows = bytearray()
    for y in range(height):
        raw_rows.append(0)  # PNG filter type 0 (None)
        if y < top_avoid or y >= bot_avoid:
            raw_rows += red_fill * width
        elif y in (cap_top, card_top, card_bot, sub_top):
            raw_rows += clear * left_safe
            raw_rows += green_line * (right_avoid - left_safe)
            raw_rows += red_fill * (width - right_avoid)
        else:
            raw_rows += clear * right_avoid
            raw_rows += red_fill * (width - right_avoid)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)  # RGBA 8-bit
    idat = zlib.compress(bytes(raw_rows), level=6)
    png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(png)


def main() -> int:
    ap = argparse.ArgumentParser(description="生成 9:16 微信视频号防遮挡安全区透明 PNG 遮罩")
    ap.add_argument("-o", "--output", default="out/safe_zone_2k.png", help="输出 PNG 路径")
    ap.add_argument("--width", type=int, default=1440, help="宽度（默认 1440）")
    ap.add_argument("--height", type=int, default=2560, help="高度（默认 2560）")
    args = ap.parse_args()
    out = Path(args.output)
    generate_overlay_png(out, args.width, args.height)
    print(f"[safe_zone_overlay] OK -> {out} ({args.width}x{args.height}, {out.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
