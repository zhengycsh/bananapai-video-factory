---
name: cinema-video-factory
description: 面向科技/商业/认知拆解的 9:16 竖屏真 2K（1440×2560）短视频分镜规范、合规质检与零版权瞬态音效工具包（脱敏开源 MIT 版）。支持两段式导演 JSON、视频号防遮挡安全区校验、Frame-0 封面铁律、永久禁用 cinetic、零连续正弦底噪。当用户需要"写短视频分镜JSON"、"检查竖屏视频号安全区"、"生成干净电影瞬态音效"或规划 9:16 2K 代码渲染短视频时触发。
---

# cinema-video-factory · 9:16 真 2K 电影感竖屏短视频工厂（开源脱敏版）

> **两段式哲学**：先由大模型把口播稿变成严格通过质检的 **`topic_spec.json`**，确认后再交给 Remotion / FFmpeg 静态高清素材 + 代码逐帧动画渲染成片。**严禁写死黑帧开局、严禁横屏、严禁连续低频嗡鸣电流声、永久禁用 `cinetic`。**

## 五条硬红线

1. **强制 `9:16` 竖屏（优先 `1440×2560` 真 2K）**：禁止生成 `16:9` 横屏成片；必须避开微信视频号顶部 `0–152px`、底部 `1515–1920px` 与右侧 `x > 930px`（逻辑 `1080×1920` 坐标）遮挡区。
2. **第 0 帧即封面**：`frame0_cover.enabled` 必须为 `true`，含主视觉 + 醒目大字 + 干净留白，严禁黑帧或空场淡入。
3. **永久禁用 `cinetic` + 版权干净**：严禁引用/克隆 `Leonxlnx/cinetic` 或夹带第三方未授权音效；短瞬态音效统一走 `scripts/gen_transient_sfx.py` 或用户自有 CC0 音库。
4. **正常语速 + 零连续嗡鸣**：旁白保持 `speed=1.0` 与 `0.50–0.70s` 自然句间气口；**绝对禁止合成连续 `50–120Hz` 正弦波振荡底噪**；配乐使用干净真实器乐并混音至 `-16.0 LUFS`。
5. **B-roll `≤ 4.0s` 硬上限 & 字级同步**：视觉卡片文字与口播实词 1:1 对齐，单段实拍空镜不超过 `4.0s`，靠正弦波快慢节奏防划走。

## 按需深读

- 视频号防遮挡黄金安全区坐标 → `references/vertical_safe_zone.md`
- A/B/C/D 四结构动态轮换与正弦波节奏 → `references/narrative_structures.md`
- 声场与纯数学短瞬态 SFX 规范 → `references/audio_and_sfx_policy.md`
- 28 张纯净脱敏配方卡目录 → `assets/cards_catalog.json`

## 标准执行流水线

```bash
# 1) 校验分镜蓝本 JSON（画幅 / 安全区 / Frame-0 / 禁用库 / B-roll <=4.0s / 语速 / 嗡鸣红线）
python scripts/validate_video_spec.py assets/topic_spec.example.json

# 2) 生成 100% 原创零版权短瞬态 WAV 音效包（无连续低频嗡嗡电流声）
python scripts/gen_transient_sfx.py --out-dir ./sfx_out
```

输出通过校验的 `topic_spec.json` 与 `sfx_out/*.wav` 后，即可直接接入你的 Remotion / HyperFrames / FFmpeg 渲染工程出片。
