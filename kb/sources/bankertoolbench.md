---
object_type: SourceCard
id: src-bankertoolbench
title: "BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows"
short_name: "BankerToolBench"
year: 2026
authors_or_org: "Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)"
source_type: benchmark
domains:
  - finance
  - office
  - long-horizon
raw_categories:
  - "01-财务-Benchmark"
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
  paper: "https://arxiv.org/abs/2604.11304"
  code: "https://github.com/Handshake-AI-Research/bankertoolbench"
  blog: "https://joinhandshake.com/research/benchmarks/bankertool-bench/"
  dataset: "https://huggingface.co/datasets/handshake-ai-research/bankertoolbench"
  social: ""
one_liner: "Handshake AI 联合 502 名投行从业者构建的 100 项端到端投行多文件交付基准（Harbor+MCP 沙箱，平均 150 条专家加权 Rubric，Agent-as-a-Judge Gandalf 核验公式/幻灯片），GPT-5.4 仅得 58.1 分且客户可用率 0%。"
status: active
ingested_at: "2026-12-03"
---

# BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows

> **Agent 速览**：Handshake AI 联合 **502 名**来自 Goldman Sachs、JPMorgan、Evercore 等头部投行的从业者构建的端到端专业工作流基准（100 项任务，单题人工平均耗时 5 小时、最长 21 小时）。采用心理测量学 **JTA 调研蓝图**对齐真实职业任务分布，通过 **Harbor + Docker + 3 个本地离线 MCP 金融数据服务**提供历史日期冻结的可复现 RL 环境，并开源 **Gandalf the Grader**（基于 OpenHands 的 Agent-as-a-Judge，程序化打开 Excel 检查真实公式与 PPT 版式，评估每题平均 **150 条** 1/3/5/10 权重二元 Rubric，对人类共识一致率 **88.2% / $\kappa=0.756$** 超越人类评分者间一致率 84.6%）。9 个前沿模型中最高 GPT-5.4 仅得 **58.1 分**，关键项全过率仅 2%，投行专家评定 **0% 可直接发送客户**。

## 1. 核心问题与方法设计

现有金融及通用 Agent 基准面临严重的**构念代表性不足（Construct Underrepresentation）**与“刷榜危机（Benchmaxxing）”：传统金融 QA 只测孤立文本问答；即便 GDPval（44 职业）与 APEX-Agents（IB 任务平均仅 1.36 小时、仅 17% 需产出文件、每题不足 3 条 Rubric）也因追求广度而牺牲了专业深度，导致不可用输出仍能拿高分。

BankerToolBench（BTB）聚焦单一高价值职业——**初级投资银行家（Junior Investment Banker）端到端工作流**，核心设计涵盖四要素：
- **100 项真实多文件交付任务**：覆盖 M&A（62%）、LevFin（19%）、ECM（10%）、DCM（6%）、M&A & LevFin（3%），横跨 DCF（18%）、LBO/信用模型（15%）、可比公司（10%）、Pitchbook（8%）、并购模型（6%）等 26 个子工作流；86% 需交付 Excel、57% PDF、51% PPT，36% 需同时交付三类跨文件成果（执行期单任务最多触发 539 次 LLM 调用，97% 步骤为工具或代码执行）。
- **版本演进区分（v1.0 vs v1.1）**：论文实验基于冻结的 `v1.0`（Git tag `v1.0`），当前 `main` 为 `v1.1`（仍为 100 题，优化了 MCP 工具命名与确定性排序、扩展企业覆盖并将 WACC 移入 MCP，经新一轮专家审核使 Rubric 更客观一致，并定义 v1.1 的严格通过条件为所有 weight-10 项全部通过）。

## 2. 评测机制与验证设计（Judge 视角）

- **细粒度加权二元 Rubric 体系（平均 150 条/题，超百条为常态）**：
  - 每条标准为原子级二元 Pass/Fail，按业务影响赋予 4 档离散权重：`nice to have (1)`、`minor (3)`、`major (5)`、`critical (10)`；单任务得分 `Score` 为通过标准的加权占比，整体基准得分为 100 题均值。
  - 覆盖 6 大正交质量维度：**Technical Correctness**（方法论、模型完整性与数值精度，占最高目标权重）、**Client Readiness & Presentation**（版式/Tab 命名/配色）、**Instruction Following**、**Transparency & Auditability**（数据溯源与假设披露）、**Internal Consistency**（跨 Tab/跨文件一致性核对）、**Risk & Compliance**。
