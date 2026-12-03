---
title: 'AutoBenchmark: benchmark creation & the role of humans (Meta RAM)'
short_name: AutoBenchmark (Meta RAM)
year: 2026
authors: Meta RAM (Seungone Kim, Chuanyang Jin, Tianjian Li, Chenxi Whitehouse, Jason Weston, Weizhe Yuan, Ilia Kulikov, Swarnadeep Saha, Jack Lanchantin et al.)
tags:
- 自动造题闭环
- 任务设计
- 难度与抗饱和
category: 19-auto-benchmark
one_liner: Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料才能打破自主造题饱和。
links:
  paper: https://arxiv.org/abs/2610.38882
  code: https://github.com/facebookresearch/RAM
  blog: https://facebookresearch.github.io/RAM/blogs/autobench/
---

# AutoBenchmark: benchmark creation & the role of humans (Meta RAM)

[English](./autobenchmark-meta-ram.md) | **中文**

> **论文总览**：Meta RAM 将「由研究型 Agent 为研究型 Agent 自动构造 Harbor 评测集」建模为「提案 → 求解探针 → 五维质量审查」的 10 轮棘轮进化闭环，并系统消融了人类指导的粒度（无反馈 / 粗粒度一句话 / 细粒度规约 + 精选语料）与介入时机（提案前 vs 执行中）。在 3 套自建长程科研基准（**Graveyard Bench**、**SilentTrain Bench**、**Rebuttal Bench**，各 10 题）上的实验表明：无人类指导时自主造题迅速饱和（`Claude-Opus-5` 得分高达 **98.0**），仅给一句话目标也几乎无效；只有提供**细粒度任务规约 + 精选只读 Grounding 语料**，才能在 6 组 benchmark–solver 组合上将得分压低 **28–46.5 分**且迁移至外部未入环模型；在环路停滞时注入**执行阶段实例化指令**（拉长任务时域、换用完整源文件、改用行为测试）可再将得分拉低 **23.9–35.0 分**。

## 1. 论文 / 工作总览

- **核心问题**：前沿模型在静态基准上快速饱和，人工设计高质量长程科研基准又极其昂贵。AutoBenchmark 追问两个造题本质问题：（1）研究型 Agent 能否在 10 轮迭代预算内，端到端产出 Harbor 兼容的可执行评测包（容器环境、任务说明、Solver 可见证据、参考解与机器可检判分器）；（2）在「决定测什么（what）」与「如何实例化（how）」之间，人类专家的最小必要介入边界究竟在哪里。
- **三套自动构建的科研评测基准（每套 10 题 × 10 轮迭代）**：
  1. **Graveyard Bench（构思 / Ideation）**：考察模型能否识别并避开科学史上已被证伪或放弃的研究死胡同。Grounding 语料来自 Herrera-Perez et al. (2019) 临床医学反转集、ClinicalTrials.gov / AACT 阴性试验与 Psychology Reproducibility Project。
  2. **SilentTrain Bench（实验调试 / Experimentation）**：考察模型定位并修复「不抛异常、能跑通但静默拉低训练指标」的隐蔽缺陷。Grounding 语料来自 TrainCheck 静默错误库、PyTorch/TF/HF/DeepSpeed/nanoGPT/vLLM 等仓库 commit 历史、GH Archive 与 Imagenette。
  3. **Rebuttal Bench（同行评审 / Assessment）**：考察模型判断论文 Rebuttal 的逐条声明是否真正解决了审稿人指出的弱点。Grounding 语料来自 DISAPERE、PRRCA、ICLR 2024 OpenReview 公开评审以及 Nature Communications、eLife 透明评审记录。
- **人类反馈的四档对照设计**：
  1. **No feedback**：仅给通用规则，Agent 自主选域、定义构念并实现；
  2. **Coarse-grained proposal feedback**：提案前仅给一句话目标意图（定 what，不管 how）；
  3. **Fine-grained proposal feedback**：提案前提供详细任务规约 + 人工精选 Grounding 语料清单（定 what + 大部分 how）；
  4. **Fine-grained proposal + execution feedback**：在上一档基础上，于迭代中途审查产出并下发具体实例化修改指令。

