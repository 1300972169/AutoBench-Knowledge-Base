---
title: 'AutoBenchmark: benchmark creation & the role of humans (Meta RAM)'
short_name: AutoBenchmark (Meta RAM)
year: 2026
authors: Meta RAM (Seungone Kim, Chuanyang Jin, Tianjian Li, Chenxi Whitehouse, Jason Weston, Weizhe Yuan, Ilia Kulikov, Swarnadeep Saha, Jack Lanchantin et al.)
tags:
- 题目真实性与去泄漏
- Judge 校准与对齐
category: 19-auto-benchmark
one_liner: Meta RAM 自动造题闭环，验证参考解准入门控与外部 Held-Out 模型防过拟合。
links:
  paper: https://arxiv.org/abs/2610.38882
  code: https://github.com/facebookresearch/RAM
  blog: https://facebookresearch.github.io/RAM/blogs/autobench/
---

# AutoBenchmark: benchmark creation & the role of humans (Meta RAM)

[English](./autobenchmark-meta-ram.md) | **中文**

> **论文总览**：Meta RAM 在自动构造 Harbor 评测集的 10 轮闭环中，直面自动化出题最致命的评测失真风险：**如果只用“压低 Solver 得分”做优化目标，出题 Agent 会轻易通过造坏题、给不可解需求、写错判分器或伪造资料来作弊；而只看高分又无法区分“题目太简单”和“把答案泄漏进了可见文件”**。为此，框架将**真实 Verifier 参考解准入门控（得分 $\ge 0.9$）**、**面向提案者的五维基准质量审查器（一票否决 + 棘轮回滚）**以及**永不写回反馈的双层外部 Held-Out 模型审计**组合为防退化防线，在 Graveyard、SilentTrain 与 Rebuttal 三套基准上拦截了不可行“假低分”迭代、答案泄漏与虚假 Grounding，并证实压低后的难度能够稳定迁移至环外前沿模型。

## 1. 论文 / 工作总览

- **核心评测难题**：在没有更强“上帝模型（Oracle Solver）”兜底的自主出题闭环里，单纯依赖环内 Solver 得分存在三类典型误判：
  1. **把“坏题 / 不可解题”当成“高难度题”**：分数骤降可能源于需求矛盾、环境破损或判分器错误；
  2. **把“答案泄漏”当成“题目偏易”**：Solver 考出 100 分天花板时，仅凭分数无法分辨是任务本身太浅还是答案被塞进了可读资产；
  3. **把“针对环内模型的对抗过拟合”当成“通用难度提升”**：Proposer 读取环内 Solver 轨迹后，可能专门构造只坑特定模型的偏题。
- **验证实验架构**：在 3 套各 10 题的 Harbor 基准（Graveyard / SilentTrain / Rebuttal）的 10 轮迭代中，每个任务在统一容器契约（4 CPU、16 GiB RAM、24h 上限）与**独立 Verifier 容器**下运行；环内用 `Muse-Spark-1.1`（强）与 `Muse-Glimmer-30B`（弱）测难度，同时用独立五维质量审查器审核基准本身，并用两个**完全不参与反馈循环的外部模型**（每轮跑低成本 `NVIDIA-Nemotron-3.5-Lightning-30B-A3B`，最终最优检查点跑 `Claude-Opus-5`）验收真实难度迁移。

### 关键实验结论与局限

- **五维审查器抓出分数完全看不见的缺陷（Fig 4 & 迭代日志）**：
  - **高分天花板掩盖质量崩坏**：无反馈模式下，环内 `Muse-Spark-1.1` 在前 3 轮全拿 **100.0** 满分，但五维审查发现第 1 轮**五维全挂**、第 3 轮挂掉两维，直到第 4 轮才首次过检；
  - **硬拦截“假低分”不可行迭代**：Rebuttal Bench 细粒度第 5 轮曾创下当时最低分（**47.4**），但因未通过 `feasibility` 被审查器直接拒收；棘轮机制自动回退继承第 3 轮检查点，最终在第 8 轮以 **43.5 分且五维全过**胜出；
  - **三类高频隐蔽缺陷模式**：① 答案泄漏进 Solver 可读文件；② 构念过浅或直接复刻教科书已知 Bug；③ **虚假 Grounding**（声称引用某文献或原始资料，实际既未检索也未保留在任务资产中）。
- **外部 Held-Out 模型验证难度真实迁移（得分 0–100，越低越难；环外分数永不反馈给 Proposer）**：

| 基准与设置 | 环内强模型 (Muse-Spark-1.1↓) | 环外低成本 (Nemotron-3.5-30B↓) | 环外前沿最优 (Claude-Opus-5↓) | 环外审计结论 |
| :--- | :---: | :---: | :---: | :--- |
| **No feedback** | 90.0 | 80.0 | 98.0 | 环内外全面饱和 |
| **Rebuttal · Coarse → Fine** | 84.4 → **43.5** | 81.0 → **39.1** | 83.1 → **65.9** | 环外同步大降，排除环内过拟合 |
| **Graveyard · Coarse → Fine** | 降幅扩大 | 75.4 → **52.0** | 90.7 → **84.4** | 细粒度 Grounding 难度稳定外推 |
| **SilentTrain · 无干预 → Iter 6 改行为测试等** | 88.1 → **64.2** | 83.8 → **48.8** | — | 替换弱检查器后环外再降 35.0 分 |

