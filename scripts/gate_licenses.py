#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gate_licenses.py — 视频工程协议与禁用依赖硬拦截闸门（零依赖，支持 # license-banlist 白名单注释）"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import List, Tuple

HARD_BLOCK_RE = [
    (re.compile(r"\bcinetic\b", re.I), "永久禁用库"),  # license-banlist
    (re.compile(r"video-talkcraft|onetake", re.I), "PolyForm 非商用限制项目"),  # license-banlist
    (re.compile(r"sfx_xiaolin_uvr", re.I), "仅供本机自用的 UVR 提取音效（严禁开源分发）"),  # license-banlist
    (re.compile(r"make_harmonic_bed", re.I), "连续低频正弦波嗡嗡底噪函数（全系统禁用）"),  # license-banlist
    (re.compile(r"polyform\s+noncommercial", re.I), "PolyForm Noncommercial 协议"),  # license-banlist
]

WARN_RE = [
    (re.compile(r"\bagpl-?3\.0\b|\bgpl-?3\.0\b|\bbsl\s*1\.1\b", re.I), "强传染/受限协议标识，请确认未直接拷贝源码"),  # license-banlist
]

MEDIA_EXTS = {".wav", ".mp3", ".m4a", ".mp4", ".mov", ".png", ".jpg", ".jpeg", ".webp"}
SKIP_NAMES = {"gate_licenses.py", "ATTRIBUTION.md", "README.md", "README.en.md", "SKILL.md", "CHANGELOG.md"}


def scan_path(target: Path, attribution_file: Path | None = None) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    files = [target] if target.is_file() else sorted(
        p for p in target.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and ".git" not in p.parts
    )
    attributed = set()
    if attribution_file and attribution_file.exists():
        data = json.loads(attribution_file.read_text(encoding="utf-8-sig"))
        for a in (data.get("assets") or []):
            if a.get("file"):
                attributed.add(Path(a["file"]).name.lower())

    for p in files:
        if p.name in SKIP_NAMES:
            continue
        if p.suffix.lower() in {".py", ".json", ".ts", ".tsx", ".js", ".jsx", ".md", ".yaml", ".yml", ".html"}:
            # Skip explicit banlist definition lines marked with `# license-banlist`
            # or JSON entries inside a `"banned_sources": [...]` array.
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
            in_banned_json = False
            for lineno, line in enumerate(lines, start=1):
                if '"banned_sources"' in line:
                    in_banned_json = "]" not in line
                    continue
                if in_banned_json:
                    if "]" in line:
                        in_banned_json = False
                    continue
                if "license-banlist" in line:
                    continue
                for rx, reason in HARD_BLOCK_RE:
                    if rx.search(line):
                        errors.append(f"[{p.name}:L{lineno}] {reason}")
                for rx, reason in WARN_RE:
                    if rx.search(line):
                        warnings.append(f"[{p.name}:L{lineno}] {reason}")
        elif p.suffix.lower() in MEDIA_EXTS and attribution_file is not None:
            if p.name.lower() not in attributed:
                warnings.append(f"[{p.name}] 媒体文件未在 attribution.json 中登记来源与协议")

    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="检查视频工程目录或 JSON 文件是否存在协议/禁用库风险")
    ap.add_argument("target", help="待扫描目录或文件路径")
    ap.add_argument("--attribution", default="", help="可选 attribution.json 路径")
    args = ap.parse_args()

    attr = Path(args.attribution) if args.attribution else None
    errors, warnings = scan_path(Path(args.target), attribution_file=attr)
    status = "PASS" if not errors else "FAIL"
    print(f"[gate_licenses] {status} | ERROR={len(errors)} | WARN={len(warnings)}")
    for e in errors:
        print(f"  ERROR: {e}")
    for w in warnings:
        print(f"  WARN:  {w}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
