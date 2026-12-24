#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_gallery.py — 生成纯白可检索 50 张配方卡动态图鉴 gallery/index.html（支持实拍 GIF 预览与一键复制卡名）"""

from __future__ import annotations

import html
import json
from pathlib import Path

CATEGORY_META = {
    "editorial_replica": ("数据与档案拆解", '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/>'),
    "macro_3d": ("3D 宏观与财经舞台", '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20"/>'),
    "trade_balance": ("贸易与资金循环", '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>'),
    "kinetic_motion": ("动态镜头语言", '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'),
    "clean_editorial": ("极简杂志排版", '<rect x="3" y="4" width="7" height="16" rx="1"/><rect x="14" y="4" width="7" height="16" rx="1"/>'),
}

PREVIEW_GIFS = {
    "macro_3d_geo_map_pro": "./previews/macro_3d_geo_map_pro.gif",
    "macro_3d_candlestick_rollercoaster": "./previews/macro_3d_candlestick_rollercoaster.gif",
    "macro_3d_macro_scale_balance": "./previews/macro_3d_macro_scale_balance.gif",
    "macro_3d_vault_stack_bars": "./previews/macro_3d_vault_stack_bars.gif",
    "macro_striped_impact_stat": "./previews/macro_striped_impact_stat.gif",
    "sc_before_after_scrub": "./previews/sc_before_after_scrub.gif",
}


def build_gallery_html(registry: dict) -> str:
    raw_cards = list(registry.get("cards") or [])
    # Surface the 6 animated GIF flagship cards first so visitors see motion above the fold.
    cards = sorted(raw_cards, key=lambda x: (0 if x.get("id") in PREVIEW_GIFS else 1))
    cats = list((registry.get("categories") or {}).keys())
    tabs = [f'<button class="tab on" data-cat="ALL">全部 {len(cards)}</button>']
    for k in cats:
        lbl = CATEGORY_META.get(k, (k, ""))[0]
        cnt = sum(1 for c in cards if c["category"] == k)
        tabs.append(f'<button class="tab" data-cat="{html.escape(k)}">{html.escape(lbl)} ({cnt})</button>')
    tabs.append('<button class="tab" data-cat="FLAGSHIP">动态预览 (6)</button>')

    grid = []
    for idx, c in enumerate(cards, start=1):
        cid = c["id"]
        cat = c["category"]
        lbl, svg_body = CATEGORY_META.get(cat, (cat, CATEGORY_META["clean_editorial"][1]))
        icon_svg = f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{svg_body}</svg>'
        is_flag = "1" if cid in PREVIEW_GIFS else "0"
        prev_html = ""
        if cid in PREVIEW_GIFS:
            prev_html = f'<div class="prev"><img src="{PREVIEW_GIFS[cid]}" alt="{html.escape(c.get("title_zh", cid))}" loading="lazy"/></div>'
        kws = " ".join(c.get("keywords") or [])
        q = (cid + " " + c.get("title_zh", "") + " " + c.get("desc", "") + " " + kws + " " + lbl).lower()
        grid.append(
            f'<article class="card{" flag" if is_flag == "1" else ""}" data-cat="{html.escape(cat)}" data-flag="{is_flag}" data-q="{html.escape(q)}">'
            f'  <div class="c-top"><span class="ic">{icon_svg}</span><span class="cat">{html.escape(lbl)}</span><span class="num">#{idx:02d}</span></div>'
            f'  {prev_html}'
            f'  <div class="c-ttl">{html.escape(c.get("title_zh", cid))}</div>'
            f'  <div class="id-row"><code>{html.escape(cid)}</code><button class="cp" data-id="{html.escape(cid)}">复制</button></div>'
            f'  <p>{html.escape(c["desc"])}</p>'
            f'  <div class="c-foot"><span>{html.escape(c.get("timing_range_sec", ""))}</span><span>SFX: <b>{html.escape(c.get("sfx","none"))}</b></span></div>'
            '</article>'
        )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>bananapai-video-factory · 50 张中性配方卡动态图鉴</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#FFFFFF;color:#111827;font-family:"PingFang SC","Microsoft YaHei UI",-apple-system,sans-serif;line-height:1.55}}
