# Changelog

## v3.0.0 (2026-12-24)

- **50 张中性视觉配方卡与零配额路由**：升级 `assets/cards_registry.json`（保留原 28 张语义基础卡映射兼容，扩充至 50 张中性命名高质量配方卡，含 4 张 3D 旗舰卡），新增 `scripts/card_router.py`（严格语境匹配、零硬性配额，无自然匹配回退 `broll_clean`）。
- **Natural Earth 110m 真实矢量世界地图**：引入公共领域 `assets/countries-110m.json`（177 国 TopoJSON）与 `templates/GeoMap3DPro.tsx`，严禁手绘简笔假地图。
- **导演闸门与分类镜头规格**：新增 `references/director_gate.md` 与 `references/shots/` 四份分类规格（节奏区间、缓动曲线、输入属性、反面禁区）。
- **音频与开源音效工具链**：新增零密钥 Freesound CC0 检索与归因工具 `scripts/sfx_source.py`、可插拔 `scripts/tts_adapter.example.py`；`clean_audio_mix.py` 增加响度范围提醒与 0–15s 试听切片说明。绝不含任何第三方版权/UVR 提取音频。
- **SRT 字幕与 FFmpeg 成片质检**：`word_lock_align.py` 新增智能断行 SRT 导出与 `assets/sample_whisper_words.json`；新增 `scripts/video_qa_gate.py`（`blackdetect` 黑帧检测、EBU R128 响度校验与抽帧缩略接触表）。
- **协议闸门修复与自检全绿**：`gate_licenses.py` 增加 `# license-banlist` 显式白名单注释，消除扫描自身禁词常量时的误报，本仓库自检达 `ERROR=0 | WARN=0`。
- **动态预览图鉴与旗舰文档**：重做 `gallery/index.html`（支持检索、分类筛选、一键复制卡名，内置 6 张核心配方卡实拍动态 GIF 预览）；新增 `templates/teleprompter_export.html`、6 宫格拼贴图 `docs/cover_collage.png`、封面 SVG、工作流 GIF 与 `README.en.md`。

## v2.0.0 (2026-12-24)

- 初始 28 张脱敏语义配方卡、`validate_video_spec.py`、`gen_transient_sfx.py` 与 10 份 Remotion 骨架组件。
