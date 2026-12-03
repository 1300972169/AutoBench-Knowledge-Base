---
object_type: SourceCard
id: src-autobenchmark-meta-ram
title: "AutoBenchmark: benchmark creation & the role of humans (Meta RAM)"
short_name: "AutoBenchmark (Meta RAM)"
year: 2026
authors_or_org: "Meta RAM (Seungone Kim, Chuanyang Jin, Tianjian Li, Chenxi Whitehouse, Jason Weston, Weizhe Yuan, Ilia Kulikov, Swarnadeep Saha, Jack Lanchantin et al.)"
source_type: auto-benchmark
domains:
  - auto-research
  - long-horizon
  - general
raw_categories:
  - "19-Auto-Benchmark-相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 5
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2610.38882"
  code: "https://github.com/facebookresearch/RAM"
  blog: "https://facebookresearch.github.io/RAM/blogs/autobench/"
  dataset: ""
  social: ""
one_liner: "Meta RAM 提出面向长程 Autoresearch Agent 的 Harbor 化自动造题闭环（Propose→Solve→5维Review），实证纯自主造题接近饱和（Opus-5 达 98.0），唯有提供具体 Grounding 材料与实例化指导才能将难度拉低 28–46.5 分并跨 Held-Out 模型泛化。"
status: active
ingested_at: "2026-12-03"
---

# AutoBenchmark: benchmark creation & the role of humans (Meta RAM)

> **Agent 速览**：Meta RAM 将「由 Autoresearch Agent 为 Autoresearch Agent 自动构造 Harbor 评测基准」形式化为「提案 → 求解探针 → 五维基准质量审查」迭代棘轮闭环，并系统消融人类反馈的粒度与介入时机。核心实证发现：无人类指导时 Agent 自主造题极易饱和（Claude Opus-5 得 98.0）且隐含泄漏/伪锚定缺陷；仅一句话粗粒度意图几乎无效，但「细粒度 Spec + 精选只读 Grounding 语料」可将 6 组 benchmark–solver 得分压低 28–46.5 分且迁移至未入环的外部模型；环路停滞时注入实例化级执行指导可重启难度下降。对 AutoBench 而言，它是「人机协同分工边界 + 双信号棘轮（Solver 难度 + Judge 有效性）+ 外部 Held-Out 防过拟合」的直接范式蓝本。

## 1. 基本信息与来源溯源

