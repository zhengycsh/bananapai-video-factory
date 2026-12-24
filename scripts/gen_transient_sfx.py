#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_transient_sfx.py — 零依赖、100% 原创纯数学短瞬态电影音效合成器

特点：
- 仅使用 Python 标准库 (math/random/struct/wave)，零版权风险、零第三方音频依赖
- 全部音效严格采用短促瞬态衰减包络（0.08s–0.48s）+ 高通平滑，绝对杜绝连续 50–120Hz 正弦波嗡嗡电流底噪
"""

from __future__ import annotations

import argparse
import math
import random
import struct
import wave
from pathlib import Path
from typing import List

SR = 48000


def write_wav(path: Path, samples: List[float], peak: float = 0.85) -> None:
    mx = max((abs(x) for x in samples), default=1.0) or 1.0
    scale = peak / mx
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s * scale))
            frames += struct.pack("<h", int(v * 32767.0))
        wf.writeframes(bytes(frames))


def highpass_one_pole(samples: List[float], cutoff_hz: float = 95.0) -> List[float]:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = rc / (rc + dt)
    out = [0.0] * len(samples)
    prev_x = 0.0
    prev_y = 0.0
    for i, x in enumerate(samples):
        y = alpha * (prev_y + x - prev_x)
        out[i] = y
        prev_x = x
        prev_y = y
    return out


def synth_cinema_drop() -> List[float]:
    """Short 0.46s clean cinema pitch-drop impact (135Hz -> 48Hz, zero sustained hum)."""
    n = int(SR * 0.46)
    phase = 0.0
    out = []
    rng = random.Random(42)
    for i in range(n):
        t = i / SR
        freq = 48.0 + (135.0 - 48.0) * math.exp(-t * 11.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(min(1.0, t / 0.006) * math.pi * 0.5) * math.exp(-t * 8.5)
        click = rng.uniform(-0.18, 0.18) * math.exp(-t * 140.0)
        out.append((math.sin(phase) + click) * env)
    return highpass_one_pole(out, 40.0)


def synth_ui_tick() -> List[float]:
    """Crisp 0.07s mechanical tick for checklist / comparison reveals."""
    n = int(SR * 0.07)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 90.0)
        val = 0.7 * math.sin(2.0 * math.pi * 1650.0 * t) + 0.3 * math.sin(2.0 * math.pi * 3100.0 * t)
        out.append(val * env)
    return highpass_one_pole(out, 200.0)


def synth_whoosh_burst() -> List[float]:
    """Airy 0.32s band-limited filtered noise whoosh for card transitions."""
    n = int(SR * 0.32)
    rng = random.Random(7)
    raw = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    out = []
    lp = 0.0
    for i, x in enumerate(raw):
        t = i / SR
        progress = t / 0.32
        alpha = 0.04 + 0.22 * math.sin(progress * math.pi)
        lp = lp + alpha * (x - lp)
        env = (math.sin(progress * math.pi)) ** 1.6
        out.append(lp * env)
    return highpass_one_pole(out, 180.0)


def synth_paper_snap() -> List[float]:
    """Clean 0.14s tactile paper-card slide/snap cue."""
    n = int(SR * 0.14)
    rng = random.Random(99)
    out = []
    prev = 0.0
    for i in range(n):
        t = i / SR
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - 0.82 * prev
        prev = noise
        env = math.sin(min(1.0, t / 0.012) * math.pi * 0.5) * math.exp(-t * 28.0)
        out.append(hp * env)
    return highpass_one_pole(out, 450.0)


def main() -> int:
    ap = argparse.ArgumentParser(description="生成 4 枚 100% 原创零版权短瞬态电影 WAV 音效")
    ap.add_argument("--out-dir", default="./sfx_out", help="输出目录")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    bank = {
        "cinema_drop.wav": synth_cinema_drop(),
        "ui_tick.wav": synth_ui_tick(),
        "whoosh_burst.wav": synth_whoosh_burst(),
        "paper_snap.wav": synth_paper_snap(),
    }
    for name, samples in bank.items():
        p = out_dir / name
        write_wav(p, samples)
        print(f"[SFX] {p} | {len(samples) / SR:.2f}s | {p.stat().st_size} B | clean transient (no hum)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
