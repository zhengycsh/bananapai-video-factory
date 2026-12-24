#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_gallery.py — 生成纯白极简 28 张配方卡静态图鉴预览页 gallery/index.html（零依赖、零 Emoji）"""

from __future__ import annotations

import html
import json
from pathlib import Path

CATEGORY_META = {
    "opener": ("开场钩子", '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>'),
    "broll": ("实拍空镜", '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="10" r="2"/><path d="m21 15-5-5-7 7"/>'),
    "data": ("数据冲击", '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>'),
    "compare": ("反差对比", '<rect x="3" y="4" width="7" height="16" rx="1"/><rect x="14" y="4" width="7" height="16" rx="1"/>'),
    "metaphor": ("物理隐喻", '<path d="M12 3v18"/><path d="m5 8 7-3 7 3"/><path d="M2 14h6l-3-6-3 6Z"/><path d="M16 14h6l-3-6-3 6Z"/>'),
    "flow": ("因果流程", '<circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="6" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M7.5 11 16.5 7"/><path d="M7.5 13 16.5 17"/>'),
    "list": ("清单结构", '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/>'),
    "structure": ("章节过渡", '<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/>'),
    "evidence": ("证据高亮", '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/>'),
    "map": ("真实矢量地图", '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20"/>'),
    "rank": ("排名聚焦", '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>'),
    "outro": ("收口金句", '<path d="M3 21c3 0 7-1 7-8V5H3v7h4c0 4-2 6-4 7Z"/><path d="M15 21c3 0 7-1 7-8V5h-7v7h4c0 4-2 6-4 7Z"/>'),
}


def build_gallery_html(catalog: dict) -> str:
    cards = catalog.get("cards") or []
    cats = []
    for c in cards:
        k = c["category"]
        if k not in cats:
            cats.append(k)
    tabs = ['<button class="tab on" data-cat="ALL">全部 ' + str(len(cards)) + '</button>']
    for k in cats:
        lbl = CATEGORY_META.get(k, (k, ""))[0]
        cnt = sum(1 for c in cards if c["category"] == k)
        tabs.append(f'<button class="tab" data-cat="{html.escape(k)}">{html.escape(lbl)} ({cnt})</button>')

    grid = []
    for idx, c in enumerate(cards, start=1):
        cat = c["category"]
        lbl, svg_body = CATEGORY_META.get(cat, (cat, CATEGORY_META["list"][1]))
        icon_svg = f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{svg_body}</svg>'
        grid.append(
            f'<article class="card" data-cat="{html.escape(cat)}" data-q="{html.escape((c["id"] + " " + c["desc"] + " " + lbl).lower())}">'
            f'  <div class="c-top"><span class="ic">{icon_svg}</span><span class="cat">{html.escape(lbl)}</span><span class="num">#{idx:02d}</span></div>'
            f'  <h3><code>{html.escape(c["id"])}</code></h3>'
            f'  <p>{html.escape(c["desc"])}</p>'
            f'  <div class="c-foot"><span>SFX: <b>{html.escape(c.get("sfx","none"))}</b></span><span>9:16 2K 安全区适配</span></div>'
            '</article>'
        )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>bananapai-video-factory · 28 张脱敏视觉配方卡图鉴</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#FFFFFF;color:#111827;font-family:"PingFang SC","Microsoft YaHei UI",-apple-system,sans-serif;line-height:1.6}}
.wrap{{max-width:1200px;margin:0 auto;padding:32px 24px 72px}}
header{{border-bottom:1.5px solid #111827;padding-bottom:18px;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}}
.kicker{{font-size:12px;font-weight:700;color:#DC2626;letter-spacing:.06em;margin-bottom:4px}}
h1{{font-size:26px;font-weight:800;letter-spacing:-.02em}}
.sub{{font-size:13px;color:#6B7280;margin-top:4px}}
.search{{border:1px solid #D1D5DB;border-radius:6px;padding:8px 12px;font-size:13px;min-width:240px;background:#FFFFFF}}
.tabs{{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 22px}}
.tab{{background:#FFFFFF;border:1px solid #E5E7EB;color:#374151;padding:6px 12px;border-radius:999px;font-size:12.5px;font-weight:600;cursor:pointer}}
.tab.on{{background:#111827;border-color:#111827;color:#FFFFFF}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(265px,1fr));gap:14px}}
.card{{background:#FFFFFF;border:1px solid #E5E7EB;border-radius:8px;padding:16px;display:flex;flex-direction:column;gap:10px}}
.card:hover{{border-color:#111827}}
.c-top{{display:flex;align-items:center;gap:8px}}
.ic{{width:34px;height:34px;background:#FEF2F2;border:1px solid #FECACA;border-radius:7px;display:flex;align-items:center;justify-content:center;flex-shrink:0}}
.cat{{font-size:12px;font-weight:700;color:#374151}}
.num{{margin-left:auto;font-size:12px;font-weight:700;color:#9CA3AF;font-variant-numeric:tabular-nums}}
h3 code{{font-size:13.5px;font-weight:700;color:#111827;background:#F3F4F6;padding:2px 6px;border-radius:4px}}
.card p{{font-size:13px;color:#4B5563;flex:1}}
.c-foot{{display:flex;justify-content:space-between;font-size:11.5px;color:#6B7280;border-top:1px dashed #E5E7EB;padding-top:8px}}
.c-foot b{{color:#111827}}
footer{{margin-top:28px;font-size:12px;color:#9CA3AF;border-top:1px solid #E5E7EB;padding-top:14px}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="kicker">BANANAPAI-VIDEO-FACTORY · v1.2 · 纯白极简配方卡图鉴</div>
      <h1>28 张纯净脱敏 9:16 2K 视觉配方卡目录</h1>
      <div class="sub">零 cinetic · 零版权音频 · 零 PPT 堆框 · 适配微信视频号防遮挡安全区（152 / 1515 / 930px）</div>
    </div>
    <input class="search" id="q" type="search" placeholder="搜索卡名、场景或音效..." />
  </header>
  <div class="tabs">{"".join(tabs)}</div>
  <section class="grid" id="grid">{"".join(grid)}</section>
  <footer>MIT 开源脱敏目录 · 配合 scripts/validate_video_spec.py + word_lock_align.py + gen_transient_sfx.py + export_jianying_plan.py 使用</footer>
</div>
<script>
let cur = 'ALL';
const apply = () => {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  document.querySelectorAll('.card').forEach(c => {{
    const okCat = cur === 'ALL' || c.dataset.cat === cur;
    const okQ = !q || c.dataset.q.includes(q);
    c.style.display = (okCat && okQ) ? '' : 'none';
  }});
}};
document.querySelectorAll('.tab').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('.tab').forEach(x => x.classList.remove('on'));
  b.classList.add('on');
  cur = b.dataset.cat;
  apply();
}}));
document.getElementById('q').addEventListener('input', apply);
</script>
</body>
</html>
"""


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    catalog = json.loads((root / "assets" / "cards_catalog.json").read_text(encoding="utf-8-sig"))
    out = root / "gallery" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_gallery_html(catalog), encoding="utf-8")
    print(f"[build_gallery] OK -> {out} ({len(catalog.get('cards') or [])} cards)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
