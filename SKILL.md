---
name: cinema-video-factory
description: 面向知识、科技与商业拆解的 9:16 竖屏真 2K（1440×2560）短视频分镜、动效配方卡与纯净声场质检 Skill（v4.0）。内置 50 张中性语义配方卡与零配额上下文路由器、Natural Earth 110m 公共领域 3D 矢量世界地图、8 枚纯数学瞬态 SFX 与 Freesound CC0 零密钥检索器、Whisper 词锁时间轴与智能断行 SRT 导出、视频号防遮挡安全区校验、FFmpeg 黑帧/响度质检闸门与协议自检闸门。不用于横屏 16:9 或生成未经核实的伪地图。
---

# cinema-video-factory

让 AI 替你规划 9:16 竖屏真 2K 知识短视频时，不再塞满纯文字方框、不再乱画简笔假地图、也不再混入嗡嗡电流底噪。

## 开工先过 6 条导演闸门

详见 `references/director_gate.md` 与剪辑节奏留存规范 `references/editing_rhythm.md`：只做 `9:16` 竖屏、第 0 帧即封面、守住微信视频号防遮挡安全区（`152 / 1515 / 930px`）、零硬性配额（无自然匹配回退 `broll_clean`）、零连续正弦嗡嗡底噪、交付前必过 `gate_licenses.py` 和 `video_qa_gate.py`。

## 分类镜头规格（按需只读命中的一份）

- 数据与档案拆解（7 张）：`references/shots/editorial_replica.md`
- 3D 宏观与财经舞台（18 张，含真实矢量世界地图 `macro_3d_geo_map_pro`）：`references/shots/macro_3d.md`
- 贸易与资金循环（6 张）：`references/shots/trade_balance.md`
- 动态镜头与极简排版（19 张）：`references/shots/kinetic_editorial.md`

全量字段与触发词见 `assets/cards_registry.json`，双击打开 `gallery/index.html` 可直接看 6 张动态 GIF 预览并一键复制卡名。

## 标准流水线

1. **双段式导演选卡（严禁只靠关键词盲切）**：
   - 先由 **Agent 通读完整口播稿**，按视觉隐喻吻合度与情绪起伏选卡（前 3 秒强钩子、核心数据/反转上 3D 旗舰卡、平铺叙述回退 `broll_clean`），在 `topic_spec.json` 每幕写明 `card_id` + `reason`（选卡理由）；
   - 需要候选提示时可跑 `python scripts/card_router.py --file script.txt --json`（仅作参考）；
   - 拍板后必须过冷却期与存在性硬校验：`python scripts/card_router.py --validate-spec topic_spec.json --cooldown 3`
2. **校验分镜与安全区**：`python scripts/validate_video_spec.py assets/topic_spec.example.json`
3. **词锁时间轴 + SRT 字幕**：`python scripts/word_lock_align.py assets/topic_spec.example.json --timestamps assets/sample_whisper_words.json -o out/timeline.json --srt-out out/captions.srt`
4. **合成干净瞬态 SFX（或检索 CC0）**：`python scripts/gen_transient_sfx.py --out-dir out/sfx` ／ `python scripts/sfx_source.py whoosh --offline-sample`
5. **生成安全区遮罩与混音命令**：`python scripts/safe_zone_overlay.py -o out/safe_mask.png` ／ `python scripts/clean_audio_mix.py --voice v.wav --bgm b.mp3 --dry-run`
6. **协议净室与成片质检**：`python scripts/gate_licenses.py .` ／ `python scripts/video_qa_gate.py out/final.mp4 --contact-sheet out/sheet.png`

## 边界

- 本仓库只提供分镜、数据、组件骨架、音效合成与确定性质检工具，不包含第三方受限源码或版权音频。
- 需要实际配音时，自行复制 `scripts/tts_adapter.example.py` 并通过环境变量填入你自己的凭据。
