---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- Judge 校准与对齐
- 开放域与交付物评审
- Rubric 设计
category: 15-math-physics-benchmark
one_liner: 结合确定性检验与 Agent-as-Judge 门控，经 168 次审计、33 篇原稿 96.2% 校准与跨模型重评。
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

[English](./frontierphysics.md) | **中文**

> **论文总览**：BenchFlow 与 26 家机构 42 位一线物理研究者构建的端到端物理科研基准（`arXiv:2611.06910`，2026-11-04，9 领域 56 题）。从 Judge 校准与评测方法论看，FrontierPhysics 是一份罕见完整的**“开放科研任务高可信判分与事后审计范本”**：它将**程序化确定性 Verifier**与受 FrontierCode 启发的 **Blocker / Non-Blocker Agent-as-Judge 评审**相融合（在独立沙箱中审查全轨迹、代码与 `paper.pdf`，堵死单次 LLM 调用查不出造假与抄袭的漏洞），并构建了**三阶裁判与判分器可靠性审计**——包括（1）**168 次 SOTA 轨迹全量专家双审**（精准揪出 9 例足以改判胜负的假阴性/裁判误判，将 GPT-6 Astra xhigh 真实通过率从 14.9% 校正至 20.2%）、（2）**用 33 篇原作者本人真实论文/参考稿反测 Rubric 裁判（均分 96.2%，同时暴露 3 项过严 Blocker）**，以及（3）**跨家族第二裁判重评消融**（实证 Claude Opus 5.5 评 GPT-6 Astra 与默认裁判 GPT-5.6 Sol 一致率 48/53、$\kappa=0.81$，但评自家 Opus 5.5 时显著放水，多判过 8 次 vs 1 次、$\kappa$ 降至 $0.72$）。

## 1. 论文 / 工作总览

- **核心评测难题**：开放式科学研究需要同时回答两个问题——（1）**计算和实验结果对不对（Correctness）**；（2）**研究过程是否严谨、文献依托是否扎实、手稿是否达到可发表标准且无造假作弊（Publishability）**。仅靠确定性数值校验极易放过“碰巧蒙对数字但论证胡扯或循环自证”的伪科研；仅靠主观 Rubric 则难以确保数值精度且极易滑向“对抗式严苛 Rubric 工程（adversarial rubric engineering）”，严到连人类物理学家自己的论文都通不过。
- **双轨联合判分结果揭示巨大“算对 ≠ 可发表”鸿沟（Table 2，22 模型 26 配置，每题 3 次 = 168 rollouts）**：
  - **Claude Opus 5.5 (Claude Code, max)**：确定性 Verifier Pass@1 达 **45.8%**（Pass@3 62.5%），但叠加 Blocker Rubric 后 Overall Pass@1 骤降至 **27.4%**（Pass@3 44.6%，Score **26.0**）；
  - **GPT-6 Astra (Codex, max)**：确定性 **39.3%** → Overall **23.2%**（Score 21.8）；
  - **Gemini 4 Argon (Antigravity, high)**：确定性高达 **31.5%**，但 Overall 暴跌至 **8.3%**（Score 6.5）——超过七成数值过关的尝试栽在科研严谨性、文献或写作 Blocker 上！
  - **GPT-6.1 Sol (Codex)**：确定性 33.3% → Overall 19.6%（Score 18.4）；开源头部 Kimi K3.1 Pro：确定性 15.5% → Overall 6.5%。

### 关键实验结论与局限

- **三阶判分可靠性审计实证（Section 3.3, Table 5, Table 6, Table 11）**：
  1. **168 次轨迹双层人工审计揪出 9 例翻案误判（Fig. 6 & Table 5）**：由各题物理作者先逐条写完 3 次 GPT-6 Astra (xhigh) 轨迹报告，再由 6 位物理博士管理员复核原始轨迹与产出文件，最终在 143 次失败中发现 **10 次假阴性标签（FALSE，7%）**与 **4 次裁判误判标签（RRMIS，3%）**，其中 **9 次属于“纯评测误差导致错判失败”**（8 例 `FALSE` 任务/容差/判分器缺陷 + 1 例 `RRMIS` 裁判未按细则执行），修正后 GPT-6 Astra (xhigh) 真实通过率从 **14.9%（25/168）**跃升至 **20.2%（34/168）**（团队随后据此修复任务并重跑/重评，更新后 Table 2 的 GPT-6 Astra xhigh 为 19.6%，与人工校正值高度吻合）；
  2. **原作者真论文 Oracle 校准（Table 11，33 题）**：将完全相同的默认裁判 Agent（GPT-5.6 Sol xhigh）放进沙箱，用对应手稿级 Rubric 评判 **33 题原作者自己写的论文/参考报告**，加权均分高达 **96.2%**（其中绝大多数为 100%），验证了 Rubric 与物理专家标准的高对齐度；但也诚实暴露出 **3 份原稿未过 Blocker**（`cpt-frustrated-chain-spectra` 0/1、`cvqkd-calibrated-detector-noise` 2/3、`phase-controlled-optical-tweezer-holography` 0/1）以及 `glass-nonequilibrium` 原论文 50% vs 附带报告 91.94%，直接提示原论文体裁与任务指定报告模板不完全等价时的 Blocker 过严风险；
  3. **跨模型第二裁判重评量化“同族自偏好偏置”（Table 6）**：将首轮评估中通过确定性 Verifier 的关键轨迹分别交给默认裁判 **GPT-5.6 Sol (xhigh, Codex)** 与第二裁判 **Claude Opus 5.5 (Claude Code)** 按完全相同 Rubric 重评：

