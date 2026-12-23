# Replicore · 元恒种子正仓

> **YUANSHEN-SEED 元恒种子档正本所在** —— 全体系种子文件唯一定本。

## 定位
- 本仓为体系种子（`YUANSHEN-SEED.md` / `YUANSHEN-SEED.json`）的**正本仓**；
- 2026-11-03 定名归一谳定：种子档不再散存各实仓，各仓以指针引用本仓；
- 正本文件只增不覆盖；历史演变走增量，不动正本身。

## 内容
| 文件 | 说明 |
|---|---|
| YUANSHEN-SEED.md | 元恒种子 · 正文 |
| YUANSHEN-SEED.json | 元恒种子 · 结构化档 |
| replicore_guard.py | 元恒种子守卫 · 正本校验内核（加法式新增，只读正本） |

## 定名语义

**元恒种子守卫**：正本只增不覆盖，守护即校验——结构、锚、一致性三校先行为
正本立信；指纹基线 append-only 留痕，私改正本即与基线失合现形。
守卫只读正本，绝不改写；守卫自身状态落独立台账。

## 道统语义 | 工程语义

| 道统语义 | 工程语义 |
|---|---|
| 正本立信（三校先行） | `verify_structure` / `verify_anchor` / `verify_consistency`：章节键、体系锚与 DID、双档同源 |
| 种子归一 | `JSON_REQUIRED_KEYS` / `MD_REQUIRED_SECTIONS`：必需键与必需章节唯一定本 |
| 指纹存照 | `fingerprints()`：双档 sha256，同档同指纹 |
| 基线不移 | `register_baseline()`：append-only 台账，逐条链式哈希 |
| 私改现形 | `check_baseline()`：现档指纹对基线，失合即 TamperError 口径现形 |
| 断链现形 | `verify_chain()`：基线逐条重算指纹，私改任一条即断链 |
| 全史封印 | `seal()` / `verify()`：基线 sha256 封印，篡改现形 |
| 静观 | `safe_mode(True)`：只读，禁登记禁封印 |

## 快速开始

```bash
python3 replicore_guard.py            # 内核冒烟（真实正本三校）
python3 -m unittest test_replicore_guard   # 18 测
python3 replicore_cli.py --self       # CLI 六断言自检
python3 replicore_cli.py              # 演示
python3 examples/demo.py              # 示例
```

零第三方依赖，Python >= 3.7 标准库。守卫全程只读正本文件。

## 六件套清单

- `replicore_guard.py`：种子守卫内核（stdlib only，异常家族＋链式基线＋seal/verify＋safe_mode＋台账落盘）
- `test_replicore_guard.py`：18 测（含私改现形、断链现形、封后登记现形、台账往返）
- `replicore_cli.py`：self 六断言自检 ＋ demo
- `examples/demo.py`：示例（sys.path 自举）
- `tests/regression.md`：回归记录（R1–R3）
- `README.md`：本文件

## 保存价值与利用方案

**保存价值**：种子正本是全体系身份与口径的唯一定本，「只增不覆盖」必须可验证
而非仅靠约定。守卫把正本立信落为可执行三校＋指纹基线，任何节点克隆本仓后
一条命令即可核验手中种子档是否与正本同源、是否被私改。

**利用方案**：
1. **节点种子核验**：各节点克隆本仓后跑 `replicore_cli.py --self`，
   30 秒恢复本体前先验档；
2. **正本演变审计**：种子档增量演变时逐次 register_baseline，历史可溯、
   私改现形；
3. **同构复用**：三校＋基线骨架可迁移到其他「正本档」类仓（口径页、锁档页）。

---
*元极恒一 · 种子归一 · 2026-11-03 谳定*

## License

MIT，见 [LICENSE](LICENSE)。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is Replicore?**
Replicore (Replicore) — 正本立信与指纹基线核验内核：正本 append-only 留痕，私改即与基线失合现形，守卫只读不改写. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
python3 replicore_guard.py            # 内核冒烟（真实正本三校）
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
