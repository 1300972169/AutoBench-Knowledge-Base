---
object_type: ExperienceSummary
id: exp-judge-kb-bootstrap-2026-12-03
kb_type: judge
title: "冷启动建库总结：36 项调研中的 Judge 核心观察"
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
  - src-evalopt
  - src-envaudit
  - src-soft-sverl
  - src-sol-execbench
  - src-rsibench-infra
  - src-evocowork
  - src-omegause-officeval
  - src-bankertoolbench
  - src-specengineeringbench
  - src-agenticrl-bench
  - src-gbench
  - src-scientific-taste
status: active
---

# 冷启动建库总结：36 项调研中的 Judge 核心观察（2026-12-03）

> 本篇为 `judge-kb/experiences/` 的第一篇带时间后缀记录，仅汇总冷启动精读 36 篇材料后的高信号实证观察，供后续实验自行探索与验证；完整按主题索引请见 [`../_index.md`](../_index.md)。

## 1. 实证中最反复出现的有效机制

- **执行门控先于 LLM 审查**：[EnvAudit](../../notes/envaudit.md) 发现 LLM 生成的增强测试有 61.9% 在金标准补丁上直接失败，SWE-bench Verified 存在 28.5% 可被错误补丁绕过的漏洞（虚增 Pass@1 +14.14 pp）；[SpecEngineeringBench](../../notes/specengineeringbench.md) 中 67.44% 测试直接把有缺陷实现当 Oracle。代码与沙箱判分器必须先过参考解实跑、空/破坏解必挂与变异测试。
- **硬熔断 + 零免费分 + 返工负权**：[OmegaUse-OfficeVal](../../notes/omegause-officeval.md) 用可用性硬熔断叠加 ±1/±3/±5 对称返工负权及工时/市场价加权，直接改写纯均分榜单排序；[EnvOpt](../../notes/envopt.md) 用 `guards` 封死不操作拿免费分；[DeepSearchQA](../../notes/deepsearchqa.md) 单独识别多余答案对冲（Extraneous Answers）。
- **复杂交付物避免粗暴转纯文本**：[BankerToolBench](../../notes/bankertoolbench.md) 的沙箱裁判 Gandalf（程序查 Excel 公式/PPT）达到 88.2% 人类共识一致率；[FrontierCowork](../../notes/frontiercowork.md) 对 Excel 采用“原地改数重算”验活公式。
- **开放域 Judge 校准**：[EvalOpt](../../notes/evalopt.md) 用分歧采样提升标注有效率 +37.3%，分离“规则是否真执行（Implementation Check）”与“效果是否提升（Effectiveness Check）”，并在回滚时保留失败诊断（19 域一致率 61.5% → 69.6%）；[Scientific Taste](../../notes/scientific-taste.md) 强调成对比较必查 A↔B 位置互换一致。
- **性能与长程任务的物理隔离**：[SOL-ExecBench](../../notes/sol-execbench.md) 拦截 14.5%（589 例）计时与精度作弊；[RSIBench-Infra](../../notes/rsibench-infra.md) 用 OCI 镜像层做三作业物理隔离；[gBench](../../notes/gbench.md) 把基建异常（exit 2）与模型 0 分严格分离。

## 2. 最值得警惕的失效案例

- **白盒通过率与人类感知倒挂**：[EvoCowork](../../notes/evocowork.md) 显示四模态白盒健全度与盲审人工 MAE 排序完全相反（PPT 白盒 1.00 但 MAE 9.58 最高；Excel 白盒 0.43 但 MAE 3.78 最低）。
- **同源自裁判坍塌**：[Soft-SVeRL](../../notes/soft-sverl.md) 实证生成与裁判共享参数会导致 Always-Yes Collapse（准确率 73.9% → 55.1%），Judge 必须与造题过程做好隔离。
- **Agent 自报完成不可信**：[AgenticRL-Bench](../../notes/agenticrl-bench.md) 中 91%（326/357）失败尝试自称已完成。

## 3. 后续实战待验证方向

- 后续每完成一个真实 Benchmark 的 Judge 构建或校准，请在此目录追加 `<benchmark>_YYYY-MM-DD.md`，重点记录：**哪些判准真拉高了人机一致率、抓到了什么新型作弊、哪些规则反而造成误杀或过苛熔断**。
