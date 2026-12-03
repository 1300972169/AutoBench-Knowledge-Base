---
object_type: SourceCard
id: src-freshstack
title: "FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents"
short_name: "FreshStack"
year: 2025
authors_or_org: "Nandan Thakur, Jimmy Lin, Sam Havens, Michael Carbin, Omar Khattab, Andrew Drozdov (University of Waterloo, Databricks)"
source_type: auto-benchmark
domains:
  - retrieval
  - code
raw_categories:
  - "12-知识检索-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - rubric
  - solvability
  - calibration
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 4
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html"
  code: "https://github.com/fresh-stack/freshstack"
  blog: "https://fresh-stack.github.io/"
  dataset: "https://huggingface.co/datasets/freshstack/queries-oct-2024"
  social: ""
one_liner: "NeurIPS 2025 提出的“Stack Overflow 真实长问答 + GitHub 快照文档 + 自动原子事实点（Nugget）分解 + 多路 Oracle 池化与 LLM 支撑判定”全自动 IR/RAG 造题框架，以 ~$270 成本替代 ~$20K 人工标注并产出 5 大新兴技术域基准。"
status: active
ingested_at: "2026-12-03"
---

# FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents

> **Agent 速览**：现有 IR/RAG 基准（BEIR、MS MARCO、Natural Questions、CodeSearchNet）面临“短搜索框式浅问题、专为检索人为简化、静态陈旧与榜单过拟合/污染”三重顽疾。滑铁卢大学与 Databricks 提出的 **FreshStack**（NeurIPS 2025 Datasets & Benchmarks Track）是一套**可定期刷新、跨领域复用的全自动基准构造框架**：从 2023 年后兴起的 5 个小众技术领域（LangChain、YOLO v7/v8、Laravel 10/11、Angular 16/17/18、Godot4）抽取 Stack Overflow 高赞采纳问答（共 672 题，平均题干长达 350–500 tokens 且含代码/报错日志），克隆关联 GitHub 仓库固定快照切片建库（合计约 27.2 万文档块），用 GPT-4o 自动将标准答案拆解为原子事实点（**Nuggets**，均值 3.0–3.5 个/题），再通过**多模型融合 + 答案/Nugget 驱动 Oracle 池化**构建候选池并用 GPT-4o 做二元 Nugget-level Support 标注。全流程 5 域总 API 成本仅 **$260–$275**（人工同等标注需 1,000+ 小时 / $19K–$20K），并采用多样性敏感指标 **`α-nDCG@10`、`Coverage@20`、`Recall@50`** 与端到端 RAG 指标 **`A_strict`**；揭示了单一稠密检索器远落后于 Oracle 上界、4 模型融合稳定领先、以及主流 Reranker（Voyage `rerank-2`）在 5 域中的 2 域（Laravel、Angular）反而掉点等关键现象。

## 1. 核心问题与方法设计

作者剖析了传统 RAG/IR 评测的三大结构性缺陷：
1. **缺乏真实复杂长问题**：传统基准多为短搜索词或众包抽取式短答，无法反映真实开发者向 RAG 提交的 350–500 token 长问题（混杂自然语言描述、完整代码片段与堆栈报错）。
2. **“为 RAG 而造题”导致人为偏易**：许多 RAG 数据集从已有文档反向出题，天然保证单文档可检索，与真实生产中“先有真实社区疑难问题，再跨多仓库文档源码查证”的难度截然不同。
3. **静态、非小众引发污染、过拟合与陈旧化**：一旦公开，热点通用领域迅速被预训练吸收并被榜单刷穿（如 BEIR）。

**核心思路**：与其静态发布一次性题库，不如打造一套**低成本、可持续按季度刷新的全自动基准生成框架（FreshStack）**——锚定 **2023 年以后出现或大幅版本迭代的小众技术生态**，将真实问答社区（Stack Overflow 采纳答案）与官方源码/文档库（GitHub 仓库树快照）桥接起来，并把传统的“粗粒度问题-文档相关性判断”细化为**原子事实点级别的二元支撑判定（Nugget-level Support）**。

## 2. 评测机制与验证设计（Judge 视角）