### 关键实验结论与局限

- **难度随人类指导粒度与介入时机的变化（得分 0–100，越低越难）**：

| 基准与人类反馈设置 | Muse-Spark-1.1 (环内↓) | Muse-Glimmer-30B (环内↓) | Nemotron-3.5-30B (环外↓) | Claude-Opus-5 (环外最优↓) |
| :--- | :---: | :---: | :---: | :---: |
| **No feedback**（完全自主选域） | 90.0 | 84.0 | 80.0 | 98.0 |
| **Rebuttal Bench · Coarse-grained** | 84.4 | 83.7 | 81.0 | 83.1 |
| **Rebuttal Bench · Fine-grained** | **43.5** | **51.2** | **39.1** | **65.9** |
| **Graveyard Bench · Coarse-grained** | 较无反馈降 ≤ 13.8 | — | 75.4 | 90.7 |
| **Graveyard Bench · Fine-grained** | 较粗/无反馈大降 | — | **52.0** | **84.4** |
| **SilentTrain Bench · Fine-grained（无执行干预）** | 88.1 | 85.6 | 83.8 | — |
| **SilentTrain Bench · + Iter 6 执行阶段指导** | **64.2** | **54.2** | **48.8** | — |

- **核心造题实证**：
  - **纯自主与粗粒度意图均无法打破饱和**：无反馈下外部强模型 `Claude-Opus-5` 拿下 **98.0**，环内 `Muse-Spark-1.1` 在前 3 轮更是连续拿满 100.0；给出一句话方向（Rebuttal Coarse-grained）几乎与无反馈打平（Glimmer 83.7 vs 84.0，Nemotron 81.0 vs 80.0）。
  - **细粒度规约 + 一手 Grounding 语料是核心难度杠杆**：提供详细 Spec 与精选源材料后，6 组 benchmark–solver 得分整体下降 **28–46.5 分**，且在两个从未参与反馈的外部模型上同步生效（如 Rebuttal 环外 Opus-5 从 83.1 降至 65.9，Nemotron 从 81.0 降至 39.1）。
  - **停滞期的“纯实例化”纠偏可重启难度跃迁**：SilentTrain 前 5 轮停滞在 >92 分；第 6 轮分叉后人工仅注入 3 条工程实现指令（① 设为数小时级长任务；② 使用完整 Grounding 源文件而非节选替身；③ 使用针对原始 Bug 行为的行为测试而非弱确定性检查器），在不改测什么的前提下将 3 个模型的得分再压低 **23.9–35.0 分**。
- **局限与边界**：
  1. **小样本与高成本**：每套基准仅含 10 道长程题（单题 24 小时预算上限、10 轮迭代），统计方差偏大且端到端构造开销高昂；
  2. **Proposer 未经专门训练**：框架仅依赖推理期多轮循环而非 RL 训练 Proposer，如何扩大 Proposer 与 Solver 的能力差仍是开放问题；
  3. **科学品味尚无法自主涌现**：缺乏人类选域与语料筛选时，仅靠“压低 Solver 得分 + 通用审查”仍会退化为 >80 分的饱和基准；
  4. **同源模型循环风险**：Proposer 与审查器共用 `Muse-Spark-1.1`，存在共享盲区。

## 2. 任务、环境与数据构造机制

- **Harbor 标准化任务包与统一执行契约**：
  - 每轮提案需端到端生成完整 Harbor 评测包：可执行容器环境、任务指令、Solver 可见证据资产、证明可解性的参考解（`reference solution`）以及机器可检判分脚本；
  - 求解阶段固定统一资源配额（**4 CPU、16 GiB 内存、24 小时 Agent 预算**），判分放在**独立 Verifier 容器**中执行，保证跨轮构造的难度变化可比且防止环境污染。
