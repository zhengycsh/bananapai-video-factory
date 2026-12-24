#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive zero-dependency unit tests for bananapai-video-factory v3.0."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_attribution  # noqa: E402
import build_gallery  # noqa: E402
import card_router  # noqa: E402
import clean_audio_mix  # noqa: E402
import export_jianying_plan  # noqa: E402
import gate_licenses  # noqa: E402
import gen_transient_sfx  # noqa: E402
import safe_zone_overlay  # noqa: E402
import sfx_source  # noqa: E402
import validate_video_spec  # noqa: E402
import video_qa_gate  # noqa: E402
import word_lock_align  # noqa: E402


class TestVideoFactoryV3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((ROOT / "assets" / "topic_spec.example.json").read_text(encoding="utf-8-sig"))
        cls.cat = json.loads((ROOT / "assets" / "cards_catalog.json").read_text(encoding="utf-8-sig"))
        cls.reg = json.loads((ROOT / "assets" / "cards_registry.json").read_text(encoding="utf-8-sig"))
        cls.cat_ids = {c["id"] for c in cls.cat["cards"]} | {c["id"] for c in cls.reg["cards"]}

    def test_50_neutral_card_registry_and_zero_ip_leaks(self):
        self.assertEqual(len(self.reg["cards"]), 50)
        self.assertFalse(self.reg["enforce_per_episode_quota"])
        self.assertEqual(self.reg["default_fallback"], "broll_clean")
        raw = json.dumps(self.reg, ensure_ascii=False)
        for bad in ["\u5c0fLin", "\u5c0f\u6797\u8bf4", "\u5c0f\u4e94\u72fc", "\u5411\u4e0d\u60d1", "\u56e0\u679c\u7f50\u5934"]:
            self.assertNotIn(bad, raw)

    def test_card_router_context_and_fallback(self):
        self.assertEqual(card_router.route_card("三季度全球央行逆势净买入321吨，同比暴增42%"), "macro_3d_vault_stack_bars")
        self.assertEqual(card_router.route_card("昨晚吃了一碗加蛋清汤面"), "broll_clean")

    def test_natural_earth_topojson_valid(self):
        topo = json.loads((ROOT / "assets" / "countries-110m.json").read_text(encoding="utf-8"))
        self.assertEqual(topo.get("type"), "Topology")
        countries = topo["objects"]["countries"]["geometries"]
        self.assertGreaterEqual(len(countries), 170)

    def test_example_spec_passes_zero_errors(self):
        errs, warns = validate_video_spec.validate_spec(self.spec, self.cat_ids)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_word_lock_align_srt_and_jianying_plan(self):
        sample_ts = json.loads((ROOT / "assets" / "sample_whisper_words.json").read_text(encoding="utf-8-sig"))
        tl = word_lock_align.build_timeline(self.spec, words=sample_ts["words"])
        self.assertEqual(tl["sync_mode"], "whisper_exact")
        self.assertGreaterEqual(tl["exact_word_locks"], 2)
        srt = word_lock_align.export_srt(tl)
        self.assertIn("-->", srt)
        plan = export_jianying_plan.build_plan(tl)
        self.assertEqual(len(plan["tracks"]["sfx"]), 6)

    def test_all_8_sfx_clean_no_hum(self):
        bank = gen_transient_sfx.generate_bank()
        self.assertEqual(len(bank), 8)
        for name, samples in bank.items():
            chk = gen_transient_sfx.verify_clean_transient(samples)
            self.assertTrue(chk["ok"], f"{name} failed clean transient check: {chk}")

    def test_sfx_source_offline_cc0_filter(self):
        mixed = sfx_source.OFFLINE_SAMPLES + [{"id": "nc", "license": "https://creativecommons.org/licenses/by-nc/4.0/"}]
        only_cc0 = sfx_source.filter_cc0(mixed)
        self.assertEqual(len(only_cc0), 2)
        entries = sfx_source.build_attribution_entries(only_cc0)
        self.assertEqual(entries[0]["license"], "CC0-1.0")

    def test_video_qa_gate_parsers(self):
        b = video_qa_gate.parse_blackdetect("black_start:1.2 black_end:1.5 black_duration:0.3")
        self.assertEqual(len(b), 1)
        self.assertEqual(video_qa_gate.parse_ebur128_i("[Parsed_ebur128] I: -16.1 LUFS"), -16.1)

    def test_safe_zone_overlay_png_magic(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "mask.png"
            safe_zone_overlay.generate_overlay_png(p, width=270, height=480)
            self.assertTrue(p.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_clean_audio_mix_command(self):
        cmd = " ".join(clean_audio_mix.build_ffmpeg_cmd("v.wav", "b.mp3", "out.wav"))
        self.assertIn("highpass=f=80", cmd)
        self.assertIn("loudnorm=I=-16.0", cmd)
        self.assertIn("sidechaincompress", cmd)

    def test_gallery_builder_contains_50_cards_and_gif_previews(self):
        h = build_gallery.build_gallery_html(self.reg)
        self.assertIn("macro_3d_geo_map_pro", h)
        self.assertIn("ed_scenic_paper_chapter", h)
        self.assertIn("./previews/macro_3d_geo_map_pro.gif", h)

    def test_license_gate_blocks_forbidden_and_self_scans_clean(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.json"
            bad.write_text('{"lib": "cinetic", "lic": "PolyForm Noncommercial"}', encoding="utf-8")  # license-banlist
            errs, _ = gate_licenses.scan_path(bad)
            self.assertGreaterEqual(len(errs), 2)
        self_errs, self_warns = gate_licenses.scan_path(ROOT)
        self.assertEqual(self_errs, [], f"Self-scan errors: {self_errs}")
        self.assertEqual(self_warns, [], f"Self-scan warns: {self_warns}")
        md = build_attribution.render_markdown({"project": "Demo", "assets": [{"file": "a.wav", "author": "me", "license": "MIT", "url": "x", "role": "sfx"}]})
        self.assertIn("`a.wav`", md)


if __name__ == "__main__":
    unittest.main()
