#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_attribution.py — 根据 attribution.json 自动生成规范的逐文件 ATTRIBUTION.md"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def render_markdown(data: dict) -> str:
    proj = data.get("project", "Video Project")
    lines = [
        f"# Attribution — {proj}",
        "",
        "| 文件 / 资源 | 作者 / 来源 | 协议 | 一手链接 | 用途说明 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for a in (data.get("assets") or []):
        lines.append(
            f"| `{a.get('file','')}` | {a.get('author','')} | `{a.get('license','')}` | {a.get('url','')} | {a.get('role','')} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="生成规范的逐文件素材署名报告 ATTRIBUTION.md")
    ap.add_argument("input", help="attribution.json 路径")
    ap.add_argument("-o", "--output", default="out/ATTRIBUTION.md", help="输出 Markdown 路径")
    args = ap.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_markdown(data), encoding="utf-8")
    print(f"[build_attribution] OK -> {out} ({len(data.get('assets') or [])} assets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