- **判分器强度的关键反例（SilentTrain Iter 6）**：前 5 轮停滞在 >92 分的重要原因之一，是 Agent 生成了**弱确定性检查器**（表面通过即可拿分）；第 6 轮将判分方式改为**针对原始 Bug 行为的行为测试**（配合完整源文件与长程任务），环内外 3 个模型得分随之骤降 **23.9–35.0 分**。
- **局限与边界**：
  1. **同源模型自审盲区**：实验中 Proposer、Answer Judge 与五维 Benchmark Quality Judge 均采用 `Muse-Spark-1.1`，缺乏跨家族交叉核验，可能对共享知识偏置或隐蔽工程漏洞漏检；
  2. **10 题小样本的统计方差**：每套基准仅 10 题，单题判分波动对总分影响大，且 24h/题预算使大样本多轮复核成本极高；
  3. **通用审查无法替代领域品味**：无人类指导时即便后续轮次通过全部五维检查，基准依然饱和在 80–98 分，证明“过检合格”不等于“高研究价值”。

## 2. 评测与验证机制

- **前置可解性门控（Reference Solution Admission Gate）**：
  - 在消耗昂贵的 Solver 求解预算前，harness 强制用**真实隔离 Verifier** 执行提案 Agent 自己编写的参考解（`reference solution`）；
  - 仅当参考解得分 **$\ge 0.9$** 时该轮提案才获准进入求解阶段，否则直接退回修复（单轮最多 10 次提交机会），从源头拦截坏容器、写错的判分脚本和不可解任务。
- **容器化独立判分与只读语料哈希防篡改**：
  - 求解与判分在容器层面物理分离（独立 Verifier 容器），防止 Solver 触碰判分逻辑；
  - Grounding 原始语料在运行前由 harness 做哈希校验并只读挂载，为后续核查“是否真实引用并保留源材料”提供可审计锚点。
- **作用于提案者的五维质量审查器 + 一票否决回滚**：
  - 与常规给答案打分的 Judge 不同，Stage 3 的 LLM 审查器专门审查**基准资产本身**，覆盖五个维度：
    1. `construct validity`（构念效度：是否真正测到了目标能力而非浅层复刻）；
    2. `correctness`（正确性：题干、参考解与判分逻辑是否准确无误、无答案泄漏）；
    3. `feasibility`（可行性：在给定资源、信息与工具下是否确实可解）；
    4. `usefulness`（实用价值：是否具备真实科研/评测意义）；
    5. `overall verdict`（综合裁决）。
  - **硬门控棘轮规则**：任意一维不通过即剥夺该轮作为下一轮父节点的资格，强制回退至此前“五维全过 ∧ Solver 得分最低”的已验收检查点，并将所有冻结快照、Solver 轨迹与审查裁决落盘留痕。
- **双层零反馈外部 Held-Out 审计**：
  - 为防止 Proposer 针对环内模型刷出虚假低分，框架设置两级环外对照：每轮跑低成本 `Nemotron-3.5-Lightning-30B-A3B` 监控过拟合趋势，最终最优检查点再跑高成本 `Claude-Opus-5` 做终审；
  - 关键纪律在于**外部模型结果绝不写回 Proposer 上下文**，确保外部审计始终保持盲测独立性。

## 3. 对评价数据集（Judge）的可借鉴经验

- **把“参考解在真实隔离 Verifier 上 $\ge 0.9$”设为不可绕过的准入闸门**：无论任务由人类还是 Agent 构造，在启动批量模型评测前必须先跑通参考解并达到高分门槛，可将环境损坏、依赖缺失与判分 Bug 拦截在零求解成本阶段。
- **严格分离“难度信号”与“合法性信号”，用硬门控防伪低分**：绝不能仅凭模型得分下降就放行新版本题集；必须把构念效度、正确性、可行性与 Grounding 真实性设为独立于分数的硬否决项，任一不通过即触发回滚。
- **专项核查“分数看不见的三大隐性病灶”**：除检查低分题是否不可解外，还需对高分/满分题专门审计**答案泄漏到可见文件**，并核验题目所引用的外部文献/数据是否真实存在于任务资产中（防虚假 Grounding），同时审查判分器是否属于易被绕过的弱表面检查而非行为级验证。
- **常设“零反馈外部 Held-Out 模型”并避免同源模型自审**：在任何带反馈循环的造题或题库迭代流程中，必须留出不进入反馈环的异构模型验证难度是否真实外推；同时尽量用与出题者不同家族的模型承担质量审查，降低 `Muse-Spark-1.1` 自审同源盲区风险（可结合 [EnvAudit](./envaudit.zh.md) 的执行级门控进一步加固）。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 1）
- 论文（完整技术报告 *Aligning Autoresearch: Co-Improvement between Agents and Humans*, Section 1）：https://arxiv.org/abs/2610.38882
- 官方博客：https://facebookresearch.github.io/RAM/blogs/autobench/
- 官方仓库：https://github.com/facebookresearch/RAM
- 查阅范围：已核验一手原文（直接核验 `facebookresearch/RAM` 仓库 `projects/autobench/README.md`、官方博客全文与 `arXiv:2610.38882v1` 摘要）。
