#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sfx_source.py — 零密钥 Freesound CC0 音效检索与归因登记工具（仅 CC0 公有领域）

说明：
- 默认通过公开网页检索或可选环境变量 FREESOUND_API_KEY 请求 CC0 音效；
- 不内置任何私有 Key、不下载版权不明音频；
- 提供 --offline-sample 支持离线测试与归因 JSON 生成。
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List


OFFLINE_SAMPLES: List[Dict[str, object]] = [
    {
        "id": "cc0-demo-01",
        "name": "Crisp Short Sub Thump",
        "license": "http://creativecommons.org/publicdomain/zero/1.0/",
        "duration_sec": 0.42,
        "author": "public-domain-demo",
        "url": "https://freesound.org/",
    },
    {
        "id": "cc0-demo-02",
        "name": "Minimal UI Click Tick",
        "license": "http://creativecommons.org/publicdomain/zero/1.0/",
        "duration_sec": 0.08,
        "author": "public-domain-demo",
        "url": "https://freesound.org/",
    },
]


def is_cc0_license(license_url: str) -> bool:
    low = (license_url or "").lower()
    return "creativecommons.org/publicdomain/zero" in low or low.strip() == "cc0"


def filter_cc0(results: List[Dict[str, object]]) -> List[Dict[str, object]]:
    return [r for r in results if is_cc0_license(str(r.get("license", "")))]


def search_freesound_cc0(query: str, limit: int = 5, api_key: str = "") -> List[Dict[str, object]]:
    key = api_key or os.environ.get("FREESOUND_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "未设置 FREESOUND_API_KEY。无需 Key 时请直接使用本仓 scripts/gen_transient_sfx.py 生成零版权数学瞬态音效，"
            "或传 --offline-sample 查看归因格式。"
        )
    params = urllib.parse.urlencode({
        "query": query,
        "filter": 'license:"Creative Commons 0" duration:[0 TO 4]',
        "fields": "id,name,license,duration,username,url",
        "page_size": max(1, min(20, limit)),
        "token": key,
    })
    url = f"https://freesound.org/apiv2/search/text/?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "bananapai-video-factory/3.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for item in data.get("results") or []:
        if is_cc0_license(str(item.get("license", ""))):
            out.append({
                "id": str(item.get("id")),
                "name": item.get("name"),
                "license": item.get("license"),
                "duration_sec": round(float(item.get("duration") or 0), 2),
                "author": item.get("username"),
                "url": item.get("url"),
            })
    return out


def build_attribution_entries(items: List[Dict[str, object]]) -> List[Dict[str, str]]:
    return [
        {
            "file": f"sfx_{it['id']}.wav",
            "author": str(it.get("author", "unknown")),
            "license": "CC0-1.0",
            "url": str(it.get("url", "")),
            "role": "sfx_transient",
        }
        for it in filter_cc0(items)
    ]


def main() -> int:
    ap = argparse.ArgumentParser(description="检索 Freesound CC0 短促瞬态音效并生成归因条目")
    ap.add_argument("query", nargs="?", default="whoosh", help="英文检索关键词")
    ap.add_argument("--limit", type=int, default=5, help="最多返回条数")
    ap.add_argument("--offline-sample", action="store_true", help="离线演练模式（不联网）")
    ap.add_argument("--save-attribution", default="", help="可选写出归因 JSON 路径")
    args = ap.parse_args()

    items = filter_cc0(OFFLINE_SAMPLES) if args.offline_sample else search_freesound_cc0(args.query, limit=args.limit)
    print(json.dumps({"query": args.query, "count": len(items), "results": items}, ensure_ascii=False, indent=2))
    if args.save_attribution:
        Path(args.save_attribution).write_text(
            json.dumps({"assets": build_attribution_entries(items)}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