FreshStack 的核心评估革新是从“传统文档独立相关性”转向**“原子事实点（Nugget）覆盖与去冗余多样性”**，同时覆盖检索与端到端 RAG 生成两阶段（论文 §3.5、§4.3、§5.2、Appendix B 及 `freshstack/retrieval/evaluation.py`）：

1. **为什么用 Nugget-level Support 取代传统 Query-Document 相关性判定**：
   - FreshStack 的问题长达 350–500 tokens 且图文代码混排，直接让 LLM 或人类对“整篇长问题 vs 2048-token 代码块”打连续相关性分歧极大（文档可能只解决主报错的一半或仅给迁移示例）。
   - 将 Stack Overflow 采纳答案拆解为简短、客观、无歧义的原子事实点（Nuggets，例如导入路径、初始化参数、函数调用修复），把评判降维为二元事实核验：**该文档块是否充分支撑（support）该条 Nugget（Yes/No）**。
   - **批量 CoT 降本提效**：单次 GPT-4o（`temperature=0.1`）调用联合评估某题的全部 Nuggets 与 Top-$k$（$k \le 20$）候选文档块（复杂度 $n + k$ 而非 $n \times k$），并采用 Chain-of-Thought 推理提示。
2. **三项检索评测指标（兼顾排序、覆盖、去冗余）**：
   - **`α-nDCG@10`**：借鉴 Clarke et al. (2008) 的多样性排序指标，对覆盖重复 Nugget 的后续文档施加 $(1-\alpha)$ 几何惩罚，强制检索器在 Top-10 内把回答所需的**各个不同事实点**都捞全，而不是返回 10 篇讲同一个事实的重复文档。
   - **`Coverage@20`**（本文新提出）：Top-20 检索文档并集覆盖该题全部 Nuggets 的平均比例：
     $$\text{Coverage}@k = \frac{1}{|Q|} \sum_{q=1}^{|Q|} \frac{\left|\bigcup_{i=1}^{k} \text{Nuggets}(d_{q_i})\right|}{|\text{Nuggets}(q)|}$$
   - **`Recall@50`**：只要文档支撑至少 1 个 Nugget 即视为该题相关文档，计算 Top-50 的经典文档召回率。
3. **端到端 RAG 生成评测指标（`All Strict`, $A_{\text{strict}}$）**：
   - 沿用 TREC 2024 RAG Track 的 AutoNuggetizer 框架（Pradeep et al., 2025），将 Top-20 检索文档拼接送入 LLM 生成回答，再对每个 Nugget 做三分类判定（`support` / `partial_support` / `no_support`）；严格仅当判为 `support` 时计 $p_i = 1$（其余 0），计算 $A_{\text{strict}} = \frac{\sum_i p_i}{|\text{Nuggets}|}$。
4. **专家人工校准审计（Section 5.2, Table 3）**：
   - 由 ML 研究专家（第一作者）在 LangChain 随机抽取 **60 题**校准 GPT-4o 的两阶段自动标注质量：
     - **Nugget 生成质量**：Precision **90.1%**（9.9% 次要或冗余误差，且近 50% 出现在排在最后一条的 Nugget）、Recall **96.6%**（仅 3.4% 遗漏核心要点）、Groundedness **96.4%**（仅 3.6% 幻觉）；
     - **Nugget-Document 支撑判定精确率**（每题抽 1 篇正例人工三档复核）：Relevant **71.7%**、Partially Relevant **11.7%**（合计有效相关 83.4%）、Non-Relevant 误判 **16.6%**（主要源于文档仅覆盖 Nugget 一部分、Nugget 措辞歧义，或字面匹配但不具备答题语义相关性）。

## 3. 任务/环境与数据构造机制（Builder 视角）

FreshStack 的五阶段全自动流水线（Figure 2）可无改动迁移至任意“社区问答 + 规范技术文档库”场景（如内部论坛、Stack Exchange、企业 Wiki）：

