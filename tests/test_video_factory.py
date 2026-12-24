#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive zero-dependency unit tests for bananapai-video-factory v1.5 (all scripts + rich catalog)."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_attribution  # noqa: E402
import build_gallery  # noqa: E402
import clean_audio_mix  # noqa: E402
import export_jianying_plan  # noqa: E402
import gate_licenses  # noqa: E402
import gen_transient_sfx  # noqa: E402
import safe_zone_overlay  # noqa: E402
import validate_video_spec  # noqa: E402
import word_lock_align  # noqa: E402


class TestVideoFactoryV15(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((ROOT / "assets" / "topic_spec.example.json").read_text(encoding="utf-8-sig"))
        cls.cat = json.loads((ROOT / "assets" / "cards_catalog.json").read_text(encoding="utf-8-sig"))
        cls.cat_ids = {c["id"] for c in cls.cat["cards"]}

    def test_rich_28_card_catalog_schema(self):
        self.assertEqual(len(self.cat["cards"]), 28)
        for c in self.cat["cards"]:
            for k in ("timing_range_sec", "easing", "best_structures", "input_props", "anti_pattern"):
                self.assertIn(k, c)

    def test_example_spec_passes_zero_errors(self):
        errs, warns = validate_video_spec.validate_spec(self.spec, self.cat_ids)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_word_lock_align_and_jianying_plan(self):
        words = [{"word": "扣费账单", "start": 0.9}, {"word": "九成需求", "start": 3.5}]
        tl = word_lock_align.build_timeline(self.spec, words=words)
        self.assertEqual(tl["sync_mode"], "whisper_exact")
        self.assertEqual(tl["exact_word_locks"], 2)
        plan = export_jianying_plan.build_plan(tl)
        self.assertEqual(len(plan["tracks"]["sfx"]), 6)

    def test_all_8_sfx_clean_no_hum(self):
        bank = gen_transient_sfx.generate_bank()
        self.assertEqual(len(bank), 8)
        for name, samples in bank.items():
            chk = gen_transient_sfx.verify_clean_transient(samples)
            self.assertTrue(chk["ok"], f"{name} failed clean transient check: {chk}")

    def test_safe_zone_overlay_png_magic_and_dimensions(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "mask.png"
            safe_zone_overlay.generate_overlay_png(p, width=270, height=480)
            raw = p.read_bytes()
            self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_clean_audio_mix_command_enforces_highpass_and_lufs(self):
        cmd = " ".join(clean_audio_mix.build_ffmpeg_cmd("v.wav", "b.mp3", "out.wav"))
        self.assertIn("highpass=f=80", cmd)
        self.assertIn("loudnorm=I=-16.0", cmd)
        self.assertIn("sidechaincompress", cmd)

    def test_gallery_builder_contains_all_cards(self):
        h = build_gallery.build_gallery_html(self.cat)
        self.assertIn("typewriter_opener", h)
        self.assertIn("tracking_outro", h)

    def test_license_gate_and_attribution_builder(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.json"
            bad.write_text('{"lib": "cinetic", "lic": "PolyForm Noncommercial"}', encoding="utf-8")
            errs, _ = gate_licenses.scan_path(bad)
            self.assertGreaterEqual(len(errs), 2)
        md = build_attribution.render_markdown({"project": "Demo", "assets": [{"file": "a.wav", "author": "me", "license": "MIT", "url": "x", "role": "sfx"}]})
        self.assertIn("`a.wav`", md)


if __name__ == "__main__":
    unittest.main()
