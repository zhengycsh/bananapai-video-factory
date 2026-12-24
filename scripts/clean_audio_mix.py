#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""clean_audio_mix.py — 零嗡鸣电影声场混音与 -16 LUFS 终审切片脚本（FFmpeg 封装，零第三方 Python 依赖）

功能：
1. 背景器乐强制执行 highpass=f=80（去闷响，严禁 50–120Hz 连续正弦底噪）
2. 旁白 + 器乐轻柔垫底（可选 ducking）+ 短瞬态 SFX 混音至目标 -16.0 LUFS
3. 自动导出前 0–15s 试听片 qa_0_15s_sfx.mp3，方便人工复听排查微弱底噪
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def build_ffmpeg_cmd(
    voice: str,
    bgm: str,
    out_wav: str,
    bgm_db: float = -22.0,
    target_lufs: float = -16.0,
    highpass_hz: int = 80,
) -> list:
    if bgm:
        flt = (
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo[v];"
            f"[1:a]aresample=48000,highpass=f={highpass_hz},volume={bgm_db}dB,"
            f"aformat=channel_layouts=stereo[b];"
            f"[b][v]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[bd];"
            f"[v][bd]amix=inputs=2:duration=first:dropout_transition=2,"
            f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11[out]"
        )
        return [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", voice, "-stream_loop", "-1", "-i", bgm,
            "-filter_complex", flt, "-map", "[out]",
            "-c:a", "pcm_s16le", "-ar", "48000", out_wav,
        ]
    return [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", voice,
        "-af", f"aresample=48000,highpass=f=60,loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
        "-c:a", "pcm_s16le", "-ar", "48000", out_wav,
    ]


def main() -> int:
    ap = argparse.ArgumentParser(description="零嗡鸣 -16 LUFS 混音并导出 0–15s 复听切片")
    ap.add_argument("--voice", required=True, help="旁白音轨（speed=1.0）")
    ap.add_argument("--bgm", default="", help="可选干净无版权真实器乐/钢琴曲")
    ap.add_argument("-o", "--output", default="out/master_mix.wav", help="输出混音 WAV")
    ap.add_argument("--qa-slice", default="out/qa_0_15s_sfx.mp3", help="0–15s 复听切片路径")
    ap.add_argument("--target-lufs", type=float, default=-16.0, help="目标响度 LUFS（默认 -16.0）")
    ap.add_argument("--dry-run", action="store_true", help="仅打印 FFmpeg 命令")
    args = ap.parse_args()

    cmd = build_ffmpeg_cmd(args.voice, args.bgm, args.output, target_lufs=args.target_lufs)
    if not (-17.0 <= args.target_lufs <= -15.0):
        print(f"[WARN] 目标响度 {args.target_lufs} LUFS 超出短视频常用区间 [-17.0, -15.0] LUFS")
    if args.dry_run:
        print(" ".join(cmd))
        return 0
    if not shutil.which("ffmpeg"):
        raise SystemExit("ERROR: 未检测到 ffmpeg，请先安装并加入 PATH。")
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    Path(args.qa_slice).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.output, "-t", "15", "-b:a", "192k", args.qa_slice],
        check=True,
    )
    print(f"[clean_audio_mix] OK -> {args.output} | qa_slice={args.qa_slice}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