1. **Stage 1 — 新兴小众领域筛选与高质量 QA 抽取**：
   - 仅选取 2023 年后在 Stack Overflow 新增或发布大版本、且帖子数 $\ge 50$（沿用 TREC 低方差最低查询数惯例）的技术标签；按体量覆盖 5 个互补方向：**LangChain**（ML，203 题）、**YOLO v7 & v8**（CV，57 题）、**Laravel 10 & 11**（后端，184 题）、**Angular 16–18**（前端，129 题）、**Godot4**（游戏开发，99 题），总计 **672 题**（全部提问于 2023 年 1 月–2024 年 6 月，出自 2024 年 10 月 Stack Overflow XML 归档）。
   - **宁缺毋滥过滤**：仅保留含社区高赞且被题主**采纳答案（Accepted Answer）**的问题；超过 43.5%–83.3% 的问题与 51.1%–71.9% 的答案直接包含代码片段，且问题长度显著大于答案长度（问题均长 350–497 tokens vs 答案 156–263 tokens）。
2. **Stage 2 — 共现标签驱动的多仓库快照语料构建**：
   - 统计各领域 Stack Overflow 帖子中**高频共现标签（Top-$k$ co-occurring tags）**定位生态关联仓库（如 LangChain 不仅含 `langchain` / `langchainjs`，还纳入 `chroma`、`openai-python`、`llama_index`、`transformers` 共 10 个仓库），经人工确认对应 GitHub URL 后于统一日期（**2024 年 10 月 22 日**）`git clone` 固定快照。
   - 按目录树解析全部文本与代码文件（跳过图片/视频/音频/`.bin`/`.csv`），切分为 **$\le 2048$ tokens** 的文档块，以 `repo/filepath_start_end` 为唯一文档 ID 避免跨仓库同名文件（如 `requirements.txt`）冲突。5 域语料规模从 25,482 块（Godot4）到 117,288 块（Angular）不等，合计 **271,842 块**。
3. **Stage 3 — Grading-Notes 风格自动 Nugget 生成**：
   - 采用 Databricks 的 **Grading Notes 风格 Prompt**（Liu et al., 2024）让 GPT-4o 从“问题 + 采纳答案”中抽取可解析原子事实点，每题平均 **3.0–3.5 个 Nuggets**。
4. **Stage 4 — Inference × Oracle 多策略四模型融合池化（Judgment Pooling）**：
   - 为避免单一检索器造成“评测池空洞（sampling holes）”与模型家族偏置，综合 4 种异构基线检索器——**BM25**（Pyserini）、**BGE-multilingual-Gemma2 (9B)**、**E5-Mistral-7B**、**Voyage-large-2 (16K)**——对各自 Top-100 归一化求和融合（Ensemble Fusion），并在 4 种查询改写设定下各自取融合 Top-20 合并建池：
     - **Inference 池**：(i) 原始问题；(ii) GPT-4o Sub-Questions（问题拆解子问）；(iii) GPT-4o Closed-Book Answer（类似 HyDE）；
     - **Oracle 池（利用已知标准答案反捞证据）**：(iv) 直接用 Stack Overflow Accepted Answer 检索；(v) 用拼接后的 GPT-4o Nuggets 检索。
5. **Stage 5 — 激进可解性后过滤（严控“无证据支撑废题”）**：
   - 完成 GPT-4o 二元 Nugget-level Support 标注后执行两级硬过滤：(1) 剔除全题无任何支撑文档的问题（平均剔除 **11.8%**）；(2) **激进剔除包含哪怕 1 条无任何文档支撑的 Nugget 的问题**（平均剔除 **34.2%**），确保最终保留的每题每一个原子事实点都在固定 GitHub 语料内有据可查（最终每条 Nugget 平均关联 2.9–5.7 篇正例文档，每题平均 5.9–10.9 篇正例文档）。
6. **极致成本优势（Section 4.2）**：
   - 自动构造全 5 域（1,149 初始候选查询 × 57,450 文档对）总 GPT-4o 费用仅 **$260–$275**（Nugget 生成 $10–$15 + 支撑判定 $250–$260），相较人工同等标注（约 1,000–1,060 小时、按 $20/h 计 **$19,000–$20,000**）降低近 **70 倍**成本，使定期滚动刷新（防污染）在经济上真正可行。

## 4. 关键实验结论与局限 / 边界

