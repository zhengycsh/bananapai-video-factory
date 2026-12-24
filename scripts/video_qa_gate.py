#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""video_qa_gate.py — 成片黑帧检测、响度核验与接触表抽帧质检闸门（FFmpeg 封装）"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List


def parse_blackdetect(stderr_text: str) -> List[Dict[str, float]]:
    hits = []
    for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", stderr_text):
        hits.append({
            "start": float(m.group(1)),
            "end": float(m.group(2)),
            "duration": float(m.group(3)),
        })
    return hits


def parse_ebur128_i(stderr_text: str) -> float | None:
    m = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", stderr_text)
    return float(m[-1]) if m else None


def check_video(video_path: Path, contact_sheet: Path | None = None, target_lufs: float = -16.0) -> Dict:
    if not video_path.is_file():
        return {"passed": False, "error": f"找不到视频文件：{video_path}"}
    if not shutil.which("ffmpeg"):
        return {"passed": False, "error": "本机未检测到 ffmpeg，无法执行 blackdetect / ebur128 检测。"}

    black_proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(video_path),
            "-vf", "blackdetect=d=0.08:pix_th=0.08",
            "-an", "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )
    blacks = parse_blackdetect(black_proc.stderr)

    loud_proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(video_path),
            "-af", "ebur128=framelog=verbose",
            "-vn", "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )
    measured_lufs = parse_ebur128_i(loud_proc.stderr)
    warnings: List[str] = []
    if measured_lufs is not None and abs(measured_lufs - target_lufs) > 1.5:
        warnings.append(f"综合响度 {measured_lufs} LUFS 偏离目标 {target_lufs} LUFS 超过 1.5 dB")

    if contact_sheet is not None:
        contact_sheet.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(video_path),
                "-vf", "fps=1/3,scale=270:-1,tile=4x3",
                "-frames:v", "1", str(contact_sheet),
            ],
            check=False,
        )

    passed = len(blacks) == 0
    return {
        "passed": passed,
        "video": str(video_path),
        "black_segments": blacks,
        "measured_lufs": measured_lufs,
        "target_lufs": target_lufs,
        "warnings": warnings,
        "contact_sheet": str(contact_sheet) if contact_sheet else "",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="FFmpeg 成片黑帧检测、响度检查与接触表抽帧")
    ap.add_argument("video", help="待检测 MP4/MOV 视频路径")
    ap.add_argument("--contact-sheet", default="", help="可选导出 4×3 接触表 PNG 路径")
    ap.add_argument("--target-lufs", type=float, default=-16.0, help="目标综合响度 LUFS")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    sheet = Path(args.contact_sheet) if args.contact_sheet else None
    res = check_video(Path(args.video), contact_sheet=sheet, target_lufs=args.target_lufs)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if res.get("passed") else "FAIL"
        print(f"[video_qa_gate] {status} | blacks={len(res.get('black_segments', []))} | lufs={res.get('measured_lufs')}")
        if res.get("error"):
            print(f"  ERROR: {res['error']}")
        for w in res.get("warnings", []):
            print(f"  WARN:  {w}")
    return 0 if res.get("passed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