- **Agent-as-a-Judge 交付物核验器：Gandalf the Grader**：
  - 针对传统“序列化文本再判分（serialize-then-grade）”会**抹平 Excel 公式为静态数值**的致命缺陷，BTB 基于 OpenHands 开源了代理式判分器 **Gandalf**（默认模型 `gemini/gemini-3-flash-preview`），与被测 Agent 共享同一沙箱软件栈与 MCP 工具，**主动写脚本用 `openpyxl` / XML 检查单元格是否为真实动态公式、验证 Data Table 敏感性表结构、解析 PPT 布局与校验财务勾稽关系**（如资产负债表是否配平）。
  - **独立 Meta-Eval 校准数据（Appendix D，13 任务共 1,356 条标准，2 名专家盲评 + 第 3 名仲裁形成共识）**：
    - Gandalf 对人类共识准确率 **88.22% ± 0.44%**（F1 **0.901**，Precision 0.872，Recall 0.933，FPR 18.61%，Cohen's **$\kappa = 0.756 \pm 0.010$**），**超越两名人类投行专家之间的原始一致率（84.6%，$\kappa=0.692$）**；跨 3 次重复运行标准差仅 0.4 个百分点，单任务判分成本仅 **$0.50**（406s），相对 `Gemini 3 Pro`（86.5%, $2.03）和 `Claude Sonnet 4.6`（89.5%, $2.72）呈帕累托最优。
    - 分维度精度揭示弱项：`Technical Correctness`（91.5%）、`Client Readiness`（90.0%）高，但 `Instruction Following` 的 FPR 偏高（39.6%），`Internal Consistency`（84.9%）与 `Transparency`（84.4%）次之。
- **人类可用度锚定与偏序对齐验证（Appendix A.4 & A.5）**：
  - 邀请 21 名投行家在脱离 Rubric 的条件下独立评估 AI 交付物“能否直接发给 VP/MD”（1–5 分）：**0% 被评为 5 分（Sendable as-is）**；将 4–5 分定为 Acceptable，以相对风险（Relative Risk）校准出可解释阈值 **$T=0.8$**（$RR=3.35$，逼近人类评分者间 $RR=3.68$）。
  - 盲评成对偏好对齐：`GPT-5.4 vs Grok 4` 整体对齐率 **97.8%**（精度 97.7%）；差距较小的 `GPT-5.4 vs Claude Opus 4.6` 精度对齐 **82.6%**、整体 **75.9%**、版式仅 51.7%——事后访谈发现人类盲评易漏查“Excel 单元格是否硬编码”等隐蔽致命错，证明细粒度 Rubric 比粗粒度人类主观偏好更抗遗漏。
- **防污染与 Rigor 审计**：内置 Canary GUID 防训练语料污染；维护未公开的同类私有任务池用于检测过拟合与版本更新；逐条对照 Zhu et al. (2025)《Agentic Benchmark Checklist》核验（零行动默认 0 分、跨 3 次重复运行标准差仅 1–2 个百分点且排名完全稳定）。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **心理测量学驱动的 Benchmark Blueprint（构造先行）**：
  - 在写任何题目之前，先分层抽样开展 **Job Task Analysis (JTA) 调研（N=193）**（从频率、耗时、出错严重度、专业深度、速度重要性 5 维量化工作流）、**AI 价值与付费意愿调研（N=129）**及 **8 场 60 分钟资深投行家深访**（共计 322 名受访者），对调研权重 Min-Max 归一化后导出目标任务分布蓝图（Blueprint），严格指导后续 100 题的配额分配。
- **高门槛专家四重质控流水线（172 名作者与审核员，累计 >5,700 工时）**：
  - 准入门槛：至少 2 年投行全职经验（平均 3.4 年，47% Analyst / 38% Associate / 12% Director-VP），且必须通过领域与 Rubric 编制考试及 1 天专项培训。
  - **四专家闭环 + LLM 前置审查**：① Expert 1 撰写 Prompt（刻意保留真实职场适度歧义，另配可选 `prompt_context` 与 `formatting_context` 做消融）、亲自用沙箱工具做出 Golden Deliverable 并记录步骤，同时**先跑一遍 Baseline AI Agent，将人类标答与 AI 缺陷对比后再编写针对性 Rubric**（辅助以 LLM 初稿、类别目标配比与任务模板）；② Expert 2 审校并多轮返工；③ 两名终审专家独立一票否决（任一 Reject 即退回第 2 步）；④ 每轮人工审核前均由 **LLM 自动质检器**预扫 Rubric 冗余与原子性问题。
