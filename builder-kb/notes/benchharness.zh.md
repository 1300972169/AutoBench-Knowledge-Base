---
title: 'BenchHarness: Benchmark Everything Everywhere All at Once'
short_name: BenchHarness
year: 2026
authors: CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)
tags:
- 自动造题闭环
- 任务设计
- 难度与抗饱和
category: 19-auto-benchmark
one_liner: 规划-执行两阶段自动造题框架，能把已饱和旧数据集重铸为高难度多模态基准。
links:
  paper: https://arxiv.org/abs/2606.06462
  code: https://github.com/Shiyun-x/Benchmark-Agent
  blog: https://benchmarkagent.github.io/
---

# BenchHarness: Benchmark Everything Everywhere All at Once

[English](./benchharness.md) | **中文**

> **论文总览**：BenchHarness（`arXiv:2606.06462`，v1 原名 *Benchmark Agent*，2026 年 11 月 v2 正式定名 *BenchHarness* 并引入反馈精炼闭环）聚焦「给定自然语言评测需求与目标题量，如何复用既有标注数据集自动化重铸防饱和多模态基准」这一工程问题。系统采用仿脑–小脑分层多 Agent 架构（**Benchmark Planner** 负责需求拆解、数据源锚定与配额规划，**Benchmark Executor** 负责单样本提案、细案设计、参数化确定性工具合成与质检补货，**Guidance Agent** 负责对比错题与正例生成精炼指令），在 `General-Bench` 数据池上以 **0.2–0.3 分钟/题**（较人工 5–6 分钟/题提速约 **20×**）构造出 **16 套跨模态基准共 3,200 题**。经 BenchHarness 重铸后，原本已饱和在 **80.0%–100.0%** 准确率的旧数据样本，使同批模型得分下降 **5.8–72.7 pp**，模型间区分度扩大 **+2.9 至 +27.3 pp**，且终审通过率达 **76.7%**（显著高于单 Agent 裸调工具的 **18.8%**）。

## 1. 论文 / 工作总览

- **核心问题**：多模态基准面临双重瓶颈——手工从零采集标注耗时高昂（5–6 分钟/题），而大量既有公开标注数据集对现代前沿模型已完全饱和（准确率达 80%–100%）。如何将自然语言评测目标可靠地落地为可复用旧数据、可控加难且高良率的定制基准，是端到端自动造题的关键挑战。
- **分层三段式架构与实测覆盖**：
  - **Benchmark Planner（大脑）**：由 Design、Grounding、Allocation 三个 Agent 组成带上游回退的闭环，将宽泛需求转为已核实可行的数据源蓝图与题量配额；
  - **Benchmark Executor（小脑）**：受生成契约与规则账本约束，对每条原始样本执行「提案 → 设计 → 确定性工具合成 → 初审/修复/终审 + 自动补货」；
  - **Refinement with Feedback（v2 精炼环）**：用反馈模型试跑初版基准，对比已核实的真错题与相近正例，产出子任务级构造指南后从原始样本池重新构题。
  - **主实验规模（v2）**：默认采用 `GPT-6.1-Sol` 骨干与 `General-Bench` 语料池，构建 **16 套基准 × 200 题 = 3,200 题**，覆盖 7 套 Image–Text、5 套 Audio–Text 与 4 套 Image–Audio–Text（如 Visual Answerability、Textual Misdirection、Diagnostic Evidence、Target-Speaker Tracking、Lyric Interference、Scene Misdirection 等）。

### 关键实验结论与局限

- **旧数据重铸破除饱和与拉大区分度（v2 Table 2–3, Fig 5–6）**：
  - **配对降分与扩距**：在 6 套拥有原生准确率的任务上，同一批模型在原始源样本上准确率达 **80.0%–100.0%**，经 BenchHarness 变换重铸后得分下降 **5.8–72.7 pp**，模型对之间的绝对分差扩大 **+2.9 至 +27.3 pp**；
  - **高难度与单调尺缩**：7 套 Image–Text 基准上 9 个开源模型中有 8 个均分低于 65%，且 `Qwen3-VL-8B→32B`、`Qwen3.5-9B→27B` 跨 7 套基准严格单调上升，`GPT-6.1-Sol` vs `GPT-5.6-Sol`、`Gemini-3.8-Flash` vs `3.6-Flash` 清晰分层；9 套含音频基准上 5 个 Omni 模型均分全部低于 65%（最高 `Qwen3.8-Omni-Flash` 62.9%），4 个 Qwen Omni 模型在全部 9 套基准上排名完全一致；
  - **造题产出品质与速度**：16 套基准人工复核达 **99.1%** 证据对应、**99.6%** 任务对齐与 **98.2%** 题目正确率；单题构造耗时 **0.2–0.3 分钟**（对比人工 5–6 分钟提速 ~20×）。
