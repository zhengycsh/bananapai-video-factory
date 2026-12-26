<p align="center">
  <img src="./docs/readme-cover.png" alt="9:16 2K Vertical Short-Video Factory" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v4.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <img alt="Cards" src="https://img.shields.io/badge/recipe_cards-50-374151?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <a href="./README.md">中文</a> · <strong>English</strong>
</p>

> Engineering kit for `9:16` true-2K (`1440×2560`) explainer short videos: 50 neutral visual recipe cards with zero hard quotas (`broll_clean` fallback), Natural Earth 110m public-domain TopoJSON world map, Whisper word-locked timelines + SRT export, clean math transient SFX + Freesound CC0 helper, WeChat Channels safe-zone checks, FFmpeg black-frame/loudness QA, and a license gate.

![6 Flagship Cards Collage](./docs/cover_collage.png)

## Highlights

- **50 neutral recipe cards** (`assets/cards_registry.json` + searchable [`gallery/index.html`](./gallery/index.html) with 6 animated GIF previews and 1-click ID copy).
- **Real 177-country vector map**: `assets/countries-110m.json` (Natural Earth 110m Public Domain) + `templates/GeoMap3DPro.tsx`.
- **Clean sound & QA**: 8 pure-math transient WAV generators (zero continuous 50–120 Hz sine hum), `scripts/sfx_source.py` (CC0 Freesound helper), `scripts/clean_audio_mix.py` (`highpass=f=80`, `-16 LUFS`, `0–15s` QA slice), and `scripts/video_qa_gate.py` (`blackdetect` + `ebur128` + contact sheet).
- **Clean-room MIT**: zero third-party extracted audio, zero restricted licenses (`gate_licenses.py .` passes `ERROR=0 | WARN=0`).

## Quick Install & Test

```text
Install this skill for me: https://github.com/zhengycsh/bananapai-video-factory
```

```bash
python scripts/card_router.py "三季度全球央行逆势净买入321吨，同比暴增42%"
python scripts/validate_video_spec.py assets/topic_spec.example.json
python scripts/word_lock_align.py assets/topic_spec.example.json --timestamps assets/sample_whisper_words.json -o out/timeline.json --srt-out out/captions.srt
python scripts/gate_licenses.py .
python -m unittest discover -s tests -v
```

MIT License · Copyright (c) 2026 zhengycsh. See [ATTRIBUTION.md](./ATTRIBUTION.md).
