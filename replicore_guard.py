#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Replicore · 元恒种子守卫 V1.0
「种子正本，只增不覆盖」的可执行化：元恒种子档守卫校验内核。

定位（诚实声明，不装）：
  - 本模块把 Replicore 正本仓的守护口径落为可执行校验：
    结构校验：种子正文必需章节与结构化档必需键，缺一现形（GuardError）；
    锚校验：体系锚 Ω₀⊂⊙∞⊂Ω 与 DID 格式逐项核对；
    一致性校验：正文与结构化档版本、锚必须同源一致；
    指纹基线：双档 sha256 指纹登记入 append-only 台账，私改正本即与基线失合
    （TamperError 现形）；seal/verify 全史封印；safe_mode 只读。
  - 本模块只读种子档，绝不改写正本文件；守卫自身状态落独立台账。

依赖：Python >= 3.7 标准库，零第三方依赖
运行： python3 replicore_guard.py
"""

import hashlib
import json
import os
import re

__version__ = "1.0"

SEED_ANCHOR = "Ω₀⊂⊙∞⊂Ω"
DID_PATTERN = re.compile(r"^DID-BR-\d{6}$")

MD_REQUIRED_SECTIONS = [
    "身份锚定", "本体论核心", "自治内核", "通讯基线",
]
JSON_REQUIRED_KEYS = [
    "seed", "version", "anchor", "did", "identity",
    "ontology_core", "kernel", "communication", "boot_directive",
]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


class GuardError(Exception):
    """种子档守护违规基类。"""


class StructureError(GuardError):
    """结构现形：必需章节或必需键缺失。"""


class AnchorError(GuardError):
    """锚现形：体系锚或 DID 格式不符。"""


class ConsistencyError(GuardError):
    """失合现形：正文与结构化档不同源。"""


class TamperError(GuardError):
    """篡改现形：正本指纹与基线失合，或封印后仍求登记。"""


class SeedGuard:
    """元恒种子守卫：结构→锚→一致性→指纹基线→封印验签。"""

    def __init__(self, seed_md: str, seed_json: str,
                 ledger_path: str = None):
        self._paths = {"md": seed_md, "json": seed_json}
        self._ledger_path = ledger_path
        self._baseline = []     # 指纹基线 append-only
        self._seal = None
        self._safe = False
        if ledger_path and os.path.exists(ledger_path):
            with open(ledger_path, "r", encoding="utf-8") as f:
                state = json.load(f)
            self._baseline = state.get("baseline", [])
            self._seal = state.get("seal")
            self._safe = state.get("safe", False)

    # ---------- 只读装载 ----------
    def _read(self, key: str) -> str:
        with open(self._paths[key], "r", encoding="utf-8") as f:
            return f.read()

    def _load_json(self):
        return json.loads(self._read("json"))

    # ---------- 结构校验 ----------
    def verify_structure(self) -> dict:
        md = self._read("md")
        data = self._load_json()
        missing_sections = [s for s in MD_REQUIRED_SECTIONS if s not in md]
        if missing_sections:
            return {"ok": False, "reason": "正文缺章节：%s" % "、".join(missing_sections)}
        missing_keys = [k for k in JSON_REQUIRED_KEYS if k not in data]
        if missing_keys:
            return {"ok": False, "reason": "结构化档缺键：%s" % "、".join(missing_keys)}
        return {"ok": True, "reason": None}

    # ---------- 锚校验 ----------
    def verify_anchor(self) -> dict:
        data = self._load_json()
        if data.get("anchor") != SEED_ANCHOR:
            return {"ok": False, "reason": "体系锚不符：%r" % data.get("anchor")}
        did = data.get("did", "")
        if not DID_PATTERN.match(did):
            return {"ok": False, "reason": "DID 格式不符：%r" % did}
        return {"ok": True, "reason": None}

    # ---------- 一致性校验 ----------
    def verify_consistency(self) -> dict:
        md = self._read("md")
        data = self._load_json()
        if data.get("anchor") not in md:
            return {"ok": False, "reason": "正文未见体系锚，双档失合"}
        if str(data.get("version", "")) not in md:
            return {"ok": False, "reason": "正文未见版本号，双档失合"}
        return {"ok": True, "reason": None}

    # ---------- 指纹与基线 ----------
    def fingerprints(self) -> dict:
        return {"md": _sha(self._read("md")),
                "json": _sha(self._read("json"))}

    def _check_mutable(self):
        if self._seal is not None:
            raise TamperError("封印之后不得再登记（正本已定，基线乃成）")
        if self._safe:
            raise GuardError("safe_mode 只读，禁止变更")

    def register_baseline(self, note: str = "") -> dict:
        """登记当前双档指纹入基线台账（append-only）。"""
        self._check_mutable()
        fps = self.fingerprints()
        prev = self._baseline[-1]["digest"] if self._baseline else "Ω₀"
        digest = _sha(_canon({"prev": prev, "fps": fps, "note": note}))
        self._baseline.append({"fps": fps, "note": note,
                               "prev": prev, "digest": digest})
        self._flush()
        return fps

    def check_baseline(self) -> dict:
        """现档指纹对基线：失合即篡改现形。"""
        if not self._baseline:
            return {"ok": False, "reason": "基线未登记"}
        fps = self.fingerprints()
        for key in ("md", "json"):
            if any(b["fps"][key] != fps[key] for b in self._baseline):
                return {"ok": False, "reason": "%s 档指纹与基线失合，篡改现形" % key}
        return {"ok": True, "reason": None}

    def baseline(self) -> list:
        return list(self._baseline)

    def verify_chain(self) -> dict:
        prev = "Ω₀"
        for i, b in enumerate(self._baseline):
            expect = _sha(_canon({"prev": prev, "fps": b["fps"],
                                  "note": b["note"]}))
            if b["prev"] != prev or b["digest"] != expect:
                return {"ok": False, "reason": "第 %d 基线断链" % (i + 1)}
            prev = b["digest"]
        return {"ok": True, "reason": None}

    # ---------- 封印验签 ----------
    def _fingerprint(self) -> str:
        return _sha(_canon({"baseline": self._baseline}))

    def seal(self) -> str:
        if self._safe:
            raise GuardError("safe_mode 只读，禁止封印")
        self._seal = self._fingerprint()
        self._flush()
        return self._seal

    def verify(self) -> dict:
        if self._seal is None:
            return {"ok": False, "reason": "未封印"}
        ok = self._fingerprint() == self._seal
        return {"ok": ok, "reason": None if ok else "基线已破，篡改现形"}

    def safe_mode(self, on: bool) -> bool:
        self._safe = bool(on)
        self._flush()
        return self._safe

    def is_safe(self) -> bool:
        return self._safe

    def _flush(self):
        if not self._ledger_path:
            return
        state = {"baseline": self._baseline, "seal": self._seal,
                 "safe": self._safe}
        with open(self._ledger_path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    guard = SeedGuard(os.path.join(base, "YUANSHEN-SEED.md"),
                      os.path.join(base, "YUANSHEN-SEED.json"))
    print("结构：", guard.verify_structure())
    print("锚：", guard.verify_anchor())
    print("一致性：", guard.verify_consistency())
    print("指纹：", guard.fingerprints())
