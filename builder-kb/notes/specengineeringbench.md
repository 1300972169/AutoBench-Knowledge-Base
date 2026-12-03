---
object_type: ReadingNote
kb_type: builder
id: bnote-specengineeringbench
source_id: src-specengineeringbench
title: 'SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers'
short_name: SpecEngineeringBench
year: 2026
authors_or_org: TokenWave AI, University of Tokyo et al. (Xingjian Wang, Jiaheng Liu, Ge Zhang et al.)
source_type: benchmark
domains:
- code
- long-horizon
raw_categories:
- 06-Code-Benchmark
relevance: 4
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: https://arxiv.org/abs/2611.32973
  code: https://github.com/TokenWave-AI/SpecEngineeringBench
  blog: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
  dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
  social: ''
one_liner: 评估 Coding Agent 作为自主规格工程师（无 Issue/无定位线索，仅凭 PRD 在多缺陷真实 Python 仓库中造测试并定位根因）的双任务 Harbor 基准，揭示测试通过率/覆盖率（91.5%/80.5%）与真实缺陷检出率（26.4%）严重脱钩。
status: active
ingested_at: '2026-12-03'
primary_stage: task-framing
builder_stages:
- task-framing
- env-runtime
- ground-truth
- difficulty-scaling
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

> **论文总览**：TokenWave AI 等团队提出的自主规格工程（Autonomous Specification Engineering）基准，包含来自 **78 个真实开源 Python 仓库**、**16 个应用领域**的 **100 个实例**，每个实例嵌入 **4–15 个共存真实缺陷**（共 **531 个缺陷记录**，仓库非文档源码中位数 80.4 kLOC）。核心颠覆在于**彻底移除 Issue 故障描述与目标文件/函数线索**，仅提供中性产品需求文档（PRD）、未修复仓库快照与断网 Docker 环境，拆分为 **Task 1（测试生成）** 与 **Task 2（缺陷发现与报告）** 两大独立评测任务。对 7 个前沿 Coding Agent 的实测揭示了核心盲区：**测试有效性（Head Pass Rate 91.47%）与变更覆盖率（CFG 80.48%）与真实缺陷暴露率（Fail-to-Pass 26.36%）严重脱钩**，且跨文件缺陷定位召回率暴跌至 **2.00%–7.84%**。

## 1. 论文 / 工作总览

既有代码测试与缺陷修复基准存在两项结构性捷径（Table 1）：（1）**预先指定审查范围**（如 TestEval、TestBench、TestGenEval、CLOVER、TestExplora、Active-SWE 直接给出目标函数、入口接口或审查文件），跳过“将产品需求映射到复杂代码实现”的核心难度；（2）**依赖 Issue 报告与单 Bug 假设**（如 SWE-bench、SWT-Bench、TDD-Bench Verified），直接泄露故障症状或堆栈信息。

SpecEngineeringBench 将每个实例形式化为四元组 $(r_i, d_i, e_i, B_i)$（未修复快照 $r_i$、英文 PRD 文档 $d_i$、隔离 Docker 运行时 $e_i$、共存真实缺陷集 $|B_i| \ge 4$），Agent 仅可见 $(r_i, d_i, e_i)$，在**无 Issue 描述、无位置提示、全仓库无限制探索**条件下完成两个相互独立评测的任务：
- **Task 1（Test Generation, $\pi_1$）**：基于 PRD 自主探索仓库并编写完整可执行的 Pytest 测试套件 $T_i$（强制同时涵盖 `unit_test`、`integration_test`、`acceptance_test` 三类测试，在 `/workspace/submission/test_cases.json` 注册精确 `pytest_nodeid`），禁止修改生产代码与依赖配置。
- **Task 2（Defect Discovery and Reporting, $\pi_2$）**：独立于 Task 1（不复用 Task 1 测试），在 $r_i$ 上主动编写并执行临时测试探针，向 `/workspace/submission/report.json` 输出结构化缺陷报告（含精确复现命令/脚本 `repro.sh`、原始日志证据，以及覆盖 **File / Function / 1-based Code Line** 三粒度的根因位置）。

