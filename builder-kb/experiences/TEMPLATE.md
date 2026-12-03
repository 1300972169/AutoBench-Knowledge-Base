---
object_type: ExperienceSummary
id: exp-builder-<benchmark-slug>-YYYY-MM-DD
kb_type: builder
title: "<Benchmark 名称> 造题与环境合成实战经验总结"
benchmark_or_topic: "<benchmark-slug>"
date: "YYYY-MM-DD"
domains:
  - <domain>
related_patterns:
  - <bkb-pattern-id>
sources: []
status: active
---

# <Benchmark 名称> 造题与环境合成实战经验总结（YYYY-MM-DD）

> **文件命名规范**：放入 `builder-kb/experiences/`，文件名必须以日期为后缀，格式为 `<benchmark-or-topic>_YYYY-MM-DD.md`（同日多次提交可用 `_YYYY-MM-DD_HHMM.md`）。

## 1. 背景与本次构建概况
- **目标领域与构建需求**：
- **原始数据与环境形态**：（如 Harbor / Docker / 静态快照 / 离线 MCP / 公式库）
- **产出规模与良率**：（候选生成数 → 各阶段过滤留存数 → 最终有效任务数）

## 2. 本次验证有效的合成策略（What Worked）
- 列出本次带来显著良率、区分度或真实性提升的构题、环境构造、真值生成或行为探针策略（附量化对比）。

## 3. 踩坑记录与低效尝试（What Failed / Anti-Patterns）
- 记录导致高废题率、题面与判分器割裂、提示泄漏、容器崩溃或跨任务负迁移的失败尝试与根因。

## 4. 对 `builder-kb/core/` 的修订与沉淀建议
- 哪些通用方法值得提升写回 `builder-kb/core/` 长期保存？哪些具体业务数据或临时调优只保留在本次日志中？

## 5. 下次同类 Benchmark 构造前必查清单
- [ ] 检查项 1
- [ ] 检查项 2
- [ ] 检查项 3