### 核心实验结论（Tables 2, 4, 5, 7）
1. **池化方法对比：Oracle Nuggets 显著领先，词法 BM25 不可替代（Table 2）**：
   - Oracle 设定全面碾压 Inference 设定，其中 **Stack Overflow Nuggets + 4 模型融合**在 4/5 域拿到最高池化效果（如 LangChain `α-N@10=0.519, C@20=0.881`，YOLO `α-N@10=0.601, C@20=0.876`）；Inference 设定中 **GPT-4o Sub-Questions** 在 4/5 域优于 Closed-Book HyDE。
   - **BM25 的独特价值**：在 Oracle 设定下的单一模型对比中，传统词法 **BM25 在全部 5 个领域的 `α-nDCG@10` 上均高于所有神经稠密模型**（因代码符号、精确 API 名称与报错字面匹配优势），证明构造判断池绝不能省去词法检索器。
2. **现成检索器存在巨大 Headroom，4 模型融合稳定胜出（Table 4 & Table 7）**：
   - 仅用原始 Stack Overflow 问题检索时，所有单一检索器与融合+重排系统均大幅落后于 Oracle 上界（如 LangChain 最佳融合+重排 `α-N@10=0.397 / C@20=0.729 / R@50=0.501` vs Oracle Nuggets `0.519 / 0.881 / 0.655`；Godot4 `0.340 / 0.627 / 0.545` vs Oracle `0.476 / 0.814 / 0.719`）。
   - 4 模型融合在几乎全部域与指标上显著超越任一单模型；Appendix Table 7 后续评测了 17 款新模型，最新 **Qwen3-Embedding-8B** 表现最强，甚至在 YOLO（`α-N@10=0.393`）和 Godot4（`0.307`）两域反超 4 模型融合，而代码专用小模型 `CodeRankEmbed` 表现垫底（0.075–0.146）。
3. **反直觉发现：强神经 Reranker 在 2/5 领域反而导致掉点（Section 6.1, Table 4）**：
   - 用 **Voyage `rerank-2`**（16K 上下文）重排 Top-100：对弱首阶段 BM25 在全部 5 域均显著涨点；但叠加在强稠密检索器（BGE Gemma-2、Voyage-large-2 及 4 模型融合）之上时，虽然在 Python 主导的 LangChain、YOLO、Godot4 上涨点，却在 **Laravel（PHP）与 Angular（TypeScript）两域全面倒退**（例如 Fusion 在 Laravel `α-N@10` 从 0.426 跌至 **0.319**，Angular 从 0.385 跌至 **0.318**），印证了强一阶检索条件下神经重排的语言/分布脆弱性（呼应 Jacob et al. 2024 *Drowning in Documents*）。
4. **RAG 生成实验：Oracle 上下文主导质量，但揭示时间截止点污染信号（Section 6.2, Table 5）**：
   - 除 YOLO 外，喂入 Oracle 检索上下文的 RAG 生成答案在 $A_{\text{strict}}$ 上显著领先普通检索和闭卷生成。
   - **污染警示**：知识截止日期为 2024 年 6 月的 **GPT-4.1** 在闭卷设定下全面领先截止于 2023 年 10 月的 **GPT-4o**（例如 LangChain 闭卷 $A_{\text{strict}}$ 0.564 vs 0.524，Laravel 0.621 vs 0.574），因为 2024 年 6 月覆盖了全部测试问题的发布窗口——这实证了静态基准随新模型知识截止推进必然污染，必须依托 FreshStack 流程持续滚新。
5. **广泛社区采纳**：已纳入 HuggingFace **RTEB** 官方检索榜单，Databricks **KARL**（§2）亦直接复用其 203 道 LangChain 题目开展端到端 RAG 回答评测。

