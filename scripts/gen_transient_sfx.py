#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_transient_sfx.py — v1.5 零依赖、8 枚原创纯数学短瞬态电影音效合成器 + 无嗡鸣自检

特点：
- 仅用 Python 标准库 (math/random/struct/wave)，零版权风险
- 8 枚常用瞬态 cue：cinema_drop / ui_tick / whoosh_burst / paper_snap / sub_thump / soft_rise / alert_ping / shutter_click
- 内置 verify_clean_transient()：校验直流偏移 <0.02 且尾部 15% RMS 迅速衰减，杜绝连续 50–120Hz 嗡嗡底噪
"""

from __future__ import annotations

import argparse
import math
import random
import struct
import wave
from pathlib import Path
from typing import Dict, List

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
    px = py = 0.0
    for i, x in enumerate(samples):
        y = alpha * (py + x - px)
        out[i] = y
        px, py = x, y
    return out


def verify_clean_transient(samples: List[float], max_dur_sec: float = 0.8) -> dict:
    dur = len(samples) / SR
    mean_dc = abs(sum(samples) / max(1, len(samples)))
    peak = max((abs(x) for x in samples), default=0.0) or 1.0
    tail_n = max(1, int(len(samples) * 0.15))
    tail_rms = math.sqrt(sum(x * x for x in samples[-tail_n:]) / tail_n) / peak
    ok = dur <= max_dur_sec and mean_dc < 0.02 and tail_rms < 0.25
    return {"ok": ok, "dur_sec": round(dur, 3), "dc_offset": round(mean_dc, 5), "tail_rms_ratio": round(tail_rms, 4)}


def synth_cinema_drop() -> List[float]:
    n, phase, rng, out = int(SR * 0.46), 0.0, random.Random(42), []
    for i in range(n):
        t = i / SR
        freq = 48.0 + (135.0 - 48.0) * math.exp(-t * 11.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(min(1.0, t / 0.006) * math.pi * 0.5) * math.exp(-t * 8.5)
        click = rng.uniform(-0.18, 0.18) * math.exp(-t * 140.0)
        out.append((math.sin(phase) + click) * env)
    return highpass_one_pole(out, 40.0)


def synth_sub_thump() -> List[float]:
    n, phase, out = int(SR * 0.28), 0.0, []
    for i in range(n):
        t = i / SR
        freq = 56.0 + 74.0 * math.exp(-t * 18.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(min(1.0, t / 0.004) * math.pi * 0.5) * math.exp(-t * 13.0)
        out.append(math.sin(phase) * env)
    return highpass_one_pole(out, 45.0)


def synth_ui_tick() -> List[float]:
    n, out = int(SR * 0.07), []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 90.0)
        out.append((0.7 * math.sin(2.0 * math.pi * 1650.0 * t) + 0.3 * math.sin(2.0 * math.pi * 3100.0 * t)) * env)
    return highpass_one_pole(out, 200.0)


def synth_alert_ping() -> List[float]:
    n, out = int(SR * 0.24), []
    for i in range(n):
        t = i / SR
        env = math.sin(min(1.0, t / 0.005) * math.pi * 0.5) * math.exp(-t * 17.0)
        out.append((0.65 * math.sin(2.0 * math.pi * 1180.0 * t) + 0.35 * math.sin(2.0 * math.pi * 1770.0 * t)) * env)
    return highpass_one_pole(out, 300.0)


def synth_whoosh_burst() -> List[float]:
    n, rng, lp, out = int(SR * 0.32), random.Random(7), 0.0, []
    for i in range(n):
        p = i / n
        lp = lp + (0.04 + 0.22 * math.sin(p * math.pi)) * (rng.uniform(-1.0, 1.0) - lp)
        out.append(lp * (math.sin(p * math.pi) ** 1.6))
    return highpass_one_pole(out, 180.0)


def synth_soft_rise() -> List[float]:
    n, rng, lp, out = int(SR * 0.42), random.Random(19), 0.0, []
    for i in range(n):
        p = i / n
        lp = lp + (0.03 + 0.35 * p * p) * (rng.uniform(-1.0, 1.0) - lp)
        env = (p ** 1.4) * (max(0.0, (1.0 - p) / 0.28) ** 1.4 if p > 0.72 else 1.0)
        out.append(lp * env)
    return highpass_one_pole(out, 220.0)


def synth_paper_snap() -> List[float]:
    n, rng, prev, out = int(SR * 0.14), random.Random(99), 0.0, []
    for i in range(n):
        t = i / SR
        x = rng.uniform(-1.0, 1.0)
        hp = x - 0.82 * prev
        prev = x
        env = math.sin(min(1.0, t / 0.012) * math.pi * 0.5) * math.exp(-t * 28.0)
        out.append(hp * env)
    return highpass_one_pole(out, 450.0)


def synth_shutter_click() -> List[float]:
    n, rng, out = int(SR * 0.09), random.Random(73), []
    for i in range(n):
        t = i / SR
        burst1 = rng.uniform(-1.0, 1.0) * math.exp(-t * 160.0)
        burst2 = rng.uniform(-0.8, 0.8) * math.exp(-max(0.0, t - 0.032) * 190.0) if t >= 0.032 else 0.0
        out.append(burst1 + burst2)
    return highpass_one_pole(out, 600.0)


def generate_bank() -> Dict[str, List[float]]:
    return {
        "cinema_drop.wav": synth_cinema_drop(),
        "sub_thump.wav": synth_sub_thump(),
        "ui_tick.wav": synth_ui_tick(),
        "alert_ping.wav": synth_alert_ping(),
        "whoosh_burst.wav": synth_whoosh_burst(),
        "soft_rise.wav": synth_soft_rise(),
        "paper_snap.wav": synth_paper_snap(),
        "shutter_click.wav": synth_shutter_click(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="生成 8 枚 100% 原创零版权短瞬态电影 WAV 音效")
    ap.add_argument("--out-dir", default="./sfx_out", help="输出目录")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    for name, samples in generate_bank().items():
        chk = verify_clean_transient(samples)
        p = out_dir / name
        write_wav(p, samples)
        status = "OK" if chk["ok"] else "WARN"
        print(f"[SFX:{status}] {p} | {chk['dur_sec']:.2f}s | tail_rms={chk['tail_rms_ratio']} | dc={chk['dc_offset']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
