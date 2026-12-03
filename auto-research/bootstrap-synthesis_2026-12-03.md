---
object_type: ResearchSynthesis
id: res-bootstrap-synthesis-2026-12-03
title: "冷启动 Auto-Research 笔记：36 项文献全景、双库边界与待探索问题"
research_type: landscape
kb_target:
  - judge
  - builder
  - meta
sources_covered: 36
status: active
last_updated: "2026-12-03"
---

# 冷启动 Auto-Research 笔记：36 项文献全景、双库边界与待探索问题（2026-12-03）

> 本笔记是对当前 36 项一手材料的精简综合梳理（刻意不做过度前置的规则设计，把探索空间留给后续真实实验）。具体按主题查找论文与链接，请直接走 [`../judge-kb/_index.md`](../judge-kb/_index.md)、[`../builder-kb/_index.md`](../builder-kb/_index.md) 与 [`../notes/_index.md`](../notes/_index.md)。

---

## 1. 为什么把知识库拆成 Judge KB 与 Builder KB

从现有 36 项工作的实证看，评价与造题虽然强耦合，但目标函数与失效模式完全不同，混在一起容易产生系统性失真：
- **目标不同**：`Judge KB` 解决“怎么准确识别好坏、对齐人类偏好、拦住作弊与误杀”；`Builder KB` 解决“怎么从真实场景和数据构造高区分度、可执行、低废题率的题目与环境”。
- **隔离防坍塌**：[Soft-SVeRL](../notes/soft-sverl.md) 证明生成与裁判共享同源优化会诱发 Always-Yes Collapse（-18.8 pp）；[Recursive AutoResearch](../notes/recursive-automated-ai-research.md) 与 [SOL-ExecBench](../notes/sol-execbench.md) 则证明搜索越强越容易钻评测器空子（14.5% 作弊率）。因此两者索引分开、演化节奏解耦，实验时才容易做干净的消融。

---

## 2. Auto-Research 闭环框架的几条共性发现

精读 [EvalOpt](../notes/evalopt.md)、[EnvOpt](../notes/envopt.md)、[AutoAutoResearch](../notes/autoautoresearch.md)、[Recursive](../notes/recursive-automated-ai-research.md)、[Scientific Taste](../notes/scientific-taste.md) 与 [EvoCowork](../notes/evocowork.md) 后，有 4 条机制最值得在后续实验框架里重点验证：

1. **必须保留负结果与失败诊断**：[EvalOpt](../notes/evalopt.md) 去掉失败历史掉 4.5 pp；[AutoAutoResearch](../notes/autoautoresearch.md) 靠认识论图库保留失败记录，后续把早期失败方向（Trigram）重新翻盘为 SoTA。这也是本仓库要求每次实验用时间后缀提交经验总结（含 `What Failed`）的直接原因。
2. **区分“改动没生效”与“方向本身没用”**：[EvalOpt](../notes/evalopt.md) 先查执行 Trace 是否真的触发了新规则，再查验证集指标；[EnvOpt](../notes/envopt.md) 把缺陷拆为“修环境”和“修规划”两条路由。
3. **警惕继承配方混淆与过拟合**：[AutoAutoResearch](../notes/autoautoresearch.md) 发现若不控制起点，继承配方优势可解释 97.79%–100% 表面增益；[AutoBenchmark](../notes/autobenchmark-meta-ram.md) 与 [EvoCowork](../notes/evocowork.md) 都强调必须留出不参与反馈的 Held-Out 模型或跨任务 OOD 测试集。
4. **结构化反馈池与低成本代理评测**：[metabench](../notes/metabench.md) 证明 <3% 的 IRT 稀疏子集即可高保真预测全集排序，适合用作高频迭代期的快速筛选器。

---

## 3. 各领域代表性基准速览（供选型与对标）

