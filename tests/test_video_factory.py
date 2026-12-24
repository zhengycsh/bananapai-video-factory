#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency unit tests for bananapai-video-factory v1.2."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_attribution  # noqa: E402
import export_jianying_plan  # noqa: E402
import gate_licenses  # noqa: E402
import gen_transient_sfx  # noqa: E402
import validate_video_spec  # noqa: E402
import word_lock_align  # noqa: E402


class TestVideoFactory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((ROOT / "assets" / "topic_spec.example.json").read_text(encoding="utf-8-sig"))
        cat = json.loads((ROOT / "assets" / "cards_catalog.json").read_text(encoding="utf-8-sig"))
        cls.cat_ids = {c["id"] for c in cat["cards"]}

    def test_example_spec_passes_zero_errors(self):
        errs, warns = validate_video_spec.validate_spec(self.spec, self.cat_ids)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_word_lock_align_and_jianying_plan(self):
        words = [{"word": "扣费账单", "start": 0.9}, {"word": "九成需求", "start": 3.5}]
        tl = word_lock_align.build_timeline(self.spec, words=words)
        self.assertEqual(tl["sync_mode"], "whisper_exact")
        self.assertEqual(tl["exact_word_locks"], 2)
        self.assertEqual(tl["shots"][0]["trigger_frame"], 27)
        plan = export_jianying_plan.build_plan(tl)
        self.assertEqual(plan["canvas"]["aspect"], "9:16")
        self.assertEqual(len(plan["tracks"]["sfx"]), 6)

    def test_license_gate_blocks_cinetic_and_polyform(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.json"
            bad.write_text('{"lib": "cinetic", "lic": "PolyForm Noncommercial"}', encoding="utf-8")
            errs, _ = gate_licenses.scan_path(bad)
            self.assertGreaterEqual(len(errs), 2)

    def test_attribution_builder(self):
        md = build_attribution.render_markdown({"project": "Demo", "assets": [{"file": "a.wav", "author": "me", "license": "MIT", "url": "x", "role": "sfx"}]})
        self.assertIn("`a.wav`", md)

    def test_transient_sfx_math_short_and_finite(self):
        samples = gen_transient_sfx.synth_cinema_drop()
        self.assertLess(len(samples) / gen_transient_sfx.SR, 0.6)
        self.assertGreater(max(abs(x) for x in samples), 0.1)


if __name__ == "__main__":
    unittest.main()