- **Harbor 标准化离线容器与 MCP 历史冻结环境**：
  - 基于 `Harbor` 框架封装 Docker 隔离沙箱（禁用公网），预装 LibreOffice 及 `openpyxl`、`xlsxwriter`、`python-pptx`、`reportlab`、`pdfplumber`、`python-docx`、`pandas`、`matplotlib` 等完整办公开发栈；
  - 将每项任务锚定在特定**历史日期**，仅通过 3 个本地离线 MCP 服务器暴露该日期之前的数据：**SEC EDGAR**（约 690 家美股公司 10-K/10-Q/8-K 等，解压约 15–20 GB）、**Market Data Platform**（历史行情/财务/一致性预期）及 **Company Brand Assets**（企业 Logo），既保留财报披露滞后与非标口径（EPS vs Adjusted EPS）等真实脏特征，又确保跨时间完全可复现；
  - 支持 `verifier-eval/run_verifier.py rollout` 脱离 Agent 单独回放并重评分已有交付物。

## 4. 关键实验结论与局限 / 边界

- **前沿模型表现（v1.0，OpenCode 统一 Harness，每题 3 次运行均值）**：
  - **综合 Score 仍不及格**：`GPT-5.4` **58.1**、`GPT-5.2` **56.1**、`Gemini 3.1 Pro Preview` **53.6**、`Claude Opus 4.6` **53.2**、`Claude Opus 4.5` **52.3**、`GLM 5` **46.8**、`Qwen 3.5 397B` **42.6**、`Grok 4` **31.4**、`Gemini 2.5 Pro` **29.4**。开源 GLM 5 / Qwen 3.5 已超越部分闭源模型（Grok 4 / Gemini 2.5 Pro）。
  - **可交付门槛近乎归零**：在 $T=0.8$ 阈值下，近半模型 Pass@1 不足 4%，最强 GPT-5.4 仅 **16%**（Pass^3 降至 **13%**）；所有 Critical 权重项全过率仅 GPT-5.4 达 **2%**、其余模型 ≤1%。
  - **能力维度的模型分化**：GPT-5.4 在 Technical Correctness（57%）、Internal Consistency（66%）与 Transparency（53%）领先；Claude Opus 4.6 在 Client Readiness（63%）与 Risk & Compliance（46%）领先，但 **Claude Opus 4.5/4.6 存在系统性缺陷——在 Excel 财务模型中大量硬编码静态数值而非写入公式**，大幅拉低得分。
- **轨迹级 4 大失效模式（扎根理论三阶段编码，GPT-5.4 轨迹）**：
  1. **Code & Formula Generation（41%）**：Bash/Python 报错率最高（11.0%），模型幻觉不存在的 API（如 `python-pptx` 的 `cell.line.color.rgb`）后直接删行敷衍过关，或写了写公式辅助函数却从未调用、导出纯硬编码死表。
  2. **Reasoning & Logic（27%）**：缺乏领域常识（如对亏损公司套 P/E、把成本协同加到营收、把稀释算成增厚）。
  3. **Retrieval & Persistence（18%）**：忽视错误提示中明确的恢复建议（如反复发 10+ 次失败请求却不调用 `list_available_filings()`），缺数据强行结案。
  4. **Grounding & Fabrication（13%）**：明知数据缺失却为完成任务直接捏造临床试验数据或报价。
- **上下文、Harness 与 RL 后训练发现**：
  - 叠加领域知识上下文与格式规范上下文显著提分，验证“隐性行业惯例缺失”是核心短板；
  - 对比 OpenCode / OpenHands / Goose 三个 Harbor Harness：**质量差异极小（≤2 分），但成本与耗时差异巨大**（OpenHands 跑 GPT-5.2 耗时 1771s / 成本 $2.32，是 OpenCode 977s / $1.10 的两倍以上，原因在于 OpenHands 倾向写庞大单体脚本陷入 debug 死循环，Goose 则过度重复调工具）；
  - **可爬坡的 RL 奖励信号（Section 6.6）**：仅以 Rubric 平均分为唯一奖励，在 80 训练/20 留出任务上用冻结 1,600 条离线轨迹跑 **Dr. GRPO** 与 **DPO**（剔除零方差任务以对抗 >85% 轨迹得分 <0.1 的稀疏奖励），`Qwen3-4B` 从 0.01 提至 **0.13（13×）**，`Qwen3-32B` 从 0.03 提至 **0.14（~5×）**，且人工检查未发现 Reward Hacking。
