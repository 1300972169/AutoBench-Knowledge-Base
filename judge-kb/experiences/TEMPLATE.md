---
object_type: ExperienceSummary
id: exp-judge-<benchmark-slug>-YYYY-MM-DD
kb_type: judge
title: "<Benchmark 或评测主题> Judge 与核验实战经验总结"
benchmark_or_topic: "<benchmark-slug>"
date: "YYYY-MM-DD"
domains:
  - <domain>
related_patterns:
  - <jkb-pattern-id>
sources: []
status: active
---

# <Benchmark 或评测主题> Judge 与核验实战经验总结（YYYY-MM-DD）

> **文件命名规范**：放入 `judge-kb/experiences/`，文件名必须以日期为后缀，格式为 `<benchmark-or-topic>_YYYY-MM-DD.md`（同日多次提交可用 `_YYYY-MM-DD_HHMM.md`）。

## 1. 背景与本次评测范围
- **目标 Benchmark / 任务规模**：
- **判分机制**：（纯代码 / 沙箱单测 / Agent-as-a-Judge / Rubric / 混合路由）
- **校准或验证样本量与指标**：（如人机一致率、双序一致率、变异通过率）

## 2. 本次验证有效的经验（What Worked）
- 列出具体有效的判准、反作弊手段、Rubric 权重或校准策略（附可复现指标）。

## 3. 踩坑记录与失效案例（What Failed / Reward Hacks）
- 记录本次拦截到的 Reward Hack、误杀（False Negative）、漏判（False Positive）、量表饱和或回滚失败的改动及原因，避免后续重复踩坑。

## 4. 对 `judge-kb/core/` 的修订与沉淀建议
- 哪些跨任务复现的经验应合入 `judge-kb/core/` 对应专题卡片？哪些仅属当前任务特例？

## 5. 下次同类任务前必查清单
- [ ] 检查项 1
- [ ] 检查项 2
- [ ] 检查项 3
