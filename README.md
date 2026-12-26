<p align="center">
  <img src="./docs/readme-cover.png" alt="9:16 真 2K 竖屏知识短视频工厂" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v5.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-standard-4B5563?style=flat-square"></a>
  <img alt="Cards" src="https://img.shields.io/badge/recipe_cards-50-374151?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <strong>中文</strong> · <a href="./README.en.md">English</a> ·
  <a href="#旗舰镜头预览">镜头预览</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#流水线与脚本">流水线</a> ·
  <a href="#五类配方卡一览">50 张配方卡</a> ·
  <a href="#常见问题与边界">边界说明</a>
</p>

> 让大模型用代码做竖屏科普视频，最常翻车成四件事：拿文字方框充当 PPT、手绘一个歪歪扭扭的假地图、塞入刺耳嗡嗡电流底噪、发上视频号才发现字幕被点赞栏挡住。这个仓库就是专门拦住这四件事的工程底座。

核心围绕三件事组织：**50 张零配额中性配方卡 + 真实 Natural Earth 110m 矢量世界地图 + 确定性声画与协议质检**。不需要订阅生视频模型，全套校验、选卡、词锁 SRT、瞬态音效合成和协议闸门都是纯 Python 3.9+ 零第三方依赖。

<p align="center">
  <img src="./docs/workflow_video.gif" alt="9:16 2K 竖屏短视频分镜与质检流程" width="100%">
</p>

## 旗舰镜头预览

![6 张旗舰动效配方卡动态效果拼贴预览](./docs/cover_collage.png)

双击打开 [`gallery/index.html`](./gallery/index.html)，可以按 5 大分类筛选、关键词检索、看 **6 张实时动态 GIF 预览**，并一键复制任意卡名。下面是一张图鉴页的完整实拍截图：

![纯白可检索配方卡动态图鉴预览](./docs/gallery_preview.png)

## 为什么这套方案更稳

| 常见痛点 | 这里的做法 | 对应脚本 / 资产 |
| :--- | :--- | :--- |
| 强行每期凑满某种卡片，画面生硬 | **零硬性配额**：只有台词语义天然匹配才出卡，否则回退干净实拍空镜 `broll_clean` | `scripts/card_router.py` |
| 涉及国家/资本流时手绘假多边形 | 内置公有领域 **Natural Earth 110m（177 国 TopoJSON）** 与 3D 倾斜舞台模板 | `assets/countries-110m.json` · `templates/GeoMap3DPro.tsx` |
| 字幕被视频号点赞栏/底栏遮挡 | 逻辑 `1080×1920` 安全区（顶 `152` / 底 `1515` / 右 `930px`）自动生成半透明遮罩 | `scripts/safe_zone_overlay.py` · `validate_video_spec.py` |
| 合成连续低频正弦波嗡嗡底噪 | 8 枚纯数学短瞬态 WAV + Freesound CC0 零密钥检索工具 + `-16 LUFS` 高通混音 | `scripts/gen_transient_sfx.py` · `sfx_source.py` · `clean_audio_mix.py` |
| 音画脱节、切镜无字幕 | 读取 Whisper 词级时间戳做 0–1 帧锁帧，并导出中文智能断行 SRT | `scripts/word_lock_align.py` |
| 成片混入黑帧或受限协议代码 | FFmpeg `blackdetect` + 响度检测 + 4×3 接触表；仓库协议自检 `ERROR=0 | WARN=0` | `scripts/video_qa_gate.py` · `gate_licenses.py` |

## 五类配方卡一览（50 张 · 零第三方 IP 名称）

| 分类 | 张数 | 代表卡名 | 规格文档 |
| :--- | :---: | :--- | :--- |
| `editorial_replica` 数据与档案拆解 | 7 | `dot_matrix_dissolve` · `rank_orbit_spotlight` · `evidence_highlight_doc` | [editorial_replica.md](./references/shots/editorial_replica.md) |
| `macro_3d` 3D 宏观与财经舞台 | 18 | `macro_3d_geo_map_pro` · `macro_3d_candlestick_rollercoaster` · `macro_3d_macro_scale_balance` · `macro_3d_vault_stack_bars` | [macro_3d.md](./references/shots/macro_3d.md) |
| `trade_balance` 贸易与资金循环 | 6 | `trade_deficit_waterfall` · `trade_macro_formula` · `trade_iso_currency_conveyor` | [trade_balance.md](./references/shots/trade_balance.md) |
| `kinetic_motion` 动态镜头语言 | 10 | `sc_before_after_scrub` · `sc_axis_rescale_shock` · `sc_exploded_view_layers` | [kinetic_editorial.md](./references/shots/kinetic_editorial.md) |
| `clean_editorial` 极简杂志排版 | 9 | `ed_giant_number_stat` · `ed_versus_split` · `ed_quote_stamp` | [kinetic_editorial.md](./references/shots/kinetic_editorial.md) |

## 快速安装

把这句话发给你的 Agent：

```text
帮我安装这个 skill：https://github.com/zhengycsh/bananapai-video-factory
```

或者用 `skills` CLI 一行安装：

```bash
npx skills add zhengycsh/bananapai-video-factory
```

## 流水线与脚本