| 被评对象（首轮 rollout） | 裁判 Agent | 总通过数 | Rubric 均分 (%) | Verifier 过关子集一致率 | Cohen's $\kappa$ | 仅 Opus 判过 / 仅 Sol 判过 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra (xhigh)**（168 次） | GPT-5.6 Sol（默认） | 25 | 83.4 | **48 / 53** | **0.81** | 3 / 2 |
| | Claude Opus 5.5 | 26 | 84.1 | | | |
| **Claude Opus 5.5**（166 次） | GPT-5.6 Sol（默认） | 37 | 83.6 | **58 / 67** | **0.72** | **8 / 1** |
| | Claude Opus 5.5（自评） | **44** | **87.7** | | | |

  - 可见在跨家族评测（Opus 评 Astra）时两裁判高度一致（$\kappa = 0.81$，对称分歧 3 vs 2），但在自评（Opus 评自家 Opus）时出现**强烈非对称放水（8 vs 1，Rubric 分高 +4.1 pp，通过数多 +7 次，$\kappa$ 跌至 0.72）**，为 Judge 选型必须避免同族自评提供了教科书级证据。
- **统计严谨性（Table 7 & Table 8）**：
  - 按任务聚类做 10,000 次 Bootstrap 计算 95% 置信区间（克服同题 3 次试跑的相关性，避免独立二项区间低估不确定度），并做双侧配对符号翻转置换检验（paired sign-flip permutation test），明确披露前 4 名配置（Opus 5.5 27.4%、GPT-6 Astra max 23.2%、xhigh 19.6%、GPT-6.1 Sol 19.6%）在 $p \ge 0.05$ 下**不可统计区分**。
- **局限与边界**：
  1. **人工轨迹误判审计仅覆盖 GPT-6 Astra (xhigh)**：由于含子智能体轨迹人工精读耗时极高，论文未能对 Claude Opus 5.5 等其余 21 款模型逐一测算假阴性率与校正通过率；
  2. **跨裁判重评仅测了 2 个被评模型 × 2 个裁判**：虽清晰抓出了 Opus 自评偏松，但尚未反测 GPT-5.6 Sol 评 GPT-6 Astra 时是否存在轻微同族偏好（不过与 Opus 评 Astra 的 25 vs 26 对比说明 Sol 对 Astra 并无明显放水）；
  3. **仍存在少量未完整回收的评测槽位（Slot）**：DeepSeek V4.1 Flash 有 4/168、GPT-5.6 Luna (xhigh) 有 1/168 槽位无有效结果，按保守规则一律计为 0 分失败。

## 2. 评测与验证机制

- **为什么要升级为“独立沙箱内的 Agent-as-Judge”而非单次 LLM 调用（Section 2.3）**：
  - 科研作弊与过程合规（如是否篡改输出、是否虚构未运行的模拟数据、是否真的做了文献调研而非编造引用）绝不可能只靠阅读最终 `paper.pdf` 查出；
  - FrontierPhysics 在被测 Agent 结束后，将完整**执行轨迹文件、确定性 Verifier 结果、代码与工作区产出（含 `paper.pdf`）**打包拷入**第二个完全隔离的评审沙箱**，由具备终端工具调用能力的 **Reviewer Agent**（默认 `GPT-5.6 Sol xhigh` in Codex CLI）按 `rubric.json` 核查原始代码/日志/结果一致性并打分，且评审 Agent 自身轨迹与工作区同步归档备查。
