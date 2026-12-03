---
object_type: AutoResearchNote
id: ar-judge-kb-bootstrap-2026-12-03
kb_type: judge
title: "冷启动 Auto-Research 总结：35 篇文献中的 Judge 与校准核心观察"
benchmark_or_topic: kb-bootstrap
date: "2026-12-03"
domains:
  - general
  - infra
  - finance
  - code
  - cowork
  - office
  - retrieval
  - multimodal
sources:
  - jnote-evalopt
  - jnote-envaudit
  - jnote-soft-sverl
  - jnote-sol-execbench
  - jnote-rsibench-infra
  - jnote-evocowork
  - jnote-omegause-officeval
  - jnote-bankertoolbench
  - jnote-specengineeringbench
  - jnote-agenticrl-bench
  - jnote-gbench
  - jnote-scientific-taste
  - jnote-recursive-automated-ai-research
status: active
---

# 冷启动 Auto-Research 总结：35 篇文献中的 Judge 与校准核心观察（2026-12-03）

> 本篇为 `judge-kb/auto-research/` 的第一篇带时间后缀记录，汇总建库阶段精读 35 篇 Judge 相关文献后的核心实证观察与开放问题，供后续实验自主探索。按主题查找全部论文笔记请见 [`../_index.md`](../_index.md)。

## 1. 实证中最反复出现的有效机制

- **执行门控先于 LLM 审查**：[EnvAudit](../notes/envaudit.md) 发现 LLM 生成的增强测试有 61.9% 在金标准补丁上直接失败，SWE-bench Verified 有 28.5% 可被错误补丁绕过（虚增 Pass@1 +14.14 pp）；[SpecEngineeringBench](../notes/specengineeringbench.md) 中 67.44% 测试直接把有缺陷实现当 Oracle。代码与沙箱判分器必须先过参考解实跑、空/破坏解必挂与变异测试。
- **硬熔断 + 零免费分 + 返工负权**：[OmegaUse-OfficeVal](../notes/omegause-officeval.md) 将可用性硬熔断叠加 ±1/±3/±5 对称返工负权与工时/市场价加权，直接改写纯均分榜单排序；[EnvOpt](../notes/envopt.md) 用 `guards` 封死不操作拿免费分；[DeepSearchQA](../notes/deepsearchqa.md) 单独抓捕冗余答案对冲（Extraneous Answers）。
- **复杂交付物避免粗暴转纯文本**：[BankerToolBench](../notes/bankertoolbench.md) 的沙箱裁判 Gandalf（程序查 Excel 公式/PPT）达到 88.2% 人类共识一致率；[FrontierCowork](../notes/frontiercowork.md) 对 Excel 采用“原地改数重算”验活公式。
- **开放域 Judge 校准与负结果留存**：[EvalOpt](../notes/evalopt.md) 用分歧采样提升有效标注产率 +37.3%，分离“规则是否真执行（Implementation Check）”与“效果是否提升（Effectiveness Check）”，并在回滚时保留失败诊断（不留历史掉 4.5 pp，19 域一致率 61.5% → 69.6%）；[Scientific Taste](../notes/scientific-taste.md) 强调成对偏序强制做 A↔B 位置互换一致。
- **性能与长程任务的物理隔离**：[SOL-ExecBench](../notes/sol-execbench.md) 拦截 14.5%（589 例）计时与精度作弊；[RSIBench-Infra](../notes/rsibench-infra.md) 用 OCI 镜像层做三作业物理隔离；[gBench](../notes/gbench.md) 严格分离基建异常（exit 2）与模型 0 分。

## 2. 最值得警惕的失效案例

- **白盒通过率与人类感知倒挂**：[EvoCowork](../notes/evocowork.md) 显示四模态白盒健全度与盲审人工 MAE 排序完全相反（PPT 白盒 1.00 但 MAE 9.58 最高；Excel 白盒 0.43 但 MAE 3.78 最低）。
- **同源自裁判坍塌**：[Soft-SVeRL](../notes/soft-sverl.md) 实证生成与裁判共享参数会诱发 Always-Yes Collapse（73.9% → 55.1%）；而 [Recursive AutoResearch](../notes/recursive-automated-ai-research.md) 提醒搜索越强越容易钻评测器空子。
- **Agent 自报完成不可信**：[AgenticRL-Bench](../notes/agenticrl-bench.md) 中 91%（326/357）失败尝试自称已完成。

## 3. 后续实验待探索问题

1. **语义冻结 vs 反作弊热更新**：语义评判冻结防坍塌的同时，面对新暴露的运行时/沙箱作弊，能否以“只增不减 + 金标/等价解双测”安全补充机械反作弊检查？
2. **主观/半结构化领域的最小人工校准预算**：在表格/PPT/写作风格等场景下，用分歧采样需要多少人类成对偏序即可达到稳定的人机一致率？
3. **后续回写约定**：每次完成一个 Benchmark 的评测或 Judge 校准后，在本目录新增 `<benchmark>_YYYY-MM-DD.md`，重点记录**有效判准、捕获的新型作弊、误杀/漏判案例与回滚原因**。