```bash
# 1. 零配额语义选卡（无匹配自动回退 broll_clean）
python scripts/card_router.py "三季度全球央行逆势净买入321吨，同比暴增42%"

# 2. 校验 9:16 2K 分镜 spec 与视频号防遮挡安全区
python scripts/validate_video_spec.py assets/topic_spec.example.json

# 3. 词级锁帧生成 timeline.json + 智能断行 SRT 字幕
python scripts/word_lock_align.py assets/topic_spec.example.json --timestamps assets/sample_whisper_words.json -o out/timeline.json --srt-out out/captions.srt

# 4. 生成 8 枚零版权短瞬态 WAV 音效（零嗡鸣）
python scripts/gen_transient_sfx.py --out-dir out/sfx

# 5. 生成视频号半透明安全区遮罩 PNG 与剪映草稿时间线规划
python scripts/safe_zone_overlay.py -o out/safe_mask.png
python scripts/export_jianying_plan.py out/timeline.json -o out/jianying_plan.json

# 6. 混音命令预演与 0–15s 试听切片 / FFmpeg 黑帧响度成片质检
python scripts/clean_audio_mix.py --voice voice.wav --bgm piano.mp3 --dry-run
python scripts/video_qa_gate.py final.mp4 --contact-sheet out/sheet.png

# 7. 全仓协议净室自检（必须 ERROR=0）与全部单元测试
python scripts/gate_licenses.py .
python -m unittest discover -s tests -v
```

<details>
<summary><strong>需要配音怎么办？</strong></summary>

本仓不内置任何私有音色 ID、代理地址或 API Key。把 [`scripts/tts_adapter.example.py`](./scripts/tts_adapter.example.py) 复制为本地脚本，通过环境变量传入你自己选用的配音服务即可（推荐保持 `speed=1.0` 和 `0.50–0.70s` 自然句间停顿）。

如果你同时需要人类口播提词器，仓库内附带一份纯净单文件模板 [`templates/teleprompter_export.html`](./templates/teleprompter_export.html)（支持镜像翻转、调字号和速度）。

</details>

## 已合法整合的上游源码（Apache-2.0）

| 上游仓库 | 协议 / Commit | 本仓保留路径 | 改动说明 |
| :--- | :--- | :--- | :--- |
| [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | `Apache-2.0` · `ab34074c46` | `upstream/video-shotcraft/`（`jianying-export/`、`demos/_fixtures/`、`references/`，完整保留 `LICENSE`） | 移除 27.66 MB 随仓 MP3 音频与 `workbench.md`，叠加本仓 `9:16` 2K 视频号安全区、50 卡路由、Natural Earth 110m 真实地图、节奏审计与净声质检；详见 `upstream/UPSTREAM_MANIFEST.json` |

## 常见问题与边界

**它不管什么？**
- 这是一套分镜、动效配方卡、声场与质检工程底座，不提供云端生视频接口，也不包含任何第三方提取音效或受限协议源码。
- `clean_audio_mix.py` 与 `video_qa_gate.py` 在执行真实音视频处理时依赖本机 `ffmpeg`；其余校验、选卡、音效合成与 SRT 导出均只需 Python 3.9+ 标准库。
- `assets/countries-110m.json` 为 Natural Earth **Public Domain（公有领域）** 数据，可合法开源分发；详见 [ATTRIBUTION.md](./ATTRIBUTION.md)。

## 仓库结构

<details>
<summary><strong>展开查看完整目录</strong></summary>

```text
bananapai-video-factory/
├── SKILL.md
├── VERSION / CHANGELOG.md / LICENSE / ATTRIBUTION.md
├── manifest.json / agents/openai.yaml
├── assets/
│   ├── cards_registry.json          # 50 张中性配方卡注册表 + 28 条旧版兼容别名
│   ├── countries-110m.json          # Natural Earth 110m 公有领域 177 国 TopoJSON
│   ├── sample_whisper_words.json    # 离线词锁测试样本
│   └── topic_spec.example.json / topic_spec.schema.json
├── references/
│   ├── director_gate.md             # 开工前 6 条导演硬闸门
│   ├── shots/                       # 四大分类镜头规格文档
│   └── ...                          # 安全区、叙事弧线与纯净声场规范
├── scripts/                         # 12 个零依赖核心脚本 + 1 个 TTS 适配示例
├── templates/                       # 10 个 Remotion 组件骨架（含 GeoMap3DPro.tsx）+ 提词器模板
├── gallery/                         # 可检索动态图鉴 index.html + 6 张动态 GIF 预览
├── docs/                            # 封面 SVG、工作流 GIF、6 宫格拼贴图与图鉴截图
└── tests/test_video_factory.py
```

</details>

## 同系列工具与协议

搭配使用：[bananapai-radar](https://github.com/zhengycsh/bananapai-radar)（找选题）· [bananapai-creator-rules](https://github.com/zhengycsh/bananapai-creator-rules)（5 条写作规则与词库）· [bananapai-gzh-writer](https://github.com/zhengycsh/bananapai-gzh-writer)（写公众号）· [bananapai-xhs-cards](https://github.com/zhengycsh/bananapai-xhs-cards)（小红书图卡与 4 尺寸封面）· [bananapai-creator-ops](https://github.com/zhengycsh/bananapai-creator-ops)（人设、契约与复盘）。

MIT License · Copyright (c) 2026 zhengycsh。公有领域地图数据与禁用协议清单详见 [ATTRIBUTION.md](./ATTRIBUTION.md)。
