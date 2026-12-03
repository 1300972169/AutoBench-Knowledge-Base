---
object_type: SourceCard
id: src-specengineeringbench
title: "SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers"
short_name: "SpecEngineeringBench"
year: 2026
authors_or_org: "TokenWave AI, University of Tokyo et al. (Xingjian Wang, Jiaheng Liu, Ge Zhang et al.)"
source_type: benchmark
domains:
  - code
  - long-horizon
raw_categories:
  - "06-Code-Benchmark"
kb_target:
  - judge
  - builder
judge_dimensions:
  - question
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - difficulty-scaling
relevance_scores:
  judge: 5
  builder: 4
  autoresearch: 3
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2611.32973"
  code: "https://github.com/TokenWave-AI/SpecEngineeringBench"
  blog: "https://tokenwave-ai.github.io/SpecEngineeringBench-Page/"
  dataset: "https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench"
  social: ""
one_liner: "评估 Coding Agent 作为自主规格工程师（无 Issue/无定位线索，仅凭 PRD 在多缺陷真实 Python 仓库中造测试并定位根因）的双任务 Harbor 基准，揭示测试通过率/覆盖率（91.5%/80.5%）与真实缺陷检出率（26.4%）严重脱钩。"
status: active
ingested_at: "2026-12-03"
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

> **Agent 速览**：TokenWave AI 等团队提出的自主规格工程（Autonomous Specification Engineering）基准，包含来自 **78 个真实开源 Python 仓库**、**16 个应用领域**的 **100 个实例**，每个实例嵌入 **4–15 个共存真实缺陷**（共 **531 个缺陷记录**，仓库非文档源码中位数 80.4 kLOC）。核心颠覆在于**彻底移除 Issue 故障描述与目标文件/函数线索**，仅提供中性产品需求文档（PRD）、未修复仓库快照与断网 Docker 环境，拆分为 **Task 1（测试生成）** 与 **Task 2（缺陷发现与报告）** 两大独立评测任务。对 7 个前沿 Coding Agent 的实测揭示了核心盲区：**测试有效性（Head Pass Rate 91.47%）与变更覆盖率（CFG 80.48%）与真实缺陷暴露率（Fail-to-Pass 26.36%）严重脱钩**，且跨文件缺陷定位召回率暴跌至 **2.00%–7.84%**。

## 1. 核心问题与方法设计

既有代码测试与缺陷修复基准存在两项结构性捷径（Table 1）：（1）**预先指定审查范围**（如 TestEval、TestBench、TestGenEval、CLOVER、TestExplora、Active-SWE 直接给出目标函数、入口接口或审查文件），跳过“将产品需求映射到复杂代码实现”的核心难度；（2）**依赖 Issue 报告与单 Bug 假设**（如 SWE-bench、SWT-Bench、TDD-Bench Verified），直接泄露故障症状或堆栈信息。

SpecEngineeringBench 将每个实例形式化为四元组 $(r_i, d_i, e_i, B_i)$（未修复快照 $r_i$、英文 PRD 文档 $d_i$、隔离 Docker 运行时 $e_i$、共存真实缺陷集 $|B_i| \ge 4$），Agent 仅可见 $(r_i, d_i, e_i)$，在**无 Issue 描述、无位置提示、全仓库无限制探索**条件下完成两个相互独立评测的任务：
- **Task 1（Test Generation, $\pi_1$）**：基于 PRD 自主探索仓库并编写完整可执行的 Pytest 测试套件 $T_i$（强制同时涵盖 `unit_test`、`integration_test`、`acceptance_test` 三类测试，在 `/workspace/submission/test_cases.json` 注册精确 `pytest_nodeid`），禁止修改生产代码与依赖配置。
- **Task 2（Defect Discovery and Reporting, $\pi_2$）**：独立于 Task 1（不复用 Task 1 测试），在 $r_i$ 上主动编写并执行临时测试探针，向 `/workspace/submission/report.json` 输出结构化缺陷报告（含精确复现命令/脚本 `repro.sh`、原始日志证据，以及覆盖 **File / Function / 1-based Code Line** 三粒度的根因位置）。