### 局限与边界
- **GPT-4o 自动标注仍存在 16.6% 支撑误判率**，且仅在 LangChain 单域由第一作者 1 人抽检 60 题完成校准，跨 5 域与多标注者一致性尚未全面验证；此外闭源 GPT-4o 版本演进会影响全流程精确复现。
- **未完全消除未来数据污染**：Stack Overflow 与 GitHub 均公开可爬，抗污染完全依赖团队持续按季度淘汰旧域、引入新域与新帖。
- **激进过滤的样本折损与覆盖盲区**：直接删除含任意未支撑 Nugget 的题目（剔除 34.2%），虽然保证了高信噪比，但也可能滤掉了当前池化检索器未能捞出文档的“最难长尾题”（需随检索器变强周期性回补）。
- **RAG 端到端评估较浅**：仅测了 Nugget 召回（$A_{\text{strict}}$），未进一步评估回答冗余、幻觉惩罚、引用归因与代码可执行性。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **长文本/复杂题的原子事实点（Nugget）降维评判范式（`rubric` / `solvability`）**：当题目长达数百 tokens 且包含多重子诉求（如代码排错+迁移配置）时，直接判断“整题-整文档/整回答相关性”极易模糊失真；先将参考解拆为原子 Nugget（Grading Notes 风格），再对每个 Nugget 做二元 `support` 核验，可大幅降低 Judge 歧义并支持批量 $n+k$ 推理降本。
- **多样性与覆盖率联合指标取代单一相关性（`rubric`）**：对检索/证据收集阶段评测，采用 `α-nDCG@k`（惩罚重复覆盖同一事实点）+ `Coverage@k`（度量原子要点覆盖率），防止检索器靠返回 10 篇高度雷同文档刷高传统 Recall/nDCG。
- **LLM 自动标注器的三维定量体检配方（`calibration`）**：对自动生成的 Rubric/Nugget 项，采用 FreshStack 的 `(Precision, Recall, Groundedness)` 三指标人工抽检（检查幻觉项 $A$、冗余次要项 $B$、漏缺要点数 $C$），并重点审计**末尾位置 Nugget 的冗余退化现象**（实证占 Precision 错误近 50%）。
- **知识截止日污染探针（`solvability` / `calibration`）**：对比不同知识截止日期模型的闭卷分数跳升（如 GPT-4o Oct-2023 vs GPT-4.1 Jun-2024），量化公开来源 Benchmark 的时间窗口污染程度。

### 对 Builder KB 的可迁移资产
- **低成本、可滚动刷新的“社区真实问答 × 官方文档快照”自动造题框架（`task-framing` / `env-runtime`）**：相比人工写题，以 ~$270 成本自动化串联“新兴技术社区高赞采纳问答 → 共现标签定位关联文档仓 → 固定日期快照切片 → Grading-Notes 拆 Nugget → 多异构模型+Oracle 融合池化 → 二元支撑验证”，天然兼具**真实业务痛点、抗饱和难度与周期性防污染更新能力**。
- **Oracle 辅助建池 + 词法/稠密异构融合防 Sampling Holes（`ground-truth`）**：构造标准证据池时，应合法利用参考答案/Nuggets 做 Oracle 检索反捞支撑文档，并**务必混入 BM25 与多个异构稠密编码器融合**，否则纯神经检索会遗漏大量精确 API 符号与报错词面匹配的正例文档。
- **全 Nugget 可支撑性硬门禁（`probe-filtering` / `solvability`）**：建立“任一原子要点在当前封闭语料中零支撑即剔除该题”的自动化门禁（虽折损 ~34% 候选量），从源头杜绝“外部隐性知识依赖导致的不可解题”。

### 对 Auto-Research 闭环的启示
- **Reranker 失效边界的自动化探索靶点**：FreshStack 明确暴露出商用顶级重排器在特定编程语言/框架（PHP/Laravel、TypeScript/Angular）叠加于强稠密检索器时出现系统性负优化，为 Auto-Research 系统在“自适应路由（何时跳过 Reranker）/ 多语言代码重排微调”方向提供了现成的高信噪比验证靶场。
- **Living Benchmark 运维机制**：证明只要把单批自动化构建成本压到 $300 以内，AutoBench 就可从“静态题库一次性发布”进化为“随模型知识截止日滚动淘汰旧域、自动吸纳新兴工具/框架域”的常青评测流水线。

## 6. 原始资料与溯源
- 原始调研汇总条目：[12-知识检索-Benchmark.md](../../Benchmark-Collection/12-知识检索-Benchmark.md)（序号 4，FreshStack）
- 正式论文（NeurIPS 2025 Datasets & Benchmarks Track）：<https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html>（预印本：`arXiv:2504.13128`）
- 项目主页与实时榜单：<https://fresh-stack.github.io/> · <https://fresh-stack.github.io/#leaderboard>
- 数据集与评测代码：<https://huggingface.co/datasets/freshstack/queries-oct-2024> · <https://huggingface.co/datasets/freshstack/corpus-oct-2024> · <https://github.com/fresh-stack/freshstack>
