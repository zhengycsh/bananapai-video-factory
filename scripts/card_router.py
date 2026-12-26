#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""card_router.py — 50 张配方卡双段式工具：候选提示 + 导演选卡硬校验

推荐工作流（双段式）：
1. 由 Agent 通读完整口播稿，按视觉隐喻吻合度与情绪节奏填写 topic_spec.json（含 card_id + reason）；
2. 用 `--validate-spec topic_spec.json` 校验卡名存在性、冷却期去重与连续 3D 旗舰卡节奏。

直接传入文本/台词行时，仅输出关键词候选提示（宁缺毋滥，无匹配回退 `broll_clean`），不替导演做最终决定。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, List, Optional

REGISTRY_PATH = Path(__file__).resolve().parent.parent / "assets" / "cards_registry.json"
DEFAULT_FALLBACK = "broll_clean"
ENFORCE_PER_EPISODE_QUOTA = False


def load_registry(path: Path = REGISTRY_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def suggest_candidates(text: str, used_recent: Optional[Iterable[str]] = None, limit: int = 3, registry: Optional[dict] = None) -> List[dict]:
    """返回最多 limit 个关键词候选提示（仅供 Agent 导演参考，不替代语义判断）。"""
    reg = registry or load_registry()
    recent = set(used_recent or [])
    scored: List[tuple] = []
    for card in reg.get("cards") or []:
        cid = card["id"]
        if cid in recent:
            continue
        hits = [kw for kw in (card.get("keywords") or []) if kw in text]
        if hits:
            scored.append(((len(hits), sum(len(kw) for kw in hits)), cid, hits))
    scored.sort(reverse=True)
    return [{"card_id": cid, "matched_keywords": hits, "score": list(sc)} for sc, cid, hits in scored[:limit]]


def route_card(text: str, used_recent: Optional[Iterable[str]] = None, registry: Optional[dict] = None) -> str:
    """兼容旧接口：返回得分最高的候选提示，无匹配回退 broll_clean。"""
    cands = suggest_candidates(text, used_recent=used_recent, limit=1, registry=registry)
    if cands:
        return cands[0]["card_id"]
    reg = registry or load_registry()
    return str(reg.get("default_fallback") or DEFAULT_FALLBACK)


def route_script(lines: List[str], window: int = 3) -> List[dict]:
    """逐行输出候选提示与冷却期结果，供 Agent 通读全稿后再拍板选卡。"""
    reg = load_registry()
    history: List[str] = []
    out: List[dict] = []
    for idx, ln in enumerate(lines, start=1):
        recent = history[-window:] if window > 0 else []
        cands = suggest_candidates(ln, used_recent=recent, limit=3, registry=reg)
        picked = cands[0]["card_id"] if cands else str(reg.get("default_fallback") or DEFAULT_FALLBACK)
        if picked != DEFAULT_FALLBACK:
            history.append(picked)
        out.append({"line_no": idx, "text": ln.strip(), "card_id": picked, "candidates": cands})
    return out


def validate_director_picks(spec: dict, cooldown: int = 3, registry: Optional[dict] = None) -> dict:
    """校验 LLM 导演选好的分镜卡：存在性、冷却期去重、连续旗舰 3D 卡密度与选卡理由。"""
    reg = registry or load_registry()
    valid_cards = {c["id"]: c for c in (reg.get("cards") or [])}
    valid_ids = set(valid_cards.keys()) | {DEFAULT_FALLBACK}
    beats = spec.get("beats") or spec.get("scenes") or spec.get("segments") or []
    errors: List[str] = []
    warnings: List[str] = []
    history: List[str] = []
    prev_is_3d = False

    for idx, beat in enumerate(beats, start=1):
        cid = str(beat.get("card_id") or beat.get("recipe_id") or beat.get("card_type") or DEFAULT_FALLBACK).strip()
        if cid not in valid_ids:
            errors.append(f"beat #{idx}: unknown card_id '{cid}'")
            prev_is_3d = False
            continue
        if cid != DEFAULT_FALLBACK:
            recent = history[-cooldown:] if cooldown > 0 else []
            if cid in recent:
                errors.append(f"beat #{idx}: card_id '{cid}' violates cooldown window ({cooldown} beats)")
            reason = str(beat.get("reason") or beat.get("director_note") or "").strip()
            if not reason:
                warnings.append(f"beat #{idx} ({cid}): missing 'reason' explaining visual metaphor")
            is_3d = cid.startswith("macro_3d_") or str(valid_cards.get(cid, {}).get("category", "")) == "macro_3d"
            if is_3d and prev_is_3d:
                warnings.append(f"beat #{idx} ({cid}): consecutive 3D flagship cards; consider inserting broll_clean or kinetic card for pacing")
            prev_is_3d = is_3d
            history.append(cid)
        else:
            prev_is_3d = False

    return {
        "passed": len(errors) == 0,
        "beat_count": len(beats),
        "unique_cards": len(set(history)),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="50 张配方卡双段式工具：候选提示 + 导演选卡校验")
    ap.add_argument("text", nargs="?", default="", help="单句台词文本（返回候选提示）")
    ap.add_argument("--file", default="", help="逐行台词文本文件路径（返回候选提示）")
    ap.add_argument("--validate-spec", default="", help="校验 LLM 导演输出的 topic_spec.json")
    ap.add_argument("--cooldown", type=int, default=3, help="同一非空镜卡冷却间隔（默认 3 幕）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    if args.validate_spec:
        spec = json.loads(Path(args.validate_spec).read_text(encoding="utf-8-sig"))
        res = validate_director_picks(spec, cooldown=args.cooldown)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"[card_router validate] {'PASS' if res['passed'] else 'FAIL'} ({res['beat_count']} beats, {res['unique_cards']} unique cards)")
            for e in res["errors"]:
                print(f"  [ERROR] {e}")
            for w in res["warnings"]:
                print(f"  [WARN]  {w}")
        return 0 if res["passed"] else 1

    if args.file:
        lines = [ln.strip() for ln in Path(args.file).read_text(encoding="utf-8-sig").splitlines() if ln.strip()]
        res = route_script(lines, window=args.cooldown)
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else "\n".join(f"{r['line_no']:02d} [{r['card_id']}] {r['text']}" for r in res))
        return 0
    if not args.text:
        print(DEFAULT_FALLBACK)
        return 0
    cands = suggest_candidates(args.text)
    picked = cands[0]["card_id"] if cands else DEFAULT_FALLBACK
    print(json.dumps({"text": args.text, "card_id": picked, "candidates": cands}, ensure_ascii=False) if args.json else picked)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