## 2. 评测机制与验证设计（Judge 视角）

- **全确定性带外双快照执行验证（Out-of-Band Dual-Snapshot Verification）**：
  - 使用 **Harbor v0.23.0** 容器框架实现 Agent 镜像与独立 Verifier 镜像物理分离；已修复快照 $r_i^+$、参考补丁、缺陷标注与可执行覆盖行范围均仅对 Verifier 可见，且 **Harbor 使用 `nftables` 强制阻断 Agent 容器出网**（仅白名单放行模型 API 域名），严防外部泄露或作弊。
- **Task 1 四维执行指标（防“空跑高覆盖”幻觉）**：
  - **Head Pass Rate (HP)**：全实例合并计算的提交测试在**已修复快照 $r_i^+$** 上的通过率 $\frac{\sum |H_i|}{\sum |T_i|}$，衡量测试与正确实现的兼容性（过滤错误断言）。
  - **Fail-to-Pass Rate (F2P)**：按实例均值计算的**在缺陷快照 $r_i$ 上失败且在修复快照 $r_i^+$ 上通过**（并经双快照重复执行防 flakiness 确认）的测试比例 $\frac{1}{M}\sum \frac{|F_i|}{|T_i|}$，直接量化测试套件的**缺陷判别力**。
  - **Entry Coverage (EC)** 与 **Change-focused Coverage (CFG)**：在 $r_i^+$ 上计算测试套件行覆盖并集与“目标功能参考覆盖行 $E_i$”及“参考修复变更行 $\Delta_i$”的交集比例（均仅由 Verifier 持有）。
  - **Num**：平均提交测试用例数。
- **Task 2 多粒度定位与严格整 Bug 判定指标**：
  - 在 **File / Function（含模块级 `<module>`）/ Hunk（缺陷快照坐标系下容差 $\tau = 3$ 行，新增行取源锚点）** 三个粒度上分别计算实例平均的 **Localization Recall (LR)** 与 **Localization Precision (LP)**，既测查全又惩罚乱报。
  - **Distinct Bug Localization（整 Bug 完整定位率）**：单个 PR 对应一个真实 Bug，仅当报告**同时命中该 Bug 的全部参考文件、全部函数符号且超过 50% 参考编辑 Hunk** 时才计为定位成功，并分别统计单文件 Bug、跨文件 Bug 与“全实例全部 Bug 100% 定位”比例。
- **防漏评与零提交严谨记分（源码 `eval/specbench.py` 核实）**：
  - `specbench collect` 与 `specbench score --require-complete` 强校验 100 个实例完整性，防止丢弃崩溃 Trial 虚抬均分；
  - 针对三种无提交记录（`no_submission` / `empty-submission.json`）统一按全零计入 100 实例均值，且空提交不污染 pooled HP 分母；代码级复核 `HP * Num` 与逐条 `testcase_results` 中 `fixed_exit == 0` 的严格一致性。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **多缺陷真实预发布快照合成**：
  - 从 78 个开源 Python 仓库（涵盖 Database 17%、Software Dev 15%、Data Analysis 14%、Internet 10%、Security 8%、Multimedia 7% 等 16 大领域，仓库规模 1.9–1,966.1 kLOC，中位数 80.4 kLOC）筛选并聚合同一仓库的多个真实 PR 修复，构造单实例共存 **4–15 个真实缺陷**（4–5 缺陷 74 例、6–9 缺陷 24 例、10–15 缺陷 2 例；中位数 5 个缺陷、5 个参考文件、11.5 个编辑 Hunk）。
  - 缺陷类型覆盖 **3 大类 17 小类**：不完整功能实现（5 类，如缺失输入校验/数据处理不完整）、错误功能实现（7 类，如错误配置/错误正则/性能资源问题）与通用编程错误（5 类）。