### 关键实验结论与局限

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

## 2. 任务、环境与数据构造机制

- **多缺陷真实预发布快照合成**：
  - 从 78 个开源 Python 仓库（涵盖 Database 17%、Software Dev 15%、Data Analysis 14%、Internet 10%、Security 8%、Multimedia 7% 等 16 大领域，仓库规模 1.9–1,966.1 kLOC，中位数 80.4 kLOC）筛选并聚合同一仓库的多个真实 PR 修复，构造单实例共存 **4–15 个真实缺陷**（4–5 缺陷 74 例、6–9 缺陷 24 例、10–15 缺陷 2 例；中位数 5 个缺陷、5 个参考文件、11.5 个编辑 Hunk）。
  - 缺陷类型覆盖 **3 大类 17 小类**：不完整功能实现（5 类，如缺失输入校验/数据处理不完整）、错误功能实现（7 类，如错误配置/错误正则/性能资源问题）与通用编程错误（5 类）。
- **中性 PRD 规格文档编写范式（Appendix C.1 实证）**：
  - 将 PR 修复背后的正确行为反向抽象为面向用户的中性产品规格文档（含 Purpose、User Interface & Interaction、按功能拆分的 User goal / Public entry point / Expected outcome / User-visible errors & constraints / Externally visible state change 以及 Non-Functional Requirements）。
  - 关键构造约束：**PRD 仅陈述“系统应当如何表现”及边界契约，严禁描述已知缺陷症状或指向内部具体源码文件/行号**，彻底阻断 Issue 线索泄漏。
- **Harbor 双镜像任务包架构**：每个实例拆为独立的 `task1/` 与 `task2/` Harbor 任务包，分别自带 `task.toml`、`instruction.md`、`environment/Dockerfile`（将未修复仓库挂载于 `/workspace/repo`、PRD 于 `/workspace/prd.md`）、`tests/test.sh` 与 `solution/solve.sh`，保障环境从源码构建且评测完全隔离。

## 3. 对建造数据集（Builder）的可借鉴经验

- **`task-framing`（从“Issue 驱动”升级为“中性 PRD 规格驱动 + 多缺陷共存”）**：通过把多个真实 PR 聚合成单一预发布快照，并将预期行为重写为不泄露故障症状的标准化 PRD，可在同一真实仓库中大幅提升探索深度与防提前终止能力。
- **`difficulty-scaling`（跨文件耦合与不完整实现加权）**：单文件 Bug 已被前沿模型解决 41–59%，而**跨文件契约失配 Bug（召回仅 2–8%）**与**缺失校验/不完整处理类缺陷**是当前最具区分度的防饱和方向。
- **`ground-truth`（多粒度真值锚定）**：除回归测试 F2P 外，从参考 PR diff 自动导出 `File / Function / Hunk (τ=3)` 与可执行变更行 $\Delta_i$，构成多维度、抗刷分的复合确定性 Oracle。

### 对闭环与演化的延伸启示

- **对 AutoBench 自身 Builder 的警示（Spec-to-Oracle 漂移）**：若让 Coding Agent 为新造 Benchmark 自动编写 Verifier / 单元测试，Agent 有极高概率（近七成）直接照着当前实现写“自洽断言”而非依据需求规格写判别断言！因此 AutoBench 闭环中生成测试/Checker 时，必须将**需求规格（Spec）与参考缺陷/负例（Mutants / Defective Snapshots）**同时纳入校验，强制执行白盒正负例 F2P 契约门禁。

## 4. 原始资料与溯源

- 原始收集表：[06-Code-Benchmark.md](../../Material-Collection/06-Code-Benchmark.md)（序号 1）
- 论文（arXiv）：https://arxiv.org/abs/2611.32973
- 代码与评分工具（`specbench`）：https://github.com/TokenWave-AI/SpecEngineeringBench
- 项目主页：https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face 数据集：https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
