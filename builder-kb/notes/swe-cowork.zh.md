---
title: 'SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations'
short_name: SWE-CoWork
year: 2026
authors: TokenWave AI (Xinping Lei, Minghao Liu, Ruijie Zhu, Xiaohui Hu, Weihao Xuan et al.)
tags:
  - 沙箱与 Runtime
  - 任务设计
  - 难度与抗饱和
category: 07-cowork-multi-turn-benchmark
one_liner: 101 真实仓库配 26 名规则受控数字同事的组织协同编程基准，头部模型 F2P ~63% 但整题通过率不足 8%。
links:
  paper: https://arxiv.org/abs/2611.20218
  code: https://github.com/TokenWave-AI/swe-cowork-bench
  blog: https://tokenwave-ai.github.io/swe-cowork-page
  dataset: https://huggingface.co/datasets/Tokenwave-AI/swe-cowork
---

# SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations

[English](./swe-cowork.md) | **中文**

> **论文总览**：TokenWave AI（`SpecEngineeringBench` 同团队）于 2026 年 11 月提出的组织级协同软件工程基准，包含 **101 个累积式开发任务**，横跨 **101 个真实开源仓库、11 门编程语言与 12 个应用领域**（中位参考解新增 **2,955 行**生产代码、涉及 **60 个文件**，配 **32 个**可执行验证测试节点）。与传统孤立 Issue 基准不同，每个任务将 Agent 置入一个包含 **26 位数字同事（全库 2,626 份画像）**、项目看板（10,329 张卡）、版本化文档（5,097 篇）、聊天记录（40,836 条）、MR（1,194 个）与 CI 产物的模拟研发组织；Agent 从仅约 206 词的简短交接便签出发，自主找对责任人澄清需求、调和冲突历史证据并交付代码。11 个前沿模型评测显示：**Claude-Opus-5.5（63.84% F2P）与 GPT-6 Astra（62.91% F2P）整题完全通过率仅 6.93% 与 7.92%**，其余 9 个模型 F2P 最高仅 39.09%、整题通过率不超过 0.99%；即使在成对的 **Oracle-Spec** 对照中把全部需求前置给齐，Seed Evolving 与 GPT-6 Astra 的 F2P 虽涨约 16 pp，整题通过率仍纹丝不动（0.99% 与 7.92%）。

## 1. 论文 / 工作总览

- **核心问题**：真实软件工程不是“照着完备规格写补丁”的孤立编码，而是持续在版本冲突的设计文档、过期的 CI 记录、被取消的看板卡与职责分散的同事之间追查需求来源、对齐变更并完整交付。作者将编码智能体从“被动规格执行器”迈向“数字员工”所需的组织能力归结为四项：**Continuous（跨多源与修订持续维护上下文）**、**Proactive（从简短交接主动定位责任人并抵御范围干扰）**、**Efficient（在 8 小时预算内推进多线需求、遇延后回复不死等）**、**Persistent（跨长程执行与上下文压缩持续追踪每条需求直到验收交接）**。
- **数据规模与构成（101 仓库 × 11 语言 × 12 领域，Table 6）**：
  - 覆盖 Web 框架、开发工具与编译器、数据库、游戏与图形、支付、科学软件等 12 域，其中 11 题需跨多语言实质改动；
  - 参考改动中位新增 **2,955 行**（删除中位 1,069 行）、跨越 **60 个生产文件**（不含测试/文档/配置/生成文件）；
  - 全库固定验证契约含 **2,699 个 F2P + 562 个 P2P = 3,261 个可执行测试节点**；
  - 单任务职场语料中位数：26 位同事、102 张看板卡（63 条评论）、50 篇文档（中位 **5,453 词**，而开场交接便签仅 **206 词**）、405 条聊天、12 个 MR（28 条评审意见）、50 份运行产物、**28 条可评分行为事实**（其中 **23 条由同事掌握**、5 条在静态记录中，分散在中位 **6 位责任人**名下）以及 **8 次进度门控事件**。

### 关键实验结果与局限

- **11 模型主榜（Table 2，8 小时预算，CoWork 全量 101 题）**：
  - 第一梯队：**Claude-Opus-5.5**（F2P **63.84%** / P2P 93.24% / Pass rate **6.93%**）、**GPT-6 Astra**（F2P **62.91%** / P2P 89.15% / Pass rate **7.92%**）；
  - 其余 9 模型：**Seed Evolving**（39.09% / 0.99%）、**Qwen3.8-Max**（35.70% / 0.00%）、**GLM 5.3**（31.27% / 0.99%）、**Qwen3.8-Flash**（30.70% / 0.00%）、**DeepSeek V4.1 Flash**（28.20% / 0.00%）、**Kimi K3**（27.08% / 0.99%）、**GLM 5.2**（24.40% / 0.00%）、**Seed 2.1 Pro**（21.01% / 0.00%）、**DeepSeek V4 Pro**（13.04% / 0.00%）。
- **需求获取强决定交付，而盲目堆调用无效（Figure 5 & Table 9）**：
  - 同事持有的需求获取率与 F2P 高度相关（Spearman $\rho = 0.94$），GPT-6 Astra（67.8%）与 Claude-Opus-5.5（64.2%）遥遥领先，而 DeepSeek V4 Pro 每轮中位仅发 **0 条**同事消息、仅拿到 **1.8%** 需求；
  - 工具调用总数与 F2P 几乎无相关（$\rho = 0.08$），例如 DeepSeek V4.1 Flash 中位跑满 8 小时、1,603 次工具调用仅得 28.20% F2P；反而更早进入首次代码编辑（$\rho = -0.62$）与更积极的同事沟通（$\rho = 0.71$）与高 F2P 正相关。