- **中性 PRD 规格文档编写范式（Appendix C.1 实证）**：
  - 将 PR 修复背后的正确行为反向抽象为面向用户的中性产品规格文档（含 Purpose、User Interface & Interaction、按功能拆分的 User goal / Public entry point / Expected outcome / User-visible errors & constraints / Externally visible state change 以及 Non-Functional Requirements）。
  - 关键构造约束：**PRD 仅陈述“系统应当如何表现”及边界契约，严禁描述已知缺陷症状或指向内部具体源码文件/行号**，彻底阻断 Issue 线索泄漏。
- **Harbor 双镜像任务包架构**：每个实例拆为独立的 `task1/` 与 `task2/` Harbor 任务包，分别自带 `task.toml`、`instruction.md`、`environment/Dockerfile`（将未修复仓库挂载于 `/workspace/repo`、PRD 于 `/workspace/prd.md`）、`tests/test.sh` 与 `solution/solve.sh`，保障环境从源码构建且评测完全隔离。

## 4. 关键实验结论与局限 / 边界

- **跨 7 个前沿 Coding Agent 评测（Claude-Opus-5 / Sonnet-5 / Kimi-K3 / DeepSeek-V4.1-Flash / GLM-5.3 via Claude Code；GPT-6-Astra / GPT-5.6-Sol via Codex，均设 high reasoning effort、无时限）**：
  - **RQ1 — 测试有效性/覆盖率与缺陷检出严重脱钩（Table 3 & 4）**：7 模型均值 **HP = 91.47%**、**EC = 75.29%**、**CFG = 80.48%**，但 **F2P 仅 26.36%**！对 5 系统 500 次评测的 49,317 条注册测试逐条核查发现：**67.44% 的测试在缺陷版与修复版上均通过（完全未暴露缺陷）**，仅 24.17% 构成有效 F2P，8.39% 在修复版上失败；即便在 **80–100% 高变更覆盖率区间**，各模型 F2P 也仅 24.24%–37.82%。表现分化：GPT-5.6-Sol 用最精简套件（Num 32.91）获得最高 F2P **34.09%**，而 GPT-6-Astra 覆盖最高（CFG 87.01%，Num 162.62）但 F2P 为 27.56%。根因在于 Agent **将当前有缺陷的代码实现当作真值源（Implementation-as-Oracle）** 来写断言，而非以 PRD 规格作为 Oracle。
  - **RQ2 — 细粒度与跨文件多缺陷定位全面滑坡（Table 3 & 5）**：Task 2 平均定位召回率从文件级 **78.11%** 骤降至函数级 **51.29%**、Hunk 级 **51.88%**；整 Bug 完整定位率仅 **33.14%–49.04%**（最高 GPT-6-Astra 49.04%）。尤为严峻的是**跨文件 Bug 定位率仅 2.00%–7.84%**（对比单文件 Bug 40.63%–59.05%）；全部共存 Bug 均被找全的实例仅占 **4.00%–11.00%**（GPT-6-Astra 在找出至少 1 个 Bug 后，仍有 **83.00%** 的实例遗漏了其他共存缺陷，普遍存在“找到首个异常即提前停搜”）。
  - **RQ3 & RQ4 — 失效机制定量拆解**：
    - 不完整实现类缺陷（缺失输入校验、不完整输出/数据处理）是全模型共同盲区（即使文件找全，缺失输入校验仍有 95.65% 漏报函数、93.48% 漏报 Hunk）。
    - Task 1 测试构造失败根因：**Mock 配置错误（37.5%）**、**断言不匹配（31.6%）**、API/参数错误（22.8%）；Task 2 定位失败根因：**过早停止搜索（36.0%）**、证据利用不足（30.9%）、**依赖追踪截断（25.0%）**、把症状当根因（25.0%）及保守漏报以保精度（19.9%）。
  - **RQ5 — 自主造测试显著优于只跑现有测试（Table 7）**：对比 GPT-5.6-Sol 仅跑仓库既有测试 vs 按 PRD 自主编写测试，自主造测试使 File / Function / Hunk 定位召回分别提升 **+4.99 / +2.77 / +2.69 个百分点**（31% 实例函数召回提升、35% Hunk 召回提升），但伴随汇报量增加 15–16% 导致精确率微降（-2.74 / -1.60 / -3.25 pp）。
