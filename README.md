# bananapai-video-factory

> **9:16 竖屏真 2K（`1440×2560`）电影感短视频工厂（Skill ID: `cinema-video-factory` · v1.5.0 · 脱敏开源 MIT 版）**
>
> **零版权音频 · 零个人隐私 · 永久禁用 `cinetic` · 两段式 JSON 驱动 · 28 张配方卡静态图鉴 · 词锁对齐 · 剪映草稿轨道规划 · 协议硬拦截闸门。**

![28 张纯净脱敏配方卡图鉴预览](docs/gallery_preview.png)

## 包含能力（6 个原创零依赖脚本 + 图鉴 + 单测 CI）

1. **`topic_spec.schema.json` + `topic_spec.example.json`**：两段式导演 JSON 蓝本（A/B/C/D 四结构轮换 + `cue_keyword` 词锁 + `≤4.0s` 镜头上限）。
2. **`scripts/validate_video_spec.py`**：自动拦截 `16:9` 横屏、视频号遮挡区越界、缺 Frame-0 封面、`speed != 1.0`、连续正弦嗡鸣与 `cinetic`。
3. **`scripts/word_lock_align.py`**：把 Whisper 词级时间戳（`words[]`）对齐为 `0–1` 帧精准 `timeline.json`（零盲均分）。
4. **`scripts/gen_transient_sfx.py`**：纯 Python 数学合成 **4 枚零版权短瞬态 WAV 音效**（`0.07–0.46s`，无连续低频嗡嗡底噪）。
5. **`scripts/export_jianying_plan.py`**：导出对接 [`GuanYixuan/pyJianYingDraft`](https://github.com/GuanYixuan/pyJianYingDraft)（Apache-2.0）的原生剪映草稿轨道规划 JSON。
6. **`scripts/gate_licenses.py` + `scripts/build_attribution.py`**：硬拦截 `cinetic` / PolyForm / 未授权提取音频，并自动生成逐文件 `ATTRIBUTION.md`。
7. **`scripts/safe_zone_overlay.py`**：零依赖生成精确 `1440×2560` 微信视频号防遮挡安全区透明遮罩 PNG。
8. **`scripts/clean_audio_mix.py`**：封装 FFmpeg `highpass>=80Hz` + ducking + `-16.0 LUFS` 混音并导出 `0–15s` 试听片。
9. **`templates/VerticalSafeZone.tsx`**：即插即用 Remotion `9:16` 真 2K 安全区与 Frame-0 封面壳组件。
10. **`gallery/index.html`**：纯白极简交互 28 卡配方图鉴（含 `timing_range_sec`、`easing`、`input_props`、`anti_pattern` 完整字段）。

## 快速开始

```bash
# 1. 校验示例分镜 JSON
python scripts/validate_video_spec.py assets/topic_spec.example.json

# 2. 生成 4 枚干净原创电影瞬态 WAV 音效（16-bit 48kHz PCM）
python scripts/gen_transient_sfx.py --out-dir ./sfx_out
```

## 与 `bananapai-` 创作者全家桶配合

- 选题发现 → [`bananapai-radar`](https://github.com/zhengycsh/bananapai-radar)
- 通用写作守则 → [`bananapai-creator-rules`](https://github.com/zhengycsh/bananapai-creator-rules)
- 公众号长文 → [`bananapai-gzh-writer`](https://github.com/zhengycsh/bananapai-gzh-writer)
- 小红书 3:4 图卡 → [`bananapai-xhs-cards`](https://github.com/zhengycsh/bananapai-xhs-cards)
- 竖屏 2K 视频蓝本与音效（本仓）→ `bananapai-video-factory`

## 合规与协议

零第三方音频、零非商用代码拷贝，永久禁用 `Leonxlnx/cinetic`。详见 [ATTRIBUTION.md](ATTRIBUTION.md) 与 [LICENSE](LICENSE)（MIT · Copyright (c) 2026 zhengycsh）。