.wrap{{max-width:1280px;margin:0 auto;padding:30px 24px 72px}}
header{{border-bottom:1.5px solid #111827;padding-bottom:18px;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}}
.kicker{{font-size:11.5px;font-weight:800;color:#DC2626;letter-spacing:.08em;margin-bottom:4px}}
h1{{font-size:26px;font-weight:800;letter-spacing:-.02em}}
.sub{{font-size:13px;color:#6B7280;margin-top:4px}}
.search{{border:1px solid #D1D5DB;border-radius:6px;padding:9px 13px;font-size:13px;min-width:260px;background:#FFFFFF}}
.tabs{{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 22px}}
.tab{{background:#FFFFFF;border:1px solid #E5E7EB;color:#374151;padding:6px 13px;border-radius:999px;font-size:12.5px;font-weight:600;cursor:pointer}}
.tab.on{{background:#111827;border-color:#111827;color:#FFFFFF}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(285px,1fr));gap:15px}}
.card{{background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;padding:15px;display:flex;flex-direction:column;gap:9px}}
.card.flag{{border-color:#111827}}
.card:hover{{border-color:#DC2626}}
.c-top{{display:flex;align-items:center;gap:8px}}
.ic{{width:30px;height:30px;background:#FEF2F2;border:1px solid #FECACA;border-radius:6px;display:flex;align-items:center;justify-content:center;flex-shrink:0}}
.cat{{font-size:11.5px;font-weight:700;color:#4B5563}}
.num{{margin-left:auto;font-size:11.5px;font-weight:700;color:#9CA3AF;font-variant-numeric:tabular-nums}}
.prev{{border:1px solid #E5E7EB;border-radius:7px;overflow:hidden;background:#FAFAF8}}
.prev img{{display:block;width:100%;height:auto}}
.c-ttl{{font-size:15px;font-weight:800;color:#111827}}
.id-row{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
.id-row code{{font-size:11.5px;font-weight:700;color:#111827;background:#F3F4F6;padding:2px 6px;border-radius:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.cp{{background:#FFFFFF;border:1px solid #D1D5DB;color:#374151;font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;cursor:pointer;flex-shrink:0}}
.cp:hover{{border-color:#111827;color:#111827}}
.card p{{font-size:12.5px;color:#4B5563;flex:1}}
.c-foot{{display:flex;justify-content:space-between;font-size:11.5px;color:#6B7280;border-top:1px dashed #E5E7EB;padding-top:8px}}
.c-foot b{{color:#111827}}
.toast{{position:fixed;bottom:22px;right:22px;background:#111827;color:#FFFFFF;padding:8px 14px;border-radius:6px;font-size:12.5px;opacity:0;pointer-events:none;transition:opacity .2s}}
.toast.show{{opacity:1}}
footer{{margin-top:28px;font-size:12px;color:#9CA3AF;border-top:1px solid #E5E7EB;padding-top:14px}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="kicker">BANANAPAI-VIDEO-FACTORY · v3.0.0 · 纯白动态配方卡图鉴</div>
      <h1>50 张中性语义 9:16 2K 视觉配方卡（含 6 张动态 GIF 预览）</h1>
      <div class="sub">零硬性配额（无匹配回退 broll_clean）· Natural Earth 110m 公共领域矢量地图 · 零版权音频 · 视频号安全区适配</div>
    </div>
    <input class="search" id="q" type="search" placeholder="搜索卡名、中文场景或触发词..." />
  </header>
  <div class="tabs">{"".join(tabs)}</div>
  <section class="grid" id="grid">{"".join(grid)}</section>
  <footer>MIT 开源 · 配合 scripts/card_router.py + validate_video_spec.py + word_lock_align.py + video_qa_gate.py 使用</footer>
</div>
<div class="toast" id="toast">已复制</div>
<script>
let cur = 'ALL';
const apply = () => {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  document.querySelectorAll('.card').forEach(c => {{
    const okCat = cur === 'ALL' || (cur === 'FLAGSHIP' ? c.dataset.flag === '1' : c.dataset.cat === cur);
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
document.querySelectorAll('.cp').forEach(b => b.addEventListener('click', async () => {{
  try {{ await navigator.clipboard.writeText(b.dataset.id); }} catch (e) {{}}
  const t = document.getElementById('toast');
  t.textContent = '已复制卡名：' + b.dataset.id;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 1400);
}}));
</script>
</body>
</html>
"""


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    reg_file = root / "assets" / "cards_registry.json"
    registry = json.loads(reg_file.read_text(encoding="utf-8-sig"))
    out = root / "gallery" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_gallery_html(registry), encoding="utf-8")
    print(f"[build_gallery] OK -> {out} ({len(registry.get('cards') or [])} cards)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