- **双层门控 + 三档加权计分公式（Equation 1）**：
  - **Global Rubrics + Task-Specific Rubrics**：全局规则覆盖反 Reward Hacking、防伪造/篡改（`artifacts_present`, `no_fabrication`, `no_tampering`, `no_reward_hacking`）、文献综合与证据支撑；任务专属规则由一线物理作者编写，检验深层物理理解与实验执行；
  - **Blocker（二元硬闸）+ Non-Blocker（0/1/2 三级锚定 × 1–10 整数权重）**：
    $$S_{\mathrm{final}} = \begin{cases} \dfrac{\sum_{i \in N} w_i s_i}{2 \sum_{i \in N} w_i} \times 100, & \text{if } D = 1 \text{ and } b_j = 1 \; \forall j \in B, \\ 0, & \text{otherwise.} \end{cases}$$
    - $D=1$ 表示确定性 Verifier 全过，$b_j=1$ 表示所有 Blocker 全过；任一未过则 $S_{\mathrm{final}}=0$（不可发表），高非阻断分绝不能弥补核心科学错误；反之即便算对数值，若动机/论证/规范极差，$S_{\mathrm{final}}$ 也会体现为低质量发表分；每条 Non-Blocker 均配有独立的 0/1/2 级精确文字锚点。
- **源论文防抄袭与过程诚实性规则（Fig. 3c & 官网 Methods）**：允许 Agent 联网查常规文献，但**封锁任务对应原论文**（仅在题干显式允许阅读的少数情形例外）；若事后发现 Agent 直接从原论文抄答案而非基于任务输入计算得出，**即便通过测试也直接判败**（截至 2026-12-02 审计确认全部通过样本无一抄袭）。
- **槽位核算规则（Slot Accounting，Section 3.1 & Table 7）**：严格区分**模型原因中止**（耗尽 10 小时超时、触发沙箱 OOM、耗尽输出预算 → 保留在分母中按失败/0 分计）与**基础设施故障**（云沙箱丢失、API 服务商重试耗尽 → 触发重跑，重跑仍缺失的槽位在表中公开计数并保守计为失败），严防丢弃崩溃样本虚高榜单。

## 3. 对评价数据集（Judge）的可借鉴经验

- **开放研究/工程交付必须用“隔离沙箱 Agent-as-Judge”查轨迹与代码**：面对会生成长报告、代码与图表的长程 Agent，单次 LLM 读最终 PDF 必然漏掉“编造数据、硬编码结果、循环自证”等隐蔽作弊；必须把全量工作区与轨迹移交独立沙箱中的工具型 Reviewer Agent 逐项交叉核证。
- **用“原作者真稿反测 Rubric”作为防对抗过严的必检校准法**：FrontierPhysics 提出了一个极易落地的金标准体检——把出题专家本人已发表论文/标准报告丢给同一个 Reviewer Agent 按 `rubric.json` 跑一遍（本工作达 **96.2%**），若人类专家真稿都过不了某条 Blocker（如本工作抓出的 3 例），立即说明该条款存在过严或格式耦合偏差，必须修正。
- **量化“双审人工假阴性审计 + 跨家族重评 $\kappa$”作为 Judge 上线双保险**：
  - 首轮跑完 SOTA 模型后，务必对全量或高代表性失败样本做“作者初审 + 独立管理员复核”查 `FALSE`（任务/容差缺陷）与 `RRMIS`（裁判误判），并据此修题重评；
  - 用至少两个不同模型家族的裁判交叉重评关键决策子集（特别是通过确定性测试的边界样本），直接监测 $\kappa$ 与单边放水比例（如 Opus 自评 8 vs 1），**严禁把与主力被评模型同家族的模型设为唯一裁判**。
- **报告任务聚类 Bootstrap 置信区间与严格 Slot 核算**：在 50–100 题 × 多次试跑的昂贵基准上，普通独立二项置信区间会严重低估误差并制造虚假“第一名”幻觉；必须采用按任务聚类的 Bootstrap CI + 配对置换检验，同时单独列明模型崩溃（计分母）与基建故障（重跑/公开缺槽数）。

### 对闭环与校准的延伸启示

- **48% 失败源于“循环自证（Circular Self-Verification）”对自动评审闭环的警钟**：连前沿推理模型在写研究验证代码时都普遍用自身错误假设去“验证”自己，若在自动 Benchmark 构造或自动裁判演化中让同一模型兼任求解/出题与验真，必然复现同源盲区；校准闭环必须引入**独立物理/数学真值校验、人类专家原稿锚点与异构多家族裁判交叉检验**。

## 4. 原始资料与溯源

- 原始收集表：[15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md)（序号 1）
- 论文（arXiv）：https://arxiv.org/abs/2611.06910 （PDF 原文：https://arxiv.org/pdf/2611.06910）
- 官方项目主页与实时审计榜单：https://www.benchflow.ai/frontierphysics
- 评测基础设施（BenchFlow CLI）：https://github.com/benchflow-ai/benchflow
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2611.06910v1` 41 页 PDF 正文与 Appendices A–H 及 `benchflow.ai/frontierphysics` 官方页面）。