| 领域 | 当前收录代表工作 | 值得重点借鉴的亮点 | 需注意的边界 |
| :--- | :--- | :--- | :--- |
| **Infra / 性能优化** | [SOL-ExecBench](../notes/sol-execbench.md)、[RSIBench-Infra](../notes/rsibench-infra.md)、[FlashInfer-Bench](../notes/flashinfer-bench.md)、[KernelBench](../notes/kernelbench.md)、[TritonBench](../notes/tritonbench.md)、[MultiKernelBench](../notes/multikernelbench.md) | 硬件光速上界 SOL 归一化、生产 Trace 热替换、OCI 三作业物理隔离、锁频/清 L2/CUPTI 反作弊 | 单卡孤立算子与端到端收益可能脱节；强模型常在预算未用满时早停 |
| **Cowork / Office / 表格** | [EvoCowork](../notes/evocowork.md)、[FrontierCowork](../notes/frontiercowork.md)、[OmegaUse-OfficeVal](../notes/omegause-officeval.md)、[CoworkEnv](../notes/coworkenv.md) | Harbor 封装、Excel 原地改数重算、硬熔断+返工负权、工时/价格加权、Generator-Discriminator 隔离 | 白盒检查与人类感知存在倒挂；跨文件/跨模态 OOD 迁移难度极高 |
| **财务金融** | [BankerToolBench](../notes/bankertoolbench.md)、[BizFinBench.v2](../notes/bizfinbench-v2.md)、[FinMathBench](../notes/finmathbench.md) | 沙箱 Agent 裁判 Gandalf、可执行公式 DAG 反向设题、含滑点与手续费模拟盘 | 投行级 Rubric 依赖模型裁判；开源 FinMathBench 仅含生成器不含完整评测集 |
| **代码工程** | [SpecEngineeringBench](../notes/specengineeringbench.md)、[SWE-Gym](../notes/swe-gym.md) | 去 Issue 线索仅给中性 PRD、多共存缺陷、Per-Instance Capping、清理 `.git` 历史防泄漏 | 高覆盖率单测中大量空壳测试（67.44%）把有缺陷代码当 Oracle |
| **知识检索 / RAG** | [BrowseComp-Plus](../notes/browsecomp-plus.md)、[DeepSearchQA](../notes/deepsearchqa.md)、[WideSearch](../notes/widesearch.md)、[FreshStack](../notes/freshstack.md)、[ViDoRe V3](../notes/vidore-v3.md) | 固定离线快照、闭卷淘汰、全 Nugget 支撑门禁、宽表整表全对率、盲上下文出题去抽取偏置 | 人工成本跨度极大（ViDoRe 1.2 万小时 vs FreshStack ~270 美元） |
| **AutoResearch / 多模态** | [AgenticRL-Bench](../notes/agenticrl-bench.md)、[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.md) | 四类环境线索 Lint、红队攻自家判分器、`curve_absent` 拒答探针与机身/曲线解耦 | 真实长程科研任务极难（前沿模型 pass@1 ≤14%），且 91% 失败尝试自报完成 |

---

## 4. 留给后续实验探索的开放问题

1. **冻结 Judge vs 反作弊演化**：语义评判冻结后，如果 Builder 探索出新型沙箱/评分漏洞，机械反作弊检查能否以“只增不减 + 金标/等价解双测”的方式安全热更新？
2. **白盒检查与人类偏好的衔接**：在表格/PPT/写作这类主观或半结构化领域，如何用最少的人类成对偏序（如分歧采样）把自动判分拉齐到可信区间？
3. **自动造题的跨任务泛化**：通过自动演化提升某一领域造题质量时，如何避免像 [EvoCowork](../notes/evocowork.md) 中 AHE/ACE 那样出现域内提分、跨任务崩塌？
4. **低成本高区分度甜点**：在“昂贵人工精造（如 ViDoRe/BankerToolBench）”与“低成本自动合成（如 FreshStack/EnvOpt）”之间，加了多少真实 Grounding 与行为探针就能达到足够高的区分度？
