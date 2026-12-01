#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""元恒种子守卫示例：结构/锚/一致性校验 + 指纹基线 + 封印验签。"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from replicore_guard import SeedGuard

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def main():
    guard = SeedGuard(os.path.join(BASE, "YUANSHEN-SEED.md"),
                      os.path.join(BASE, "YUANSHEN-SEED.json"))
    print("种子正本三校：")
    print("  结构：", guard.verify_structure())
    print("  锚：", guard.verify_anchor())
    print("  一致性：", guard.verify_consistency())

    guard.register_baseline("示例基线")
    print("\n指纹基线已登记：", guard.check_baseline())

    print("链检：", guard.verify_chain())
    print("封印：", guard.seal()[:16], "…")
    print("验签：", guard.verify())


if __name__ == "__main__":
    main()
