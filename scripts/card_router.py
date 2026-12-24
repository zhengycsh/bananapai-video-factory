#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""card_router.py — 50 张中性视觉配方卡的严格语境路由器（零硬性配额，宁缺毋滥）

无自然语义高度匹配时，一律回退到干净实拍空镜 `broll_clean`。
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


def route_card(text: str, used_recent: Optional[Iterable[str]] = None, registry: Optional[dict] = None) -> str:
    reg = registry or load_registry()
    recent = set(used_recent or [])
    best_id = ""
    best_score = (0, 0)  # (keyword hit count, total matched char length)
    for card in reg.get("cards") or []:
        cid = card["id"]
        if cid in recent:
            continue
        hits = [kw for kw in (card.get("keywords") or []) if kw in text]
        if hits:
            score = (len(hits), sum(len(kw) for kw in hits))
            if score > best_score:
                best_score = score
                best_id = cid
    return best_id or str(reg.get("default_fallback") or DEFAULT_FALLBACK)


def route_script(lines: List[str], window: int = 3) -> List[dict]:
    reg = load_registry()
    history: List[str] = []
    out: List[dict] = []
    for idx, ln in enumerate(lines, start=1):
        recent = history[-window:] if window > 0 else []
        picked = route_card(ln, used_recent=recent, registry=reg)
        if picked != DEFAULT_FALLBACK:
            history.append(picked)
        out.append({"line_no": idx, "text": ln.strip(), "card_id": picked})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="按台词语义严格路由 50 张配方卡（无硬性配额）")
    ap.add_argument("text", nargs="?", default="", help="单句台词文本")
    ap.add_argument("--file", default="", help="可选逐行台词文本文件路径")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    if args.file:
        lines = [ln.strip() for ln in Path(args.file).read_text(encoding="utf-8-sig").splitlines() if ln.strip()]
        res = route_script(lines)
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else "\n".join(f"{r['line_no']:02d} [{r['card_id']}] {r['text']}" for r in res))
        return 0
    if not args.text:
        print(DEFAULT_FALLBACK)
        return 0
    picked = route_card(args.text)
    print(json.dumps({"text": args.text, "card_id": picked}, ensure_ascii=False) if args.json else picked)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