- **构造流水线组件消融（v2 Table 4–5，GPT-6.1-Sol 骨干，3 套跨模态代表基准均值）**：

| 消融设置 | Task Align. | Answer Valid. | Final Review 通过率 (%) | 对造题流水线的核心归因 |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6** | **98.9** | **76.7%** | 规划、锚定、结构化执行与反馈精炼协同，良率与对齐双高 |
| w/o Refinement（0 轮反馈） | 99.6 | 99.5 | 67.7% | 错题对比精炼既拉升难度，也使终审通过率提升 +9.0 pp |
| w/o Grounding（仅裸检索） | 93.8 | 94.6 | 53.2% | 跳过样本抽检与蓝图规划导致终审良率骤降 23.5 pp |
| w/o Design（单任务不拆解） | 83.9 | 93.6 | 41.0% | 复杂需求未拆正交子任务，Scene Misdirection 对齐跌至 68.8 |
| **w/o Executor（单 Agent 调工具）** | **90.1** | **95.4** | **18.8%** | **最大良率瓶颈**：去掉四阶段受控执行后产率暴跌至不足 1/4 |

- **跨骨干普适性**：在 4 种开源/闭源骨干模型上，相比直接生成（Direct Generation），接入 BenchHarness 流程后 Task Alignment 均值从 **78.2 升至 92.1（+13.9）**，Answer Validity 从 **91.2 升至 95.8（+4.6）**，所有骨干均分 $\ge 85.4$，说明造题质量主要由 Harness 编排而非单个最强模型决定。
- **局限与边界**：
  1. **数据源与工具库边界约束**：方法核心是“改造既有标注数据集”，若目标领域缺乏高质量基础语料卡或所需变换超出预置多模态工具集，构造能力将直接受限（Appendix E）；
  2. **仅覆盖静态 QA / 多选题**：尚未延伸至 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.zh.md) 或 [EnvAudit](./envaudit.zh.md) 这类需要长期容器沙箱与多步环境状态交互的任务形态；
  3. **单一反馈模型的潜在过拟合**：精炼阶段仅用 `Qwen3.8-27B` / `Qwen3.8-Omni-Flash` 试跑，若迭代轮数增加需引入外部 Held-Out 模型防止定向过拟合。

## 2. 任务、环境与数据构造机制

- **Benchmark Planner：带强制回退的三 Agent 规划闭环**
  将自然语言目标 $R$ 与总题量编译为可执行构造计划 $\mathcal{B} = \{(s_i, \mathcal{G}_i)\}_{i=1}^N$，其中每个子任务配额组 $\mathcal{G}_i$ 由数据源、蓝图与题量元组 $(d_{i,j}, b_{i,j}, q_{i,j})$ 构成：
  1. **Design Agent（正交子任务拆解）**：先用 `Proposer` 发散候选子任务，再用 `Revise` / `Discard` 删除冗余或模糊项，产出清晰可测的子任务集 $\mathcal{S} = \{s_i\}$；
  2. **Grounding Agent（双通道检索 + 样本抽检 + 蓝图起草）**：先由 `Preference` 描述理想数据源的模态、标注结构与领域，再用 `Search` 通过 **BM25 + TF-IDF 余弦相似度**双通道检索本地 Dataset Card 库；接着调用 `Assess` **实际抽取代表性原始样本**核验可行性疑问；最后用 `Plan` 结合素材特性与 Executor 工具规格撰写数据集级蓝图 $b_{i,j}$（v1 还配套对齐度、鲁棒性与信号保留度三维 Score-and-Filter 剪枝）。硬性回退约束规定：每个 $s_i \in \mathcal{S}$ 必须至少锚定一个已验收的 $(d_{i,j}, b_{i,j})$，否则退回 Design Agent 修订规格；
  3. **Allocation Agent（全局配额求解）**：经 `Allocation → Diagnose → Adjustment` 循环排查容量瓶颈与配额冲突；若池容量不足则回退上游重设计或重锚定。
