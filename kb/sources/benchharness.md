---
object_type: SourceCard
id: src-benchharness
title: "BenchHarness: Benchmark Everything Everywhere All at Once"
short_name: "BenchHarness"
year: 2026
authors_or_org: "CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)"
source_type: auto-benchmark
domains:
  - multimodal
  - general
raw_categories:
  - "19-Auto-Benchmark-相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - rubric
  - solvability
builder_stages:
  - task-framing
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 4
verification_paradigm: llm-judge
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2606.06462"
  code: "https://github.com/Shiyun-x/Benchmark-Agent"
  blog: "https://benchmarkagent.github.io/"
  dataset: ""
  social: ""
one_liner: "CUHK MMLab 提出「大脑规划器（Design/Grounding/Allocation）+ 小脑执行器（Proposal→Design→Generation→Repair/Review）+ 模型反馈 Guidance 精炼」的多模态端到端自动化基准定制框架，将已饱和的公开标注数据集（80–100% 准确率）重铸为 16 套高难度基准（压低模型分 5.8–72.7 pp、拉大区分度 +2.9–27.3 pp），人工核验正确率达 98.2%。"
status: active
ingested_at: "2026-12-03"
---

# BenchHarness: Benchmark Everything Everywhere All at Once

> **Agent 速览**：BenchHarness（`arXiv:2606.06462`，v1 名为 *Benchmark Agent*，2026-11-25 更新的 v2 正式定名 *BenchHarness* 并新增反馈精炼闭环）面向「给定自然语言评测需求 + 目标题量，如何复用既有标注数据集自动化定制多模态防饱和 Benchmark」这一核心工程问题，提出了仿脑–小脑分层架构：**Benchmark Planner（设计–锚定–配额三 Agent 闭环）+ Benchmark Executor（单样本提案–设计–工具合成–初审修复–终审闭环）+ Refinement with Feedback（Guidance Agent 对比错题与正例生成下一轮构造指导）**。在 16 套多模态基准（3,200 题，覆盖图–文、音–文、图–音–文）上，人工审查达到 99.1% 证据对应、99.6% 任务对齐与 98.2% 题目正确率；更关键的是，它能把原始准确率已饱和在 80–100% 的旧数据样本重铸为新题，使同批模型得分下降 **5.8–72.7 pp** 且模型间区分度扩大 **+2.9 至 +27.3 pp**。这是 AutoBench `Builder KB` 中「多 Agent 需求拆解、Dataset Card 检索锚定、确定性工具变换与失败对比精炼」的教科书级系统设计。

## 1. 基本信息与来源溯源

