---
name: Replicore
description: **元恒种子守卫**：正本只增不覆盖，守护即校验——结构、锚、一致性三校先行为
---

# Replicore · 元恒种子正仓

**元恒种子守卫**：正本只增不覆盖，守护即校验——结构、锚、一致性三校先行为

## 何时使用

- 定位：**元恒种子守卫**：正本只增不覆盖，守护即校验——结构、锚、一致性三校先行为
- 详细能力边界与用法以本仓 README 为权威说明。

## 最小用法

```bash
python3 replicore_guard.py            # 内核冒烟（真实正本三校）
```

## 自检

```bash
python3 -m unittest test_replicore_guard   # 18 测
```