- **只读哈希 Grounding 语料挂载与一手资产留存**：
  - 运行前由 harness 对人工精选的原始资料库计算哈希并以**只读快照**挂载进提案环境，同时允许 Agent 在 grounding 阶段检索公开网页；
  - 提案阶段要求 Agent 定义明确构念（construct）、探索多种实质不同的操作化方案，并将检索到的一手源材料真实保存为任务资产——SilentTrain 实证表明，必须使用**完整源文件/仓库**而非压缩节选替身，才能保留真实的工程复杂度。
- **参考解准入门控与双级求解探针**：
  - 新构造任务在进入求解前先用真实 Verifier 跑提案 Agent 自己写的参考解（得分须 $\ge 0.9$，单轮至多 10 次修复提交），把跑不通的坏环境挡在探针前；
  - 环内同时部署与 Proposer 同级的强探针（`Muse-Spark-1.1`）和弱探针（`Muse-Glimmer-30B`），直接挑战 Proposer 自身能力边界，而无需像 `Autodata` 那样依赖更强 Oracle Solver；环外额外挂载永不写回反馈的 `Nemotron-3.5-Lightning-30B-A3B` 与最终版 `Claude-Opus-5` 检验泛化性。
- **最优已验收检查点棘轮（Autodata Loop）+ 文件系统长期记忆**：
  - 迭代父节点并非简单继承上一轮，而是严格从**迄今通过全部五维质量审查且 Solver 得分最低的检查点**继续演化（例如 Rebuttal 细粒度第 5 轮虽创 47.4 分新低，但因可行性未过被拒，系统自动回退第 3 轮重新分支，最终在第 8 轮拿到 43.5 分且全检通过）；
  - 每轮的冻结快照、Solver 轨迹、答案、判分记录与审查意见全部落盘持久化，Prompt 通过文件路径按需引用历史记忆，避免长周期多轮迭代触发上下文截断。

## 3. 对建造数据集（Builder）的可借鉴经验

- **把人类专家精力集中在“精选 Grounding 语料 + 细粒度规约”而非泛泛指令**：一句话方向几乎不产生额外难度收益；为造题 Agent 挂载经哈希校验的只读一手负面样本/真实缺陷/公开评审语料，并明确任务操作化边界，才是撬动真实高难度的最高性价比杠杆。
- **坚持完整上下文与长程真实载体，拒绝“节选替身题”**：SilentTrain 第 6 轮的破局经验表明，把任务从短平快的节选片段升级为完整源文件、数小时级真实调试流程与行为级验证，就能在不改变考查主题的前提下将难度提升 24–35 个百分点。
- **用“质量硬约束 ∧ 最低分父节点”棘轮 + 磁盘记忆管理多轮造题**：自动造题多轮迭代极易在某轮因质量翻车或分数反弹走偏；坚持只从“已通过全部质量检查的最优历史检查点”派生下一轮，并把快照与轨迹全量落盘，可让迭代稳定收敛而不丢历史教训。
- **为自动造题闭环预留“停滞期人工实例化介入”接口**：当连续多轮难度停滞不前时，往往不是任务主题不够好，而是 Agent 陷入了偷懒的弱实例化惯性（短任务、精简替身、弱检查器）；由人审阅一轮中间产物并注入 2–3 条具体工程规格即可重新打开下降空间。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 1）
- 论文（完整技术报告 *Aligning Autoresearch: Co-Improvement between Agents and Humans*, Section 1）：https://arxiv.org/abs/2610.38882
- 官方博客：https://facebookresearch.github.io/RAM/blogs/autobench/
- 官方仓库：https://github.com/facebookresearch/RAM
- 查阅范围：已核验一手原文（直接核验 `facebookresearch/RAM` 仓库 `projects/autobench/README.md`、官方博客全文与 `arXiv:2610.38882v1` 摘要）。
