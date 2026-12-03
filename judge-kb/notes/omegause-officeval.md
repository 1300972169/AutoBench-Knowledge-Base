---
object_type: ReadingNote
kb_type: judge
id: jnote-omegause-officeval
source_id: src-omegause-officeval
title: 'OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding'
short_name: OmegaUse-OfficeVal
year: 2026
authors_or_org: Baidu Inc. Agent Frontier Team (Jingbo Zhou, Yusai Zhao, Hua Wu et al.)
source_type: benchmark
domains:
- cowork
- office
- long-horizon
- multimodal
raw_categories:
- 07-Cowork-和多轮交互-Benchmark
relevance: 5
verification_paradigm: deterministic-code
evidence_level: verified-primary
primary_urls:
  paper: https://arxiv.org/abs/2607.27155
  code: https://github.com/baidu-frontier-research/OmegaUse-OfficeVal
  blog: https://omegause-officeval.github.io/
  dataset: https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal
  social: ''
one_liner: 百度全开源 100 题长程办公交付物基准，为每道题标注人工工时（均 2.32 h）与市场估价（均 $6.86）双经济信号，以 2,228 条正负向细则编译的纯代码判分器实现可复现的价值加权评测。
status: active
ingested_at: '2026-12-03'
primary_dimension: rubric
judge_dimensions:
- question
- rubric
- rule-based-quality
- calibration
---

# OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding

> **论文总览**：百度 Agent Frontier 团队（2026-07）全开源的 100 题长程办公基准，覆盖 220 个多模态输入文件（含音视频/图像/DOCX/PPTX/XLSX/PDF）与 115 个最终交付物，每题附带**实测人工工时（均值 2.32 h、最长 8.35 h）**与**任务市场估价（均值 $6.86）**两项任务级经济锚点，放弃不稳定的 LLM-as-Judge 而通过“人工—代码分歧消解”迭代编译 219 条可用性门控 + 2,009 条带负向损坏惩罚的纯代码判分器。实测最优模型（GLM-5.2，17.91）仍远低于初级人类基线（27.79），且按经济价值加权后榜首翻转为 Qwen3.7-Plus；同时证明在长程办公交付任务上纯代码动作（14.41）大幅碾压纯 GUI 动作（0.78）。

## 1. 论文 / 工作总览

- **核心问题**：现有生产力基准（GDPVal、RLI、ALE）往往仅开源部分子集或封闭参考输出，且只按职业大类粗估经济价值；现有办公与 GUI 基准（OfficeBench、OSWorld 等）多聚焦短程操作或过程态检查，缺乏“最终交付文件能否直接可用且值多少工时/薪酬”的任务级经济评估。
- **三大设计原则**：
  1. **真实初级职场办公需求**：保留自然口语化的高层委托风格，要求交付可直接使用的完整办公文件，且**执行路径无关（Trajectory-Agnostic）**——允许 Agent 自由选择 GUI、脚本、API 或混合方式，只评最终交付文件；
  2. **任务级双经济信号（Economic Grounding）**：每题绑定实测**人工工时**（Human Labor Time，$H_t$）与**任务市场估价代理**（Task Price Proxy，$P_t$），使模型推理成本与人类外包成本直接可比，并支撑工时/价值加权评测；
  3. **纯长程高难度筛选**：专门过滤短平快操作，最终 100 题平均人工耗时 **2.32 小时**（中位 2.03 h，区间 0.08–8.35 h），市场估价均值 **$6.86**（中位 $5.11，区间 $0.88–$29.20；原以 CNY 记录，按 1 CNY = 0.14609 USD 换算）。
- **三维汇总指标（Appendix F）**：除常规总分 $\mathrm{Score} = \sum_t \mathrm{Score}(t)$ 外，同步报告**工时加权分** $\mathrm{Score}_{\mathrm{time}} = \sum_t H_t \cdot \mathrm{Score}(t)$（等价于模型部分完成度所覆盖的人类总工时）与**价格加权分** $\mathrm{Score}_{\mathrm{price}} = \sum_t P_t \cdot \mathrm{Score}(t)$（等价于捕获的市场经济价值）。

### 关键实验结论与局限

