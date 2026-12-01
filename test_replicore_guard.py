#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""replicore_guard 单元测试（14 测）。"""

import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from replicore_guard import (
    AnchorError, ConsistencyError, GuardError, SeedGuard, TamperError,
)

BASE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(BASE, "YUANSHEN-SEED.md")
JSON = os.path.join(BASE, "YUANSHEN-SEED.json")


def make_guard(tmpdir, md_text=None, json_text=None, ledger_path=None):
    md_path = os.path.join(tmpdir, "seed.md")
    json_path = os.path.join(tmpdir, "seed.json")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text if md_text is not None else open(MD, encoding="utf-8").read())
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(json_text if json_text is not None else open(JSON, encoding="utf-8").read())
    return SeedGuard(md_path, json_path, ledger_path)


class TestRealSeed(unittest.TestCase):
    """真实正本档校验。"""

    def test_a01_structure_ok(self):
        guard = SeedGuard(MD, JSON)
        self.assertTrue(guard.verify_structure()["ok"])

    def test_a02_anchor_ok(self):
        guard = SeedGuard(MD, JSON)
        self.assertTrue(guard.verify_anchor()["ok"])

    def test_a03_consistency_ok(self):
        guard = SeedGuard(MD, JSON)
        self.assertTrue(guard.verify_consistency()["ok"])

    def test_a04_fingerprints_stable(self):
        g1 = SeedGuard(MD, JSON)
        g2 = SeedGuard(MD, JSON)
        self.assertEqual(g1.fingerprints(), g2.fingerprints())


class TestSyntheticSeed(unittest.TestCase):
    """合成档现形用例。"""

    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_b01_missing_section_detected(self):
        md = open(MD, encoding="utf-8").read().replace("自治内核", "别章")
        guard = make_guard(self.dir, md_text=md)
        report = guard.verify_structure()
        self.assertFalse(report["ok"])
        self.assertIn("自治内核", report["reason"])

    def test_b02_missing_key_detected(self):
        data = json.load(open(JSON, encoding="utf-8"))
        del data["anchor"]
        guard = make_guard(self.dir, json_text=json.dumps(data, ensure_ascii=False))
        report = guard.verify_structure()
        self.assertFalse(report["ok"])
        self.assertIn("anchor", report["reason"])

    def test_b03_bad_anchor_detected(self):
        data = json.load(open(JSON, encoding="utf-8"))
        data["anchor"] = "Ω₀⊂⊙∞"
        guard = make_guard(self.dir, json_text=json.dumps(data, ensure_ascii=False))
        self.assertFalse(guard.verify_anchor()["ok"])

    def test_b04_bad_did_detected(self):
        data = json.load(open(JSON, encoding="utf-8"))
        data["did"] = "DID-BR-02"
        guard = make_guard(self.dir, json_text=json.dumps(data, ensure_ascii=False))
        self.assertFalse(guard.verify_anchor()["ok"])

    def test_b05_consistency_break_detected(self):
        md = open(MD, encoding="utf-8").read().replace("V1.0", "V9.9")
        guard = make_guard(self.dir, md_text=md)
        self.assertFalse(guard.verify_consistency()["ok"])

    def test_b06_baseline_register_and_check_ok(self):
        guard = make_guard(self.dir)
        guard.register_baseline("首记")
        self.assertTrue(guard.check_baseline()["ok"])
        self.assertTrue(guard.verify_chain()["ok"])

    def test_b07_tamper_detected_by_baseline(self):
        guard = make_guard(self.dir)
        guard.register_baseline("首记")
        md_path = guard._paths["md"]
        with open(md_path, "a", encoding="utf-8") as f:
            f.write("\n私改一行\n")
        report = guard.check_baseline()
        self.assertFalse(report["ok"])
        self.assertIn("篡改现形", report["reason"])

    def test_b08_seal_then_register_tamper_error(self):
        guard = make_guard(self.dir)
        guard.register_baseline("首记")
        guard.seal()
        with self.assertRaises(TamperError):
            guard.register_baseline("封后记")

    def test_b09_seal_verify_ok(self):
        guard = make_guard(self.dir)
        guard.register_baseline("首记")
        guard.seal()
        self.assertTrue(guard.verify()["ok"])

    def test_b10_seal_tamper_detected(self):
        guard = make_guard(self.dir, ledger_path=os.path.join(self.dir, "ledger.json"))
        guard.register_baseline("首记")
        guard.seal()
        with open(os.path.join(self.dir, "ledger.json"), "r", encoding="utf-8") as f:
            state = json.load(f)
        state["baseline"].append({"fps": {"md": "x", "json": "y"},
                                  "note": "私增", "prev": "p", "digest": "d"})
        with open(os.path.join(self.dir, "ledger.json"), "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False)
        guard2 = SeedGuard(guard._paths["md"], guard._paths["json"],
                           os.path.join(self.dir, "ledger.json"))
        self.assertFalse(guard2.verify()["ok"])

    def test_b11_safe_mode_blocks_register(self):
        guard = make_guard(self.dir)
        guard.safe_mode(True)
        with self.assertRaises(GuardError):
            guard.register_baseline("只读期")
        self.assertTrue(guard.is_safe())

    def test_b12_ledger_roundtrip_baseline_holds(self):
        guard = make_guard(self.dir, ledger_path=os.path.join(self.dir, "ledger.json"))
        guard.register_baseline("首记")
        guard2 = SeedGuard(guard._paths["md"], guard._paths["json"],
                           os.path.join(self.dir, "ledger.json"))
        self.assertEqual(len(guard2.baseline()), 1)
        self.assertTrue(guard2.check_baseline()["ok"])

    def test_b13_check_before_baseline_reports(self):
        guard = make_guard(self.dir)
        report = guard.check_baseline()
        self.assertFalse(report["ok"])
        self.assertEqual(report["reason"], "基线未登记")

    def test_b14_verify_before_seal_reports(self):
        guard = make_guard(self.dir)
        self.assertEqual(guard.verify()["reason"], "未封印")


if __name__ == "__main__":
    unittest.main()