- **局限与边界**：
  1. **单语言与规模限制**：目前仅覆盖 Python 仓库共 100 个实例（另 14 个替换实例在论文发表时仍待补齐缺陷类型标注）。
  2. **Task 2 证据未做独立重放验证**：论文 Table 1 脚注坦承，虽然要求提交可执行证据，但当前评分核心基于报告的缺陷定位坐标匹配，未独立重放每份报告中的复现脚本。
  3. **依赖人工/参考修复作为真值上限**：仅能评测已被参考 PR 修复的记录缺陷，Agent 发现的 PRD 真实未记录缺陷（如附录 C.2 中在修复版也失败的 `Quoted dictionary keys`）可能被误计入 HP 惩罚或降低 LP。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **`rule-based-quality`（$s^{(4)}$ 严防“高通过率 + 高覆盖率 = 高质量测试”假象）**：
  - 证伪了仅用测试通过率（HP）或代码行覆盖率（EC/CFG）作为代码/测试类 Verifier 质量代理的常见误区——**高达 67.44% 的 Agent 写出的测试是“对错通吃”的无判别力空壳断言（Implementation-as-Oracle）**。
  - Judge KB 审查任何代码类评测脚本或生成测试时，必须强制执行**差分双快照判别校验（Fail-on-Buggy & Pass-on-Fixed 的 F2P 检查）**，而非只测正例通过或行覆盖。
- **`rule-based-quality`（网络隔离与完整性记分审计）**：Harbor `nftables` 出网阻断 + 独立 Verifier 镜像 + `specbench score --require-complete` 严禁跳过崩溃样本 + 区分无提交的 pooled 分母处理，是高可信执行类基准的工程标配。
- **`question`（$s^{(1)}$ 反线索泄漏检查）**：为软件工程题提供清晰审题标准——若题干自带堆栈、目标函数名或单 Bug 提示，实为“局部代码补全”而非真实规格验证。

### 对 Builder KB 的可迁移资产
- **`task-framing`（从“Issue 驱动”升级为“中性 PRD 规格驱动 + 多缺陷共存”）**：通过把多个真实 PR 聚合成单一预发布快照，并将预期行为重写为不泄露故障症状的标准化 PRD，可在同一真实仓库中大幅提升探索深度与防提前终止能力。
- **`difficulty-scaling`（跨文件耦合与不完整实现加权）**：单文件 Bug 已被前沿模型解决 41–59%，而**跨文件契约失配 Bug（召回仅 2–8%）**与**缺失校验/不完整处理类缺陷**是当前最具区分度的防饱和方向。
- **`ground-truth`（多粒度真值锚定）**：除回归测试 F2P 外，从参考 PR diff 自动导出 `File / Function / Hunk (τ=3)` 与可执行变更行 $\Delta_i$，构成多维度、抗刷分的复合确定性 Oracle。

### 对 Auto-Research 闭环的启示
- **对 AutoBench 自身 Builder 的警示（Spec-to-Oracle 漂移）**：若让 Coding Agent 为新造 Benchmark 自动编写 Verifier / 单元测试，Agent 有极高概率（近七成）直接照着当前实现写“自洽断言”而非依据需求规格写判别断言！因此 AutoBench 闭环中生成测试/Checker 时，必须将**需求规格（Spec）与参考缺陷/负例（Mutants / Defective Snapshots）**同时纳入校验，强制执行白盒正负例 F2P 契约门禁。

## 6. 原始资料与溯源

- 原始收集表：[06-Code-Benchmark.md](../../Benchmark-Collection/06-Code-Benchmark.md)（序号 1）
- 论文（arXiv）：https://arxiv.org/abs/2611.32973
- 代码与评分工具（`specbench`）：https://github.com/TokenWave-AI/SpecEngineeringBench
- 项目主页：https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face 数据集：https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
