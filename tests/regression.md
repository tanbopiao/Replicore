# 回归测试记录（Replicore）

## R1（2026-12-01，V1.0 首次回归）
- 范围：`python3 -m unittest test_replicore_guard`（18 测）。
- 结果：全绿。覆盖真实正本三校（结构/锚/一致性）、指纹稳定、
  缺章节现形、缺键现形、锚不符现形、DID 格式现形、双档失合现形、
  基线登记与复核、私改现形（TamperError）、封后登记现形、封印篡改现形、
  safe_mode 只读、台账往返后基线仍生效。
- 回归结论：本轮改动后重跑 unittest，全部通过，无回归。

## R2（2026-12-01，CLI 自检回归）
- 范围：`python3 replicore_cli.py --self`（6 断言）。
- 结果：6/6 通过。
- 回归结论：通过，无回归。

## R3（2026-12-01，示例与内核冒烟回归）
- 范围：`python3 replicore_guard.py`、`python3 replicore_cli.py`、
  `python3 examples/demo.py`。
- 结果：三者均正常输出，真实正本档三校全过、基线校验 ok。
- 回归结论：通过，无回归。正本文件（YUANSHEN-SEED.md/.json）全程只读未动。
