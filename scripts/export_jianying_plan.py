#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""export_jianying_plan.py — 导出可接入 pyJianYingDraft 的原生剪映草稿轨道规划 JSON（零依赖）"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def build_plan(timeline: dict, sfx_dir: str = "./sfx_out") -> dict:
    sz = timeline.get("safe_zone") or {"subtitle_top_px": 1372, "card_top_px": 254, "card_bottom_px": 1332, "right_avoid_x_px": 930}
    video_track = []
    subtitle_track = []
    sfx_track = []
    for s in (timeline.get("shots") or []):
        st_ms = int(round(float(s["start_sec"]) * 1000))
        dur_ms = int(round(float(s["duration_sec"]) * 1000))
        video_track.append({
            "id": s["id"],
            "card_type": s["card_type"],
            "start_ms": st_ms,
            "duration_ms": dur_ms,
            "cue_keyword": s["cue_keyword"],
            "local_trigger_frame": s["local_trigger_frame"],
        })
        subtitle_track.append({
            "id": f"sub_{s['id']}",
            "start_ms": st_ms,
            "duration_ms": dur_ms,
            "text": s["narration"],
            "highlight": s["cue_keyword"],
            "top_px_logical_1080x1920": int(sz.get("subtitle_top_px", 1372)),
            "right_avoid_x_px": int(sz.get("right_avoid_x_px", 930)),
        })
        if s.get("sfx"):
            trig_ms = int(round(float(s["trigger_sec"]) * 1000))
            sfx_track.append({
                "id": f"sfx_{s['id']}",
                "file": f"{sfx_dir.rstrip('/')}/{s['sfx']}.wav",
                "trigger_ms": trig_ms,
                "gain_db": -9.0,
            })

    return {
        "schema": "bananapai-jianying-plan/v1",
        "compatible_with": "GuanYixuan/pyJianYingDraft (Apache-2.0)",
        "canvas": {
            "aspect": timeline.get("aspect", "9:16"),
            "width": int(timeline.get("width", 1440)),
            "height": int(timeline.get("height", 2560)),
            "fps": int(timeline.get("fps", 30)),
        },
        "tracks": {
            "video_cards": video_track,
            "subtitles": subtitle_track,
            "sfx": sfx_track,
        },
        "notes": "请保持旁白 speed=1.0、背景配乐 highpass>=80Hz、总混音 -16.0 LUFS；本规划不包含任何第三方版权音频。",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="将 timeline.json 导出为剪映草稿轨道规划 JSON")
    ap.add_argument("timeline", help="timeline.json 路径")
    ap.add_argument("--sfx-dir", default="./sfx_out", help="瞬态 WAV 音效目录")
    ap.add_argument("-o", "--output", default="out/jianying_draft_plan.json", help="输出路径")
    args = ap.parse_args()

    tl = json.loads(Path(args.timeline).read_text(encoding="utf-8-sig"))
    plan = build_plan(tl, sfx_dir=args.sfx_dir)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[export_jianying_plan] OK -> {out} | video={len(plan['tracks']['video_cards'])} | sfx={len(plan['tracks']['sfx'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