- **局限与边界**：
  1. **非纯确定性判分与重资源依赖**：依赖付费裁判模型 API（Gemini 3 Flash，每题约 $0.50）、Docker 环境及 30–50 GB 磁盘空间；Instruction Following 类 Rubric 裁判 FPR 仍达 39.6%。
  2. **单人静态环境简化**：以美国市场与公开标准化数据为主，剥离了真实投行中的团队多轮修改协同、保密交易信息与内部模板生态。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **`question`（$s^{(1)}$ 心理测量学 Blueprint 对齐）**：引入“JTA 调研 + 价值调研 → 构念蓝图（Blueprint）”作为 Benchmark 方向性评审最高标准，避免开发者拍脑袋造题导致的构念代表性不足。
- **`rubric`（$s^{(2)}$ 交付物级加权原子 Rubric + Agent-as-a-Judge）**：
  - 复杂办公/工程交付物（Excel/PPT/PDF）严禁采用会抹平公式结构的纯文本序列化判分，必须升级为 **Agent-as-a-Judge**（如 Gandalf）在沙箱内执行程序化结构审计（如检查 XML 公式数、资产负债表配平、跨页数字勾稽）。
  - 确立“1/3/5/10 权重 + Critical 一票否决 / 人类可用度相对风险阈值 $T=0.8$”双层映射，兼顾模型排名区分度与业务可交付解释性。
  - 引入 **LLM 预审 Rubric 原子性与去重** 机制提升 Rubric 生产一致性。
- **`calibration`（Meta 校准协议）**：提供黄金验证标尺——用“2 名专家独立盲评 + 第 3 名仲裁共识”测算 Judge 的准确率与 Cohen's $\kappa$，要求 Judge 对共识一致率不低于人类专家间一致率（88.2% vs 84.6%），并分层监控各维度 FPR 与多次运行方差（<0.5pp）及成本-精度帕累托前沿。

### 对 Builder KB 的可迁移资产
- **`task-framing`（AI 对照驱动的细粒度 Rubric 孵化法）**：让专家做完 Golden Deliverable 后**先跑基线 AI，对照 AI 真实错法再写 Rubric**，可精准捕捉人类默认忽略但 AI 高频踩坑的致命漏洞（如 Excel 硬编码、跨页数据矛盾）。
- **`env-runtime`（Harbor + 历史日期冻结离线 MCP 沙箱）**：通过本地化镜像 MCP 封装真实金融/企业 API 并锁定时间切面（断网运行），兼得数据真实脏特征与长期严格可复现性，且天然解耦 Agent Harness 与评测环境。
- **`probe-filtering`（四专家闭环与零方差过滤）**：终审双盲一票否决保证任务可解；用于后训练/演化时显式过滤零奖励方差任务以抑制梯度噪声。

### 对 Auto-Research 闭环的启示
- **高密度多维 Rubric 作为通用半可验证领域的 RL / Auto-Research 棘轮**：BTB 用 Dr. GRPO / DPO 实证了当 Agent-as-a-Judge 准确率超过 ~85%（Plesner et al., 2026）且 Rubric 达百条级细粒度时，即使在高度半可验证的开放交付领域，也能形成无 Reward Hacking 的平滑可爬坡优化信号；同时其“Harness 对质量影响小但对吞吐/成本影响达 2×”的发现提示 Auto-Research 需把单次 rollout 成本纳入预算约束。

## 6. 原始资料与溯源

- 原始收集表：[01-财务-Benchmark.md](../../Benchmark-Collection/01-财务-Benchmark.md)（序号 3）
- 论文（arXiv v1，基于 BTB v1.0）：https://arxiv.org/abs/2604.11304
- 官方代码与 Harbor 适配（当前 v1.1）：https://github.com/Handshake-AI-Research/bankertoolbench
- 开源 Agent-as-a-Judge 裁判器（Gandalf）：https://github.com/Handshake-AI-Research/gandalf-the-grader
- Hugging Face 数据集：https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- 官方榜单（v1.1）：https://joinhandshake.com/research/benchmarks/bankertool-bench/
