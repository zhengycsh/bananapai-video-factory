#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""word_lock_align.py — Whisper 词级时间戳 → 0–1 帧精准锁帧 timeline.json 生成器（零依赖）"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional


def find_keyword_time(words: List[dict], keyword: str, fallback_start: float, seg_dur: float, narration: str) -> tuple:
    """Match cue_keyword inside Whisper words[] list; return (trigger_sec, matched_exact)."""
    if not keyword:
        return fallback_start, False
    if words:
        joined = ""
        spans = []
        for w in words:
            tok = str(w.get("word") or w.get("text") or "").strip()
            st = float(w.get("start", fallback_start))
            s0 = len(joined)
            joined += tok
            spans.append((s0, len(joined), st))
        idx = joined.find(keyword)
        if idx >= 0:
            for s0, s1, st in spans:
                if s0 <= idx < s1:
                    return round(st, 3), True
    # Honest proportional estimate flagged with matched_exact=False
    pos = narration.find(keyword)
    if pos >= 0 and len(narration) > 0:
        est = fallback_start + (pos / max(1, len(narration))) * seg_dur
        return round(est, 3), False
    return round(fallback_start, 3), False


def build_timeline(spec: dict, words: Optional[List[dict]] = None) -> dict:
    fps = int(spec.get("fps") or 30)
    gap = float((spec.get("audio") or {}).get("gap_seconds") or 0.55)
    cursor_sec = 0.0
    shots = []
    exact_hits = 0

    for seg in (spec.get("segments") or []):
        dur = float(seg.get("duration_sec") or 2.5)
        nar = str(seg.get("narration") or "")
        cue = str(seg.get("cue_keyword") or "")
        trig_sec, exact = find_keyword_time(words or [], cue, cursor_sec, dur, nar)
        if exact:
            exact_hits += 1
        start_f = int(round(cursor_sec * fps))
        dur_f = max(1, int(round(dur * fps)))
        trig_f = int(round(trig_sec * fps))
        shots.append({
            "id": seg.get("id"),
            "card_type": seg.get("card_type"),
            "start_sec": round(cursor_sec, 3),
            "duration_sec": round(dur, 3),
            "start_frame": start_f,
            "duration_frames": dur_f,
            "cue_keyword": cue,
            "trigger_sec": trig_sec,
            "trigger_frame": trig_f,
            "local_trigger_frame": max(0, trig_f - start_f),
            "word_locked_exact": exact,
            "sfx": seg.get("sfx", ""),
            "narration": nar,
        })
        cursor_sec += dur + gap

    return {
        "project_id": spec.get("project_id", "untitled"),
        "aspect": spec.get("aspect", "9:16"),
        "width": int(spec.get("width") or 1440),
        "height": int(spec.get("height") or 2560),
        "fps": fps,
        "total_duration_sec": round(cursor_sec, 3),
        "total_frames": int(round(cursor_sec * fps)),
        "exact_word_locks": exact_hits,
        "total_shots": len(shots),
        "sync_mode": "whisper_exact" if words and exact_hits > 0 else "estimated_preview",
        "safe_zone": spec.get("safe_zone") or {},
        "shots": shots,
    }


def _fmt_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def wrap_zh_subtitle(text: str, max_chars: int = 16) -> str:
    t = text.strip()
    if len(t) <= max_chars:
        return t
    mid = len(t) // 2
    for i in range(max(4, mid - 4), min(len(t) - 3, mid + 5)):
        if t[i] in "，、；：。！？ ":
            return t[: i + 1].strip() + "\n" + t[i + 1 :].strip()
    return t[:max_chars] + "\n" + t[max_chars:]


def export_srt(timeline: dict, max_chars: int = 16) -> str:
    blocks = []
    for idx, sh in enumerate(timeline.get("shots") or [], start=1):
        nar = str(sh.get("narration") or "").strip()
        if not nar:
            continue
        st = float(sh.get("start_sec") or 0.0)
        et = st + float(sh.get("duration_sec") or 2.0)
        blocks.append(f"{idx}\n{_fmt_srt_ts(st)} --> {_fmt_srt_ts(et)}\n{wrap_zh_subtitle(nar, max_chars)}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def main() -> int:
    ap = argparse.ArgumentParser(description="将 topic_spec.json 与可选 Whisper words[] 对齐为 timeline.json（可选导出 SRT）")
    ap.add_argument("spec", help="topic_spec.json 路径")
    ap.add_argument("--timestamps", default="", help="可选 Whisper 词级时间戳 JSON（含 words[]）")
    ap.add_argument("-o", "--output", default="out/timeline.json", help="输出 timeline.json 路径")
    ap.add_argument("--srt-out", default="", help="可选同步导出智能断行 SRT 字幕路径")
    args = ap.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    words = []
    if args.timestamps and Path(args.timestamps).exists():
        ts = json.loads(Path(args.timestamps).read_text(encoding="utf-8-sig"))
        words = ts.get("words") if isinstance(ts, dict) else ts
    tl = build_timeline(spec, words=words)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.srt_out:
        sp = Path(args.srt_out)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(export_srt(tl), encoding="utf-8")
    print(f"[word_lock_align] OK -> {out} | shots={tl['total_shots']} | exact={tl['exact_word_locks']} | mode={tl['sync_mode']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
