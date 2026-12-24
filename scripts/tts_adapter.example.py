#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tts_adapter.example.py — 可插拔旁白配音接口示例（零私有密钥、零硬编码音色）

使用方式：
- 复制为自己的本地适配器（切勿把明文 API Key 提交进仓库）；
- 推荐保持正常语速 speed=1.0 与句间自然停顿 0.50–0.70s，避免加速抢词；
- 产出 WAV/MP3 后配合 word_lock_align.py 生成精准帧时间轴与 SRT 字幕。
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TtsConfig:
    api_base: str = os.environ.get("TTS_API_BASE", "")
    api_key: str = os.environ.get("TTS_API_KEY", "")
    voice_id: str = os.environ.get("TTS_VOICE_ID", "")
    speed: float = 1.0
    gap_seconds: float = 0.55


def synthesize_line(text: str, out_path: Path, cfg: TtsConfig) -> Path:
    if not cfg.api_base or not cfg.api_key or not cfg.voice_id:
        raise RuntimeError(
            "请先通过环境变量设置 TTS_API_BASE / TTS_API_KEY / TTS_VOICE_ID，"
            "并在本文件中对接你自选的配音服务。"
        )
    # 在此处实现 HTTP 请求，将返回的音频二进制写入 out_path。
    raise NotImplementedError(f"Adapter stub ready for {len(text)} chars -> {out_path} (speed={cfg.speed})")