- **主榜与经济价值反转（Table 3，100 题，Ubuntu 24.04.1 Docker + LibreOffice 24.2，单题超时 14,400 s）**：
  - **Human 基线（取每题 ≥2 名标注员最高分）**：Score **27.79**，Time-Weighted **54.45**，Price-Weighted **144.61**，成本 $6.8560，耗时 2.324 h；21% 任务 >50 分，仅 29% 为 0 分（即便是初级人类在严格扣分细则下也远非满分）。
  - **GLM-5.2**：均分最高 **17.91**（14% >50 分），但 Time-W 仅 30.13、Price-W 93.51，成本 $1.4823，耗时 0.521 h；
  - **Qwen3.7-Plus**：均分第二（17.51），但**工时加权分（34.73）与价格加权分（106.50）均居全部 LLM 第一**，且成本最低（**$0.2152/题**，不足人类 1/30）、零分率最低（38%）；
  - **Kimi K2.6**（17.00 / Time-W 31.29 / Price-W 95.96 / $0.7719）、**DeepSeek-V4-Pro**（14.48 / 最快 0.184 h / 50% 零分）、**MiniMax M3**（13.82 / 最慢 2.275 h / 51% 零分）。
  - **核心洞察**：均分第一不等于经济价值捕获第一；当前 LLM 虽比人类快数倍至十倍、便宜数倍至数十倍，但交付质量距人类仍有约 10 分硬鸿沟，且随人工工时拉长（尤其 >3 小时任务）得分急剧下滑。
- **Coding Actions vs. GUI Actions 对比实验（Section 5.4，基于 K2.6 的 CoAct-1 三变体）**：
  - 在 **OSWorld 办公子集**上：CoAct-Hybrid（**77.58**）> CoAct-CUA-Only（68.90）> CoAct-Coding-Only（55.62）；
  - 在 **OmegaUse-OfficeVal** 上出现惊人反转：CoAct-Coding-Only（**14.41**）> CoAct-Hybrid（13.77）≫ CoAct-CUA-Only（**0.78**）！说明面对平均 2.32 小时、严格交付物验收的长程办公任务，纯 GUI 路线因定位歧义与长链误差累积近乎崩溃，程序化文件操作明显更稳健。
- **细分能力短板（Appendix G）**：模型在 Excel、数据抽取（Extract）和批注（Annotate）上表现较好，而在金融数据、混合多文件交付、排版美化（Beautify）及开放指令上显著失分。
- **局限与边界**：
  1. 主实验的统一内部 Scaffold 仅提供代码/Shell/文件操作，未开启 GUI 视觉闭环，且评测聚焦离线交付物而非在线协作状态；
  2. 6 题（早期 9 题）依赖 Windows + Microsoft Office COM，在 Linux CI 环境下自动跳过，跨平台全量复现存在额外环境门槛；
  3. 论文未公开量化报告“人工—代码分歧消解”最终收敛后的具体人机一致率数字（如 MAE 或 $\alpha$），且人类基线仅为“初级员工/实习生取最优提交”（仅 27.79 分），也侧面反映高密度扣分代码细则的严苛性（可能偏严于人类直观接受度）。

## 2. 评测与验证机制

- **全代码确定性判分哲学**：显式拒绝人工评审（高成本/主观/难复现）与 LLM-as-Judge（前沿模型迭代导致裁判漂移、跨版本不可比），全量采用可执行 Python 代码判分器（统一契约 `evaluate(directory: str) -> dict`，对应 `officeval_001` 至 `officeval_100`）。
- **两阶段门控 + 对称正负向惩罚公式（Section 4.3 & Appendix D.1）**：
  - 全库共计 **219 条可用性细则**（均 2.19 条/题）与 **2,009 条任务完成细则**（均 20.09 条/题）。
  - **第一阶段·可用性门控（Usability Rubric）**：检查格式合法（仅支持 `.docx/.xlsx/.xlsm/.pptx/.pdf`，拒收旧版 `.doc/.xls/.ppt`）、可正常打开、版面未严重损毁、保持可编辑性。任一条不通过即触发零分熔断：$U_t = \prod_{u \in \mathcal{U}_t} I_u \in \{0, 1\}$。
  - **第二阶段·以用户修复负担为中心的完成度评分**：正向需求按人工完成难度赋离散权 **$+1 / +3 / +5$**；**负向惩罚项**针对破坏原有排版、误改保留内容、栅格化可编辑对象等增加用户返工成本的损伤赋对称负权 **$-1 / -3 / -5$**。鉴于负向失效难以穷举，对原始累加分在 0 处截断防负分，再按最大正向总分归一化：
    $$\mathrm{Score}(t) = U_t \cdot \frac{\max\left(0, \sum_{c \in \mathcal{C}_t} w_c I_c\right)}{\sum_{c \in \mathcal{C}_t: w_c > 0} w_c}$$