| 字段 | 内容 |
| :--- | :--- |
| **完整标题** | AutoBenchmark: benchmark creation & the role of humans（完整技术报告：*Aligning Autoresearch: Co-Improvement between Agents and Humans*, Section 1） |
| **团队 / 作者** | Meta RAM — Seungone Kim, Chuanyang Jin, Tianjian Li, Chenxi Whitehouse, Jason Weston, Weizhe Yuan, Ilia Kulikov, Swarnadeep Saha, Jack Lanchantin 等 |
| **发布时间** | 2026 年 10 月（`arXiv:2610.38882v1`, 2026-10-28） |
| **来源类型** | `auto-benchmark` / `auto-research` |
| **证据等级** | `verified-primary`（直接核验 `facebookresearch/RAM` 仓库 `projects/autobench/README.md`、官方博客与 `arXiv:2610.38882` 摘要） |
| **主要链接** | [Blog](https://facebookresearch.github.io/RAM/blogs/autobench/) · [Paper](https://arxiv.org/abs/2610.38882) · [Code](https://github.com/facebookresearch/RAM) |
| **原始调研溯源** | [19-Auto-Benchmark-相关工作.md](../../Benchmark-Collection/19-Auto-Benchmark-相关工作.md) |

---

## 2. 核心架构与方法论（How It Works）

AutoBenchmark 要求研究型 Agent 端到端产出 **Harbor 兼容评测包**（容器环境、任务指令、Solver 可见证据、参考解 `reference solution`、机器可检判分标准），并在 10 轮迭代预算内依靠双路反馈持续演化。

### 2.1 三阶段迭代闭环
1. **Stage 1 · Benchmark Proposal（基准提案）**
   - 输入任务规约（Task Spec，含通用规则与可选人类方向）及可选的只读哈希快照 Grounding 语料库（运行前由 harness 对原始资料做哈希与只读挂载，同时允许 Agent 在 grounding 阶段检索公开网页）。
   - Agent 自主定义构念（construct）、设计多种实质不同的操作化方案、检索并保存一手源材料、实例化为可运行任务包并给出证明可解性的参考解。
   - **准入门控（Admission Gate）**：任何 Solver 运行之前，harness 先用**真实 Verifier** 执行提案 Agent 自己编写的参考解；仅当参考解得分 $\ge 0.9$ 时准予进入求解阶段，否则退回修复（单轮最多 10 次提交尝试）。
2. **Stage 2 · Benchmark Solving（求解探针）**
   - 统一执行契约：每题 4 CPU、16 GiB 内存、24 小时 Agent 预算，并在**独立 Verifier 容器**中判分。
   - 环内 Solver（包含与 Proposer 同级的强模型 `Muse-Spark-1.1` 及弱模型 `Muse-Glimmer-30B`）各自尝试每道题，输出完整轨迹、最终答案与得分（0–100，**越低表示越难/越优**）。与 `Autodata` 不同，本框架不假设存在更强 Oracle Solver 认证正确性，而是直接挑战 Proposer 自身。
3. **Stage 3 · Benchmark Review（五维基准审查）**
   - 仅压低 Solver 得分存在平凡退化作弊（把题造坏、给出不可满足需求、写错判分器或伪造资料）。因此引入**作用于 Proposer 而非 Solver 的五维 LLM 审查器**：
     - `construct validity`（构念效度）
     - `correctness`（正确性）
     - `feasibility`（可行性）
     - `usefulness`（实用价值）
     - `overall verdict`（综合裁决）
   - 任意维度未通过即判定该轮不具备继承资格。

### 2.2 棘轮继承与防针对性作弊设计
- **最优已验收检查点棘轮（Autodata Loop）**：每轮迭代并非从上一轮延续，而是从**迄今通过全部五维审查且 Solver 得分最低的检查点**出发（若某轮被 Judge 拒收，或 Solver 分数反弹升高，则不成为父节点）。
- **文件系统长期记忆（File-System Memory）**：冻结快照、Solver 轨迹、答案、Rubric 评判与审查裁决全部落盘，Prompt 通过路径引用不断增长的历史记录。
- **外部 Held-Out Solver 防对抗过拟合**：防止 Proposer 仅针对环内 Solver 制造「模型特定对抗题」，每轮额外在环外运行低成本外部 Solver（`NVIDIA-Nemotron-3.5-Lightning-30B-A3B`），并在最终选定的最优检查点运行高成本前沿模型（`Claude-Opus-5`）；**外部 Solver 结果永不写回 Proposer 反馈**。

### 2.3 人类反馈的四级实验设计
围绕「测什么（what to measure）」与「怎么测（how to measure）」及介入阶段，设置四档控制实验：
1. **(i) No feedback**：完全自主，仅提供通用规则，由 Agent 自行选定科学领域、构念与实现。
2. **(ii) Coarse-grained proposal feedback**：提案前仅给一句话目标意图（定 what，不管 how）。
3. **(iii) Fine-grained proposal feedback**：提案前提供详细任务规约 + 人工精选的 Grounding 原始语料清单（定 what + 大部分 how）。
4. **(iv) Fine-grained proposal + execution feedback**：在 (iii) 基础上，迭代中由人类审查某轮产出并给出下一步具体实例化指令。

---

## 3. 关键实验设置与实证结论（Verified Empirical Results）

### 3.1 三个自动构建的 Autoresearch Benchmark（每套 10 题 × 10 轮迭代）
1. **Graveyard Bench（构思/Ideation）**：测试 AI 是否能避免提出科学史上已被证伪或放弃的死胡同方向。Grounding 来源：Herrera-Perez et al. (2019) 临床医学反转集、ClinicalTrials.gov / AACT 阴性试验、Psychology Reproducibility Project。
2. **SilentTrain Bench（实验调试/Experimentation）**：测试 AI 定位并修复「不抛异常、能跑通但静默拉低训练指标」的静默缺陷。Grounding 来源：TrainCheck 静默错误库 + PyTorch/TF/HF/DeepSpeed/nanoGPT/vLLM 等主流及独立代码库 commit 历史 + GH Archive + Imagenette。
3. **Rebuttal Bench（同行评审/Assessment）**：判断论文 Rebuttal 的逐条声明是否真正解决了审稿人指出的弱点。Grounding 来源：DISAPERE、PRRCA、ICLR 2024 OpenReview 公开评审、Nature Communications 与 eLife 透明评审记录。

### 3.2 核心量化结果（得分 0–100，越低越难/越好）

| 基准与人类反馈设置 | Muse-Spark-1.1 (环内↓) | Muse-Glimmer-30B (环内↓) | Nemotron-3.5-30B (环外↓) | Claude-Opus-5 (环外最优检查点↓) |
| :--- | :---: | :---: | :---: | :---: |
| **No feedback**（完全自主选域） | 90.0 | 84.0 | 80.0 | 98.0 |
| **Rebuttal Bench · Coarse-grained** | 84.4 | 83.7 | 81.0 | 83.1 |
| **Rebuttal Bench · Fine-grained** | **43.5** | **51.2** | **39.1** | **65.9** |
| **Graveyard Bench · Coarse-grained** | 较无反馈降 ≤13.8 | — | 75.4 | 90.7 |
| **Graveyard Bench · Fine-grained** | 较粗/无反馈大降 | — | **52.0** | **84.4** |
| **SilentTrain Bench · Fine-grained（无执行干预）** | 88.1 | 85.6 | 83.8 | — |
| **SilentTrain Bench · + Iter 6 执行阶段人工指导** | **64.2** | **54.2** | **48.8** | — |

### 3.3 关键实证洞察
- **纯自主造题高度饱和且低质**：无反馈模式下不仅分数饱和（Opus-5 达 98.0），且前 3 轮 Muse-Spark 全获 100.0 分但第 1 轮五维全挂、第 3 轮挂两维，直到第 4 轮才首次过检。
- **粗粒度人类意图收效甚微，细粒度 Grounding 才是杠杆点**：在 Rebuttal Bench 上，一句话指导几乎打平无反馈（Glimmer 83.7 vs 84.0；Nemotron 81.0 vs 80.0）；而提供详细 Spec + 精选 Grounding 语料在全部 6 组 benchmark–solver 对上将分数压低 **28–46.5 分**，且难度稳定迁移至两个从未入环的外部模型。
- **执行阶段「纯实例化」指导可打破环路停滞**：SilentTrain Bench 前 5 轮停滞在 >92 分；第 6 轮分叉注入 3 条纯工程实现指导（① 设为数小时长任务；② 用完整 Grounding 源文件而非节选替身；③ 用针对原 Bug 行为的行为测试而非弱确定性检查器），在不改测什么的前提下将 3 模型得分拉低 23.9–35.0 分。
- **五维审查器能捕获分数完全看不见的隐蔽缺陷（Fig 4）**：
  1. **答案泄漏到 Solver 可读文件**：表现为满分天花板，仅凭分数无法与「题目太简单」区分；
  2. **构念过浅或直接复刻教科书已知 Bug**；
  3. **虚假 Grounding**：声称引用某文献/来源但实际未检索或未保留进任务资产。
  - 实例：Rebuttal Bench 细粒度第 5 轮虽创当时最低分（47.4），但因未通过 `feasibility` 被拒收，系统回退继承第 3 轮检查点，最终在第 8 轮以 43.5 分且五维全过胜出。

---

## 4. 对 AutoBench 双知识库的可迁移启示

### 4.1 Judge KB（评价、核验与校准）
- **`question`（任务真实性与构念效度）**：必须把「构念效度（construct validity）」「实用性（usefulness）」与「真实 Grounding 保留核验（防引用空壳/幻觉溯源）」纳入 Judge 必检项，杜绝模型复刻记忆中的玩具题。
- **`solvability`（可解性前置门控）**：强制执行 **Reference Solution Admission Gate**——在任何基线模型探针前，必须用真实隔离 Verifier 跑通参考解且得分 $\ge 0.9$，将不可解/坏环境拦截在昂贵求解之前。
- **`rule-based-quality`（防泄漏与防退化）**：明确分离「难度信号（低分）」与「合法性信号（五维全过）」；专门扫描 Solver 可读资产中的答案泄漏，以及检查行为测试是否真正复现原始 Bug 而非弱表面规则匹配。

### 4.2 Builder KB（造题、环境与数据合成）
- **`task-framing` & `ground-truth`（只读哈希 Grounding 语料池）**：给 Builder 提供经人类或上游筛选的**高质量真实负面/缺陷/评审一手源材料**并进行只读哈希挂载，远比抽象提示词更能拉升基准含金量；使用完整源仓库/源文件而非简写节选替身。
- **`env-runtime`（Harbor 标准化 + Verifier 容器隔离）**：固定资源配额（CPU/RAM/超时）与独立 Verifier 容器，确保跨迭代难度分数可比且防评测环境污染。
- **`difficulty-scaling` & `probe-filtering`（环内探针 + 环外 Held-Out 审计）**：在 Builder 循环内同时使用同级强模型与弱模型探针，并**永远保留不参与反馈的 Held-Out 外部模型**定期抽检，防止 Builder 针对环内模型过拟合出虚假高难度。

### 4.3 Auto-Research 闭环与演化机制
- **双信号棘轮（Best-Accepted Checkpoint Ratchet）**：演化父节点选择必须满足「质量门控硬约束 ∧ 目标难度最优」，并采用文件系统持久记忆（落盘轨迹/判定/快照）避免上下文截断丢失历史教训。
- **人机协同的清晰分工**：当前模型已能端到端跑通工程化构造循环，但**「定义什么问题有科学/业务价值并选定高价值 Grounding 语料」以及「停滞期的实例化破局诊断」**仍是人类专家（或需要沉淀为高权重 KB 先验）的不可替代瓶颈。

---

## 5. 局限性、失败模式与边界条件

1. **规模与成本限制**：实验每套基准仅含 10 道长程任务（单题 24h 预算上限，10 轮迭代），虽适合长程研究任务验证，但统计方差较大，且全环路运行成本高昂。
2. **同源模型自审风险**：实验中 Proposer、Answer Judge 与五维 Benchmark Quality Judge 均采用 `Muse-Spark-1.1`，存在同源盲区（如对共享知识偏置或细致工程漏洞的漏检，对比 [EnvAudit](./envaudit.md) 揭示的 LLM Judge 漏检率）。
3. **无训练 Proposer**：本工作仅评估推理期循环能力而未对 Proposer 做 RL 训练，作者指出扩大 Proposer–Solver 能力差与元优化 Agentic Harness 仍是未解难题。
4. **“什么是好问题”尚未可委托**：完全无人类指导时仍收敛到饱和基准（>80 分），说明仅靠「压低 Solver 分数 + 通用五维 LLM 审查」不足以自发涌现高价值科学品味。

---

## 6. 关联知识图谱与检索线索

- **本批核心方法横向关联**：
  - 质量审查端互补：[EvalOpt](./evalopt.md)（解决 AutoBenchmark 中五维 LLM 审查器本身如何对齐人类偏好、避免同源偏置的问题）与 [EnvAudit](./envaudit.md)（以可执行 Docker 攻击和变异测试补足 LLM Judge 对 Verifier 漏洞的漏检）。
  - 造题范式对照：[BenchHarness](./benchharness.md)（面向多模态数据重包装的 Planner–Executor 自动化定制，无需 24h 长程容器）与 [大bench时代生存指南](./terminal-bench-trajectory-guide.md)（由个人真实失败轨迹自下而上切题，与 AutoBenchmark 由精选 Grounding 语料驱动形成互补）。
- **其他跨库关联 ID**：`src-envopt`（闭环环境合成与行为探针）、`src-scientific-taste`（科学品味建模）、`src-autoautoresearch`、`src-recursive-automated-ai-research`。
- **检索关键词**：`AutoBenchmark`, `Meta RAM`, `Harbor`, `grounding material`, `five-dimension benchmark review`, `held-out solver`, `human-in-the-loop`, `Graveyard Bench`, `SilentTrain Bench`, `Rebuttal Bench`。
