# bananapai-video-factory

> **9:16 竖屏真 2K（`1440×2560`）电影感短视频分镜工厂（Skill ID: `cinema-video-factory` · v1.0.0 · 脱敏开源 MIT 版）**
>
> **零版权音频 · 零个人隐私 · 永久禁用 `cinetic` · 两段式 JSON 驱动 · 微信视频号防遮挡黄金安全区硬检。**

## 包含能力

1. **`topic_spec.schema.json` + `topic_spec.example.json`**：把任意口播稿拆成机器可校验的分镜蓝本（支持 A/B/C/D 四结构动态轮换 + Whisper 字级 `cue_keyword` 对齐槽位 + `≤4.0s` 镜头上限）。
2. **`validate_video_spec.py`（零依赖硬门禁）**：自动拦截 `16:9` 横屏、视频号遮挡区越界、缺少 Frame-0 封面、异常加速语速（`speed != 1.0`）、连续正弦波嗡鸣底噪配置、以及 `cinetic` 等禁用引用。
3. **`gen_transient_sfx.py`（零依赖纯数学 WAV 合成器）**：不用任何第三方或提取音频，纯 Python 标准库生成 **4 款干净短促电影瞬态音效**（`cinema_drop.wav`、`ui_tick.wav`、`whoosh_burst.wav`、`paper_snap.wav`），衰减包络干净利落、**绝对无连续低频嗡嗡电流底噪**。
4. **`cards_catalog.json`**：28 张经过脱敏整理的垂直视觉配方卡语义目录（开场/数据/对比/因果/地图/收口），供大模型按口播语义精准选卡，零 PPT 堆框。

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
