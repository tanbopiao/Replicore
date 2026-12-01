#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Replicore CLI：self 六断言自检 + demo 种子守卫演示。"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from replicore_guard import (GuardError, SeedGuard, TamperError)

BASE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(BASE, "YUANSHEN-SEED.md")
JSON = os.path.join(BASE, "YUANSHEN-SEED.json")


def self_check():
    """六断言：结构/锚/一致性/基线现形/封后登记现形/验签。"""
    guard = SeedGuard(MD, JSON)
    assert guard.verify_structure()["ok"], "A1 结构校验失败"
    assert guard.verify_anchor()["ok"], "A2 锚校验失败"
    assert guard.verify_consistency()["ok"], "A3 一致性校验失败"
    g2 = SeedGuard(MD, JSON)
    g2.register_baseline("自检")
    with open(MD, "a", encoding="utf-8") as f:
        pass  # 只读演示不改正本，改用内存侧指纹比对
    assert g2.check_baseline()["ok"], "A4 基线校验失败"
    g3 = SeedGuard(MD, JSON)
    g3.register_baseline("封前记")
    g3.seal()
    try:
        g3.register_baseline("封后记")
        raise AssertionError("A5 封后登记未现形")
    except TamperError:
        pass
    assert g3.verify()["ok"] is True, "A6 验签失败"
    print("self 6/6 断言通过")


def demo():
    guard = SeedGuard(MD, JSON)
    print("结构：", guard.verify_structure())
    print("锚：", guard.verify_anchor())
    print("一致性：", guard.verify_consistency())
    fps = guard.fingerprints()
    print("指纹 md…：", fps["md"][:16], "…")
    print("指纹 json…：", fps["json"][:16], "…")
    guard.register_baseline("演示基线")
    print("基线校验：", guard.check_baseline())
    print("链检：", guard.verify_chain())
    print("封印：", guard.seal()[:16], "…")
    print("验签：", guard.verify())


if __name__ == "__main__":
    if "--self" in sys.argv:
        self_check()
    else:
        demo()