- **Benchmark Executor：四阶段受控样本合成 + 参数化非 LLM 工具库**
  对每条已分配样本严格按蓝图 $b_{i,j}$ 与代码级契约（`generation_contracts.py`、`rule_ledger.py`、`argument_repair.py`）执行，所有中间产物按子阶段落盘缓存以支持断点续跑：
  1. **Proposal（多方案探索 + 定向取证）**：对单条原始样本提出 2–3 种改造方向，按需触发定向 Web Search 补全外部实证事实（如犬种历史牧羊角色、画作流派关联史实）；
  2. **Design（样本级细案）**：明确输入素材、题干、答案依据、目标能力依赖路径，以及选择题中正确答案与强干扰项的区分逻辑；
  3. **Generation（非 LLM 确定性多模态变换）**：调用共享参数化工具库合成真实多模态素材并保留佐证文件：
     - *音频工具*：可控音色/语速/音量的 TTS、多轨语音拼接与重叠混音（speech segment mixing）、低/中/高三档环境噪声注入、带英文人声伴奏的背景音乐混音（JamendoLyrics）、STT；
     - *视觉与程序工具*：1–5 级图像退化（空间模糊、光度畸变、压缩伪影、遮挡、噪声），以及文件转码、元数据编辑、结构化字段修补等确定性程序变换；
  4. **Quality Review & 自动补货**：过 `Initial Review → 单次定点 Repair → 独立 Final Review` 后决定收录；若通过数未达配额 $q_{i,j}$，自动从未使用的原始样本池续抽补货直至凑满目标题量。
- **Refinement with Feedback：错题/正例对照驱动的二次构造（v2 新增）**
  在初版基准 $\mathcal{E}^{(0)}$ 上运行反馈模型（图文用 `Qwen3.8-27B`，含音频用 `Qwen3.8-Omni-Flash`），启动 0–2 轮 **Guidance Agent**：先筛选答对控制组并核实答错题本身的参考答案与证据无误，再将**有效错题与结构相近的答对题配对对比**，提炼引发模型失误的具体交互线索，撰写出子任务级构造指南 $g_i^{(t)}$（证据不足则输出 `insufficient_evidence` 与空指南），最后交由 Executor 从原始样本池按 $g_i^{(t)}$ 重新造题并重走全量质检生成 $\mathcal{E}^{(t)}$。

## 3. 对建造数据集（Builder）的可借鉴经验

- **先拆子任务再抽检真样本，无数据支撑立刻回退需求**：面对宽泛造题需求，必须经由「Design 拆解 → Dataset Card 检索 → 真实样本 `Assess` 抽检 → Blueprint 起草」并强制保留回退链路；跳过 `Assess` 与蓝图规划直接裸检索（`w/o Grounding`）会让终审良率直接掉 23.5 pp。
- **结构化 Executor 状态机是造题良率的生命线**：将单样本构造强制拆为「2–3 方案 Proposal + 外网取证 → 显式干扰项 Design → 参数化工具合成 → 初审/单次修复/终审 + 自动补货」，把终审通过率从单 Agent 的 **18.8%** 推高至 **76.7%**；同时配合子阶段磁盘缓存与显式规则账本（`generation_contracts.py`、`rule_ledger.py`），确保大规模造题可断点复现、可定位参数错误。
- **用确定性多模态变换重铸已饱和老数据，低成本打破天花板**：不必执着于从零采集全新素材；借助可控的重叠说话人混音、带歌词伴奏干扰、1–5 级图像退化与跨模态误导等确定性工具，即可把准确率 80%–100% 的旧标注数据重铸为压低 5.8–72.7 pp、拉大区分度且保持单调尺缩的高价值新题。
- **用“已验真错题 vs 相近正例”对照而非盲目加难驱动迭代**：精炼造题指导前必须先确认错题本身无标答瑕疵，再对比正反例提炼可复现的机制级构造方法，证据不足宁返回空指南也不硬造低质规则。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 7）
- 论文（v1: 2026-06-04；v2 重大更新版: 2026-11-25）：https://arxiv.org/abs/2606.06462
- 官方仓库：https://github.com/Shiyun-x/Benchmark-Agent
- 项目主页：https://benchmarkagent.github.io/
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2606.06462v2` 与 `v1` HTML，并核验 GitHub `Shiyun-x/Benchmark-Agent` 仓库 README 及核心模块源码结构）。