| 字段 | 内容 |
| :--- | :--- |
| **完整标题** | Benchmark Everything Everywhere All at Once（系统名：BenchHarness；v1 原名 Benchmark Agent） |
| **作者 / 机构** | Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue（CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei） |
| **发布时间** | 2026 年 6 月（v1: 2026-06-04；v2 重大更新版: 2026-11-25，`arXiv:2606.06462v2`） |
| **来源类型** | `auto-benchmark`（多模态端到端自动化造题 Harness） |
| **证据等级** | `verified-primary`（直接全文精读 `arXiv:2606.06462v2` 与 `v1` HTML，并核验 GitHub `Shiyun-x/Benchmark-Agent` README 及源码目录结构） |
| **主要链接** | [Paper](https://arxiv.org/abs/2606.06462) · [Code](https://github.com/Shiyun-x/Benchmark-Agent) · [Project Page](https://benchmarkagent.github.io/) |
| **原始调研溯源** | [19-Auto-Benchmark-相关工作.md](../../Benchmark-Collection/19-Auto-Benchmark-相关工作.md) |

---

## 2. 核心架构与方法论（How It Works）

BenchHarness 采用**大脑（Benchmark Planner）–小脑（Benchmark Executor）分层多 Agent 架构**，并共享一套参数化多模态工具库与可断点续跑的磁盘缓存目录。

### 2.1 Benchmark Planner（高层规格与数据锚定）
将自然语言评测目标 $R$ 与目标题量转化为可执行构造计划 $\mathcal{B} = \{(s_i, \mathcal{G}_i)\}_{i=1}^N$，其中 $\mathcal{G}_i$ 由配额元组 $(d_{i,j}, b_{i,j}, q_{i,j})$ 构成：
1. **Design Agent（需求拆解）**：调用 `Proposer` 头脑风暴候选子任务，并用 `Revise` / `Discard` 剔除冗余或评测价值模糊的子任务，形成清晰可测的子任务集 $\mathcal{S} = \{s_i\}$。
2. **Grounding Agent（数据集检索、抽样验证与蓝图规划）**：
   - **Dataset Search**：先由 `Preference` 工具刻画理想数据源的模态、标注结构与领域，再用 `Search` 检索本地 Dataset Card 库（底层结合 BM25 + TF-IDF 余弦相似度双通道检索原生任务描述与素材元数据）；
   - **Material Assessment**：调用 `Assess` 实际抽检代表性原始样本以回答具体可行性疑问；
   - **Blueprint Development**：调用 `Plan` 结合素材特征与 Executor 工具说明撰写数据集级蓝图 $b_{i,j}$（v1 中还包含对齐度、鲁棒性与信号保留度三维 Score-and-Filter 剪枝）。
   - **闭环回退硬约束**：必须满足 $\forall s_i \in \mathcal{S}$ 均存在至少一个已验收的 $(d_{i,j}, b_{i,j})$；任一子任务无法锚定时退回 Design Agent 修订规格。
3. **Allocation Agent（全局配额求解）**：通过 `Allocation` → `Diagnose`（识别容量瓶颈或配额冲突）→ `Adjustment` 闭环分配各子任务与数据源的样本配额 $q_{i,j}$；仍无法满足时回退上游重设计/重锚定。

### 2.2 Benchmark Executor（受控样本构造与质检补货）
对每个已分配的原始样本执行 4 阶段流水线，同时严格受蓝图 $b_{i,j}$ 与任务契约约束（见源码 `generation_contracts.py`、`rule_ledger.py`、`argument_repair.py`）：
1. **Proposal（多方案提案）**：针对单条原始样本探索 2–3 种改造方向，可触发定向 Web Search 补充外部实证知识（如狗品种历史牧羊角色、画作流派关联史实）。
2. **Design（样本级细案）**：明确输入素材、题干、答案依据、目标能力依赖路径，以及选择题中「正确答案与强干扰项的区分逻辑」。
3. **Generation（确定性工具合成）**：调用共享非 LLM 参数化工具库生成真实多模态输入并留存佐证材料：
   - **音频工具**：多音色/语速/音量可控 TTS、多轨语音拼接与重叠混音（speech segment mixing）、低/中/高三档环境噪声注入、带英文人声伴奏的背景音乐混音（JamendoLyrics）、STT；
   - **视觉与程序工具**：1–5 级图像退化（空间模糊、光度畸变、压缩伪影、遮挡、噪声）以及文件转码、元数据编辑、结构化字段修补等确定性变换器。
4. **Quality Review & Quota Replenishment（初审 → 单次修复 → 独立终审 + 补货）**：
   - `Initial Review` 审查任务对齐、答案有效性与格式合规；有问题则送 `Repair` 单次定点修复；最终由独立 `Final Review` 决定收录与否。
   - 若通过率不足目标题量，自动从未用原始样本池中补充多轮抽取直至达标。

### 2.3 Refinement with Feedback（v2 新增：模型错题对比精炼闭环）
在初始基准 $\mathcal{E}^{(0)}$ 构建完成后，利用目标反馈模型（图–文用 `Qwen3.8-27B`，含音频用 `Qwen3.8-Omni-Flash`）试跑，启动 **Guidance Agent**（0–2 轮）：
1. **Response Analysis（四阶段严谨归因）**：筛选正确对照组（controls）→ 先核验模型答错题的参考答案与证据本身是否无误（防把烂题当难题）→ **将确认有效的错题与结构相近的答对题做对照**，提炼真正导致模型失误的线索或交互机制；
2. **Guidance Development & Review**：撰写并审查子任务级构造指南 $g_i^{(t)}$（若无充分有效错题证据则显式输出 `insufficient_evidence` 与空指导）；
3. **重新构造与复测**：Executor 基于 $g_i^{(t)}$ 从原始样本池重新构题并再次走完整质检流程，生成强化版 $\mathcal{E}^{(t)}$。

---

## 3. 关键实验设置与实证结论（Verified Empirical Results）

**主实验配置（v2）**：以 `GPT-6.1-Sol` 为默认构造骨干、`General-Bench` 为默认数据集池，构建 **16 套定制基准 × 200 题 = 3,200 题**（7 套 Image–Text、5 套 Audio–Text、4 套 Image–Audio–Text；如 Visual Answerability、Textual Misdirection、Diagnostic Evidence、Target-Speaker Tracking、Lyric Interference、Scene Misdirection 等）。

### 3.1 基准质量评估（v2 Table 1：16 基准汇总）
- **人工独立双盲审查**（每套抽 50 题由 2 名审稿人独立判 Pass/Fail，采用严格并集规则「任一人判 Fail 即 Fail」；并对全部 200 题在 GPT-6.1-Sol 辅助下由人类做最终正确性裁决）：
  - **Evidence Correspondence（证据对应）**：均值 **99.1%**（9/16 基准达 100.0%）；
  - **Task Alignment（任务对齐）**：均值 **99.6%**（7/16 基准达 100.0%）；
  - **Item Correctness（题目与标准答案正确率）**：均值 **98.2%**（范围 96.0%–100.0%）。
- **双模型 LLM-as-Judge**（`GPT-6.1-Sol` + `Seed-2.1-Turbo` 等权平均，1–5 分映射至 100 分制）：Format Quality、Evidence Correspondence、Task Alignment、Answer Validity 四维均值介于 **98.3–99.9**，且在低分/失败样本上与人类审查呈现高度一致性（Fig 4）。
- **效率对比（v1 Table 5）**：人工造题 5–6 min/题 vs 系统自动构造 **0.2–0.3 min/题**（~20× 提速）。

### 3.2 破除饱和与模型区分度（v2 Table 2, Table 3, Fig 5 & Fig 6）
- **旧数据重铸打破饱和（6 套有原生准确率任务的配对对比）**：同一批模型在原始源样本上准确率已高达 **80.0%–100.0%**，经 BenchHarness 重构为新题后得分下降 **5.8–72.7 pp**，模型对之间的绝对分数差距扩大 **+2.9 至 +27.3 pp**。
- **高难度与单调尺缩一致性**：
  - 7 套 Image–Text 基准上，9 个开源模型中有 8 个均分低于 65%（如 Qwen3-VL-8B→32B、Qwen3.5-9B→27B 均呈现跨 7 套基准的严格单调尺缩；闭源强模型 GPT-6.1-Sol vs GPT-5.6-Sol、Gemini-3.8-Flash vs 3.6-Flash 亦清晰拉开差距）；
  - 9 套含音频基准上，5 个 Omni 模型均分全部低于 65%（最高 `Qwen3.8-Omni-Flash` 62.9%，4 个 Qwen Omni 模型在全部 9 套基准上排名完全一致）。

### 3.3 骨干模型对比与组件消融（v2 Table 4 & Table 5，3 套跨模态代表基准）

| 消融设置（GPT-6.1-Sol 骨干，3 套基准均值） | Task Align. | Answer Valid. | Final Review 通过率 (%) | 核心归因 |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6** | **98.9** | **76.7%** | 全流程协同最高产率与最高对齐 |
| w/o Refinement（0 轮模型反馈） | 99.6 | 99.5 | 67.7% | 精炼不仅调难，也通过对比诊断提升终审通过率（+9.0 pp） |
| w/o Grounding（仅 BM25/TF-IDF 裸检索） | 93.8 | 94.6 | 53.2% | 去掉样本抽检与蓝图规划后通过率骤降 23.5 pp |
| w/o Design（单任务不拆解） | 83.9 | 93.6 | 41.0% | 复杂需求不拆子任务导致 Scene Misdirection 对齐跌至 68.8 |
| **w/o Executor（换轻量单 Agent 调工具）** | **90.1** | **95.4** | **18.8%** | **最关键瓶颈**：去掉「提案→设计→生成→修复」结构化流程后产率暴跌至不足 1/4 |

- **跨骨干对比（Direct Generation → BenchHarness，4 种开源/闭源骨干均值）**：Task Alignment 从 **78.2 → 92.1**（+13.9），Answer Validity 从 **91.2 → 95.8**（+4.6），所有骨干均分 $\ge 85.4$，证明是 Harness 流程而非单一模型决定了造题质量。

---

## 4. 对 AutoBench 双知识库的可迁移启示

### 4.1 Judge KB（评价、核验与校准）
- **`question` & `rubric`（细粒度正交错误归因原则）**：
  - 吸收 BenchHarness（含 v1 Appendix A.2 与 v2 Appendix D）的**严格错误归因纪律**：① 题目语干自洽但未被所给证据支持 → 扣 **证据对应（CQC / Evidence Corr.）** 而非答案一致性（QAC）；② 有效且有证据但可走捷径/太简单 → 保留高格式与高对应分，专扣 **目标信号依赖（TSD）与技能挑战度（SSC）**；③ **由残缺/歧义/破损证据导致的“难”绝不计入有效难度，必须倒扣 CQC/Correctness**！
  - 采用「双审稿人并集严判（任一 Fail 即 Fail）」与「人类 + 双异构 LLM Judge 交叉核对低分尾部」提升评判可信度。
- **`solvability`（多选题排他性硬检查）**：明确规定多选题正确性 = 题干可解 ∧ 标答满足条件 ∧ **不存在第二个也满足条件的竞争选项**（v2 Appendix D.1）。

### 4.2 Builder KB（造题、环境与数据合成）
- **`task-framing`（Design–Grounding–Allocation 闭环回退）**：面对宽泛自然语言需求 $Q$，先拆正交可测子任务、再拿真实 Dataset Card 做**样本级可行性抽检（Assess）与蓝图起草（Plan）**，若某子任务在 $D_{\text{raw}}$ 中无数据支撑则立即回退修订需求，彻底杜绝“空中楼阁式造题”。
- **`ground-truth`（结构化 Executor 流水线是良率生命线）**：消融证实 `w/o Executor` 会让 Final Review 通过率从 **76.7% 暴跌至 18.8%**！AutoBench Builder 绝不能把数据源和工具一股脑丢给单轮自由 Agent，必须强制拆成「2–3 备选 Proposal + 外部检索取证 → 显式 Design（含干扰项区分依据）→ 参数化工具 Generation → Initial Review → Repair → 独立 Final Review」六步受控状态机，并配未使用样本自动补货机制。
- **`difficulty-scaling`（旧标注数据重铸 + 错题/正例对比精炼）**：
  - 无需从零采集昂贵数据，利用参数化多模态干扰/退化/误导工具（重叠说话人、歌词干扰、跨模态误导评论、图像可控退化、隐式线索外链推理）即可把已饱和数据集（80–100%）改造成低分高区分度新题；
  - `Guidance Agent` 在精炼难度前**必须先核验错题本身标答无误**，再将「已核实错题」与「相近答对控制组」对比提炼机理指导（无充分证据则宁缺毋滥返回空指导），完美防止把噪声错题放大成废题。

### 4.3 Auto-Research 闭环与演化机制
- **可恢复缓存 + 契约化规则账本（Rule Ledger）**：仓库工程实现将中间产物按子阶段落盘缓存，并显式维护生成契约与参数修复模块（`generation_contracts.py`、`rule_ledger.py`、`argument_repair.py`），使长程造题与跨轮精炼可断点复现、可审计归因。

---

## 5. 局限性、失败模式与边界条件

1. **高度依赖已有标注数据源池与工具库覆盖度**：BenchHarness 的核心范式是“复用并变换既有标注数据集（如 General-Bench）”；若目标域无高质量基础语料卡片，或所需变换超出预置工具集，系统能力会直接受限（Appendix E）。
2. **题型以静态多选题/QA 为主，非交互式代码/容器沙箱**：相较 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) 与 [EnvAudit](./envaudit.md) 的 Harbor 长期执行容器环境，BenchHarness 产出的仍是静态多模态 QA/单选评估项，尚未覆盖多步工具交互与动态环境状态校验。
3. **音频质检存在模态退化**：LLM-as-Judge 与 Guidance Agent 在审查音频题时读的是**转写文本 + 音频合成参数**而非原生波形（仅待测模型接收真实音频），可能漏检声学合成失真或人声被背景音过度掩蔽导致的不可听问题。
4. **单反馈模型精炼的潜在过拟合风险**：Refinement 阶段仅依赖单一 Qwen3.8 模型反馈，尽管跨模型评测显示了良好泛化，但若轮数增多，仍需类似 [AutoBenchmark](./autobenchmark-meta-ram.md) 的外部 Held-Out 审计防定向过拟合；此外作者亦承认轻量人类终审仍有价值。

---

## 6. 关联知识图谱与检索线索

- **本批核心方法横向关联**：
  - 与 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) 构成「静态多模态旧数据重铸定制（分钟级、高通量）」vs「长程科研 Harbor 沙箱从零构造（小时级、容器化）」的两大自动造题范式互补；
  - 其 `Guidance Agent` 基于错题–正例对比的精炼逻辑，与 [EvalOpt](./evalopt.md) 基于对比误差残差诊断演化 Evaluator 的思想高度同构；
  - 其 LLM-as-Judge 审查项与 [Soft-SVeRL](./soft-sverl.md) 的原子清单拆解共同支撑开放/多模态质量评估。
- **其他跨库关联 ID**：`src-envopt`（闭环探针与契约测试）、`src-metabench`（稀疏区分度基准构建）、`src-vidore-v3`（多模态复杂文档检索评测）。
- **检索关键词**：`BenchHarness`, `Benchmark Agent`, `Benchmark Planner`, `Benchmark Executor`, `Dataset Card`, `Guidance Agent`, `Refinement with Feedback`, `multimodal saturation breaking`, `Final Review pass rate`。