- **四步迭代式判分器校准闭环（Appendix D.2–D.3）**：
  1. LLM 初拟细则 → 领域专家深度修订（剔除主观不可测项、平衡权重）；
  2. Coding Agent 编译初始代码 → 将细则与代码回喂做 LLM Reflection → 专家逐条审查逻辑、将模糊主观项改写为具体可观测属性后重新生成代码；
  3. **人工—代码分歧消解（Human–Code Discrepancy Resolution）**：专家对 Agent 真实产物逐条手工打分并与代码判分逐项对齐，把分歧归为四类根因定向修复——① 代码实现 Bug（改代码）、② 细则表述歧义（改细则）、③ 专家尺度漂移（校准人工标准）、④ 存在多种合理合法解法（扩充代码逻辑以接纳等价方案）；循环迭代直至人机高度一致。
- **评测框架安全与跨平台工程细节（GitHub 仓库，2026-12-02 更新）**：
  - 提交 ZIP 包在解压前强制通过安全校验（路径穿越、加密包、文件大小、文件数、压缩比防 ZIP 炸弹）；
  - 每个判分器在独立子进程中按超时与并发限制执行，输出原子化 JSON/CSV 报告；
  - 最新仓库支持 **94 题跨平台纯静态解析运行**，仅 **6 题**（`001, 021, 023, 024, 025, 039`）需在 Windows 上走串行化 Microsoft Office COM 通道（`007` 含 COM 路径但被 `COM_FORCED_NORMAL_VERIFIER_IDS` 强制静态模式；Linux/macOS 在 `auto` 模式下跳过这 6 题；注：早期项目网页文案仍记为 91/9，以仓库代码为准）。

## 3. 对评价数据集（Judge）的可借鉴经验

- **“可用性硬熔断 × 正负向用户修复成本加权”评分范式（`rubric`）**：把“能打开/可编辑/未损毁”独立成乘性门控 $U_t$，并显式设置 $-1/-3/-5$ 负向项惩罚“破坏既有排版/误改原内容”等增加人类返工成本的副作用（截断于 0 防负分爆炸），直接解决了传统正项累加对破坏性修改盲视的痛点。
- **四分类人工—代码分歧消解 SOP（`calibration` / `rule-based-quality`）**：将人机评分差异强制分流到“代码 Bug / 细则歧义 / 人工尺度不一致 / 合法等价解法未覆盖”四类闭环修复，是把主观 Rubric 编译为稳定、高对齐纯代码判分器的教科书级工艺。
- **工时与市场价双维价值加权榜（`question` / `calibration`）**：实验证明“均分榜首 ≠ 价值捕获榜首”（GLM-5.2 均分第一但 Qwen3.7-Plus 价值分第一），提示 Judge KB 在评估 Benchmark 业务价值与模型排序时，应引入任务工时/业务重要性权重，避免简单题刷高均值掩盖高价值长程题失分。
- **安全沙箱提交校验清单（`rule-based-quality`）**：ZIP 路径穿越/压缩比/加密前置检查 + 子进程隔离 + 跨平台 COM 降级显式披露，是面向第三方提交评测的工业级安全基线。

### 对闭环与校准的延伸启示

- **动作空间路由决定性能天花板**：同一模型在 OSWorld（Hybrid 77.58）与 OmegaUse-OfficeVal（Coding-Only 14.41 vs CUA-Only 0.78）上的剧烈反转说明，Auto-Research 在迭代 Agent Harness 时必须依据任务评估目标（过程态 vs 复杂文件交付物）自适应选择或路由代码执行与 GUI 视觉操作，切忌一刀切。
- **面向 ROI 的帕累托优化目标**：引入“成本/题 × 耗时/题 × 价值加权分”三维指标，可防止 Auto-Research 演化出靠暴力堆 Token 或极长耗时（如 MiniMax M3 耗时 2.28 h 却仅得 13.82 分）换取微弱提分的低效策略。

## 4. 原始资料与溯源

- 论文：[arXiv:2607.27155 — OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding](https://arxiv.org/abs/2607.27155)
- 项目主页与榜单：[omegause-officeval.github.io](https://omegause-officeval.github.io/)
- 数据集：[Hugging Face — baidu-frontier-research/OmegaUse-OfficeVal](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)
- 代码仓库：[baidu-frontier-research/OmegaUse-OfficeVal](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal)
- 原始收集表溯源：
  - [`Material-Collection/07-Cowork-和多轮交互-Benchmark.md`](../../Material-Collection/07-Cowork-和多轮交互-Benchmark.md)