- **成对 Oracle-Spec 消融（Table 3）**：在相同仓库、测试、脚手架与 8 小时预算下，前置给出全部完整需求使 Seed Evolving F2P 从 39.09% 升至 **55.76%（+16.67 pp）**、GPT-6 Astra 从 62.91% 升至 **78.84%（+15.93 pp）**，但**整题通过率完全不变（0.99% / 7.92%）**——证明组织沟通开销只是第一道坎，拿到完整需求后的多模块协同实现与完整验证同样是硬瓶颈。
- **局限与边界**：
  1. 同事由单一模型（GPT-5.6 Terra high）配合规则门控模拟，虽然受控披露显著降低了漂移，但仍不完全等同于真实人类工程师的开放互动；
  2. 评测默认绑定不同模型的原生脚手架（GPT-6 Astra 用 Codex，其余 10 模型用 Claude Code），跨模型排名包含脚手架差异；
  3. 每题预算高达 8 小时且单次运行输入 Token 中位达 20M–48M，大规模全量评测成本高昂。

## 2. 任务、环境与数据构造机制

- **“规则门控 + LLM 生成”的受控数字同事组织**：
  - 每个仓库围绕 **1 个目标项目 + 4 个邻近干扰项目** 构造固定 **26 位数字同事**，每位同事由三要素定义：**职责边界（Responsibility）**、**锚定仓库文件/模块的局部知识（Local Knowledge）**、**受控协作行为（Collaboration Behavior）**；
  - 关键机制在于**信息披露由环境规则显式控制，LLM 只负责自然语言表达**：责任人可要求 Agent 先提供复现步骤或调用路径再作答、每次只回答一个主题、转介至真正负责人，或先延后回答等待 Agent 后续跟进，且私有群聊与非参与私信严格不可见，避免普通 LLM 模拟器“一问就全盘托出”或随意编造约束。
- **五类刻意编排的真实职场信息挑战（每条误导均配可溯源纠正路径，Figure 4）**：
  1. **迟到证据（Late evidence）**：实现开始后才由进度门控触发新日志、修正版本标签或跨团队消息，迫使 Agent 重估既有补丁；
  2. **被取代的旧结论（Superseded conclusions）**：如 Stencil `AUR-202` 草案 `DOC-13` 要求返回空对象，但 v3 正式版改为 `undefined`，考验版本与发布状态比对；
  3. **模糊来源（Ambiguous provenance）**：如 controller-runtime 附件标题写 `RUN-98752`，正文实际粘贴自旧标签页 `RUN-20547`，要求核对日志与当前代码修订的一致性；
  4. **范围干扰项（Scope distractors）**：已取消卡片、重复工单、已否决方案与 4 个邻近项目并存于同一职场空间，且历史记录沿用旧模块/协议名；
  5. **碎片化归属（Fragmented ownership）**：相邻接口同事不具决策权，需要沿转介链找到唯一责任人并补齐其索要的上下文。
- **统一组织规模与“交接简报 + 共享职场接口”解耦**：
  - 各任务刻意保持组织体量相近（约 26 人、100 卡、50 文档、400 消息），控制检索噪音方差；
  - Agent 仅拿到约 206 词交接便签（声明目标、禁止修改既有测试、排除邻近项目与提示历史术语差异），通过统一职场工具接口检索花名册、看板、版本文档、聊天、MR 与 CI，并向同事发消息。
- **基于同一可执行契约成对生成 Oracle-Spec**：
  - 每道题的每条需求在构造时即双向绑定「责任人/公开记录 ↔ 发现路径 ↔ 具体 F2P/P2P 测试节点」，据此同步生成完整静态版 `Oracle-Spec` 文档，为后续归因消融提供零混杂对照组。

## 3. 对建造数据集（Builder）的可借鉴经验

- **用“规则控制披露状态 + LLM 负责自然表达”构建高保真交互环境**：在需要用户/同事模拟器的多轮基准中，绝不能把完整隐藏需求直接塞进模拟器 System Prompt 任其自由发挥；应由确定性环境状态机控制“给定什么证据才解锁哪条需求、何时延后/转介”，从源头杜绝模拟器泄漏与跨轮漂移。
- **成对构造“全规格 Oracle-Spec vs 分布式 CoWork”双形态任务**：造题时从同一套可执行测试契约同步派生完整规格版和欠规格交互版，能清晰检验题目本身是否具备足够实现难度（避免出现“一旦问出需求就立刻 100% 饱和”的纯信息隐藏玩具题）。
- **设计“有据可查的合理冲突”而非随机噪音**：在长程职场/代码环境中注入过期草案、贴错标签的日志与取消工单时，必须保证每一处误导都存在可验证的版本号、修订哈希或责任人纠偏路径，既防闭卷猜题又保证题目客观可解。
- **用累积式多 PR 需求群突破单点补丁饱和**：将多个相互关联的行为需求捆绑在同一真实仓库演进任务中（中位 60 文件、28 行为事实），比孤立单 Issue 更能暴露长程状态追踪、跨模块兼容与防回归短板。

## 4. 原始资料与溯源

- 论文：[arXiv:2611.20218 — SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations](https://arxiv.org/abs/2611.20218)
- 官方仓库：[TokenWave-AI/swe-cowork-bench](https://github.com/TokenWave-AI/swe-cowork-bench)
- 项目主页：[tokenwave-ai.github.io/swe-cowork-page](https://tokenwave-ai.github.io/swe-cowork-page)
- 数据集：[Hugging Face — Tokenwave-AI/swe-cowork](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)
- 原始收集表溯源：[`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
- 查阅范围：已核验 arXiv `2611.20218v1` 全文 HTML（含正文 Section 1–7、Table 1–10 及 Appendix A–H）并确认全部 4 个官方链接有效。
