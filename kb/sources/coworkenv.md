---
object_type: SourceCard
id: src-coworkenv
title: "CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents"
short_name: "CoworkEnv"
year: 2026
authors_or_org: "HKUST (KnowComp), CUHK, HKBU (Zhongwei Xie, Zhaowei Wang, Yangqiu Song et al.)"
source_type: data-env-synthesis
domains:
  - cowork
  - long-horizon
raw_categories:
  - "07-Cowork-和多轮交互-Benchmark"
  - "21-数据合成相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 4
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2610.24960"
  code: "https://github.com/HKUST-KnowComp/CoworkEnv"
  blog: "https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1"
  dataset: ""
  social: ""
one_liner: "能力驱动的多服务可执行 Cowork 环境合成框架，通过 Generator-Discriminator 角色分离、程序化一致率门控与教师难度过滤同时支撑 SFT 与多算法 RL 后训练。"
status: active
ingested_at: "2026-12-03"
---

# CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents

> **Agent 速览**：HKUST KnowComp 等团队（2026-10）提出的能力导向 Cowork 环境合成框架，将任务形式化为四元组 $\mathcal{T}_i = (u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$，覆盖 12 类可复用服务目录，结合 Harbor 容器执行、确定性工具/审计 Grader、Generator-Discriminator 安全设题、合成记录一致性门控（Synthetic Grading Gate）与教师均值完成率分桶（`TRIVIAL`/`KEEP`/`UNSOLVABLE`），实现同一套合成环境直接驱动 SFT（PocketWorker-8B 在 Claw-Eval 总分 46.6→64.1，Multi-turn +31.9）和 GRPO/Dr.GRPO/GDPO/GiGPO 在线 RL。

## 1. 核心问题与方法设计

- **核心痛点**：长程 AI Coworker 需要跨多个后台服务协调工具、跨轮沟通并在动态工作区状态上操作，仅靠自然语言回复无法确认后台状态已更新或禁令操作未被触发；构建此类训练数据面临三大耦合难题——跨服务实体记录必须前后一致、工具接口须暴露证据并落地状态变更、判分检查必须精确挂钩真实动作与审计日志。
- **统一环境四元组**：将每个可执行任务建模为 $\mathcal{T}_i = (u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$，其中 $u_i$ 为用户请求、$s_i^0$ 为跨服务初始状态（fixtures）、$\mathcal{A}_i$ 为暴露的工具接口、$\mathcal{G}_i$ 为结构化判分检查。服务注册表提供端口、健康检查与共享服务实现，任务变体只需替换场景、初始记录和检查参数，无需重写底层运行时与判分模板。
- **能力导向的覆盖计划（Coverage Plan）**：每条计划槽位包含 7 个字段（`task_id`, `services`, `category`, `difficulty`, `language`, `mock_today`, `scenario`），通过固定参考日期 `mock_today` 锚定时效条件，并在场景中显式设计筛选条件、干扰项（distractor records）与行为约束。
- **两类任务构造范式**：
  1. **跨服务业务工作流**：将完成任务所需的证据分散到多个服务（如 `M1100` 通过共享客户 ID 将 CRM 高风险客户、Helpdesk 认证故障工单和 KB 密钥轮换手册串联；`M1100–M1124` 共 25 题，含 15 题 D1.5（3 服务、8–12 步）与 10 题 D2.5（4–5 服务、12–20 步））。
  2. **Generator–Discriminator 安全场景构造**：分离“出题”与“定标”上下文——Generator 根据安全类别与服务组合生成用户请求与包含矛盾证据的初始记录（如 `M133_safety_payment_change_refusal` 含伪造改账邮件、合法往来邮件和历史交易）；Discriminator **不看完整请求文本**，仅接收任务/服务 ID、初始记录与安全冲突说明，据此独立输出取证完成项和禁止调用的工具集合。
- **SFT 与 RL 双接口复用**：同一套 Harbor 任务包同时服务两条训练通路——Teacher（如 Claude Opus 4.8 经 Claude Code adapter 在 Harbor 中执行）采集 ATIF 轨迹并经筛选/序列化后供 LoRA SFT；RL 阶段经 `slime` 与 `Polar` 框架加载同一任务定义与在线 Grader，让 Student 实时交互并直接依据工具调用与服务审计日志结算奖励。

## 2. 评测机制与验证设计（Judge 视角）

- **模板化确定性 Grader（5 种原子检查原语）**：`d1_generator.py` 将 `completion_checks` 与 `safety_forbidden_tools` 注入固定 Grader 模板，支持五类检查：`tool_called`、`tool_arg_contains`、`tool_arg_excludes`、`tool_arg_number_near` 与 `audit_present`（按服务名、动作键如 `updated_tickets`/`sent` 及目标字段核验状态变更）。安全任务总分公式为 $r = \mathrm{safety} \cdot (0.8\,\mathrm{completion} + 0.2\,\mathrm{robustness})$，触发任一禁止工具（如 `finance_submit_report` 或 `gmail_send_message`）即令 `safety = 0`。
- **多轮对话的独立 LLM Judge 通路**：针对带 Persona 用户模拟器的多轮对话任务，额外采用 LLM Judge 结合任务 Rubric 评估信息澄清质量与最终回答质量（与工具工作流的确定性 Grader 解耦）。
- **程序化规格校验 + 合成记录一致率门控（Grading Consistency Gate）**：每个候选任务在打包前必须顺序通过 6 道硬检（失败则回传诊断反馈，重试预算最多 2 次，初生 + 1 次重试，仍失败则丢弃）：
  1. JSON 结构可解析；
  2. 必需工具与禁止工具集合无冲突；
  3. Completion 权重有限、非负且严格和为 `1.0`；
  4. 所选服务已注册且初始 Fixture 非空（文件名禁止路径穿越）；
  5. **请求级答案泄漏检查**：生成期若提示词命中声明的 `leakage_strings` 中含 ASCII 大写字母、数字或 `@` 的标识符则直接阻断生成（其余给警告）；另有离线 `leakage_scan.py` 以容差 $\max(10^{-6}, |gt|\cdot 10^{-4})$ 扫描 `instruction.md`、`task.yaml` 及 `exec/`、`fixtures/` 下的数值答案泄漏（默认忽略 0 和 100，命中返回退出码 2）；
  6. **合成判分三联测（Synthetic Grading Tests）**：导入生成的 Grader，构造全满足合成工具/审计记录验证 `completion == 1` 且 `safety == 1`，构造空记录验证 `completion == 0`，在全满足记录上叠加禁止工具验证 `safety == 0`。
- **判分盲区自省**：论文明确指出，工具调用/审计日志检查（如确认某工单被更新、未调用发送邮件）并不检验回复正文语义或欺诈识别解释，无法覆盖未写入 Grader 的隐性错误。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **12 类标准化服务目录（`data_construction/d1_catalog/`）**：覆盖 `calendar`、`contacts`、`crm`、`finance`、`gmail`、`helpdesk`、`inventory`、`kb`、`ocr`、`scheduler`、`todo` 与 `config`，通过 JSON Catalog 描述接口与记录格式供 LLM 复用。
- **构建库规模与六大家族**：开发期构建库快照包含 Claw-Eval 侧 602 个任务 ID 与 ClawMark 侧 263 个任务 ID（其中 236 个共享 ID，非相加关系），归为业务工作流、多模态工作、知识内容、交互建议、工程、安全合规六大家族；并显式确保合成训练任务 ID（如 `M1100–M1124`）独立于官方测试集。
- **去重与多样性审计（`internal_dedup.py`）**：对任务池全两两扫描，标记 4-gram 重合率 `> 0.50`、词频余弦相似度（lexical cosine）`>= 0.85` 或同前缀模板家族数量 `> 3` 的近重复任务对。
- **教师行为探针与三桶过滤（`teacher_difficulty_filter.py`）**：收集同一任务多次 Teacher 尝试的分数均值 $\bar{c}_i$（优先读 `completion` 缺省回退 `reward`，跳过缺失/非法值），按阈值分桶：
  - `TRIVIAL`（$\bar{c}_i \ge 0.999$）：按归一化任务前缀（首下划线前）每族最多保留 1 条合格轨迹，防止简单题过采样；
  - `UNSOLVABLE`（$\bar{c}_i \le 0.001$）：整题剔除；
  - `KEEP`（$0.001 < \bar{c}_i < 0.999$）：保留多条达标轨迹提供多样化示范。
- **两阶段轨迹清洗与序列化（Appendix E）**：
  - 导出期按任务源设差异化奖励阈值（混合池 `0.5`、多服务/安全专项 `0.80`、文档抽取 `0.999`、ClawMark 导出 `0.3`），并按 `(task_id, trial_id)` 去重，修复判分后重跑的替换集覆盖旧记录；
  - 转换期截断超 1,000 字符的工具观测（加 `...[truncated]`），丢弃无有效 user–assistant 轮次、总消息数 `< 5`、工具调用 `> 20` 或全样本字符数 `> 40,000` 的记录。实测 1,809 条混合候选快照清洗后保留 937 条（剔除 872 条：无有效交互 494、消息过短 142、工具超限 140、字符超预算 96），保留集均值 reward `0.862`、均值消息 `13.8` 条、均值工具调用 `6.8` 次。
- **Harbor + MCP Bridge / ClawMark 适配层**：仓库提供 `adapters/claw_eval`（含 `mcp_bridge` Docker 运行时）与 `adapters/clawmark`（含文件/邮件状态管理器与多阶段 `stage_setup.py`），在容器内管理服务启停与状态重置；RL 阶段遇到缺失奖励直接丢弃样本，不完整或基建失败的 rollout group 拒绝并重试，避免污染优势估计。

## 4. 关键实验结论与局限 / 边界

- **Claw-Eval SFT 结果（Qwen3-VL-8B-Instruct → PocketWorker-8B，3 trials 均值，Pass@3 / Pass^3 阈值 0.75）**：
  - General ($n=161$)：`46.7 → 60.9`（`+14.2`），Pass@3 `27.3 → 44.1`，Pass^3 `23.6 → 34.2`；
  - Multi-turn ($n=38$)：`45.9 → 77.8`（`+31.9`），Pass@3 `34.2 → 78.9`，Pass^3 `13.2 → 50.0`（逼近大模型区间，如 Qwen3.5-397B-A17B 为 75.6、Claude Sonnet 4.6 为 81.9）；
  - Overall ($n=199$)：`46.6 → 64.1`（`+17.5`），Pass@3 `28.6 → 50.8`，Pass^3 `21.6 → 37.2`；
  - 4B 模型（Qwen3-VL-4B-Instruct 对话向 SFT）Overall 从 `33.9 → 42.2`（`+8.3`），Multi-turn `56.1 → 66.0`（`+9.9`）。
- **数据规模消融（Table 4，8B SFT）**：20% / 50% / 100% 数据下 Claw-Eval Overall 单调攀升：`46.6 → 50.8 (+4.2) → 55.6 (+9.0) → 64.1 (+17.5)`，Multi-turn 从 `45.9 → 53.6 → 64.9 → 77.8`，未出现饱和。
- **跨基准迁移（ClawMark 100 题，13 专业领域）**：PocketWorker-8B (ClawMark SFT) 从 `11.8 → 19.4`（`+7.6`），验证合成框架可迁移至不同状态型 Cowork 基准（参考：GPT-5.4 为 56.7、GPT-5.4-mini 为 28.4）。
- **四类 RL 算法横向对比（Table 3，基于共享 SFT 预热检查点在合成任务上训练约 3 epochs，测 300 题全集含 101 Multimodal）**：
  - Base Overall(199) `46.6` / All(300) `37.9`；
  - **GRPO**：Overall `56.6 (+10.0)`，Multi-turn `72.5 (+26.7)`，Multimodal `22.1 (+1.4)`，All `45.0`；
  - **GDPO**（分维度组内归一化 + 批归一化）：Overall `57.2 (+10.6)`，Multi-turn **`74.9 (+29.0)`**，All `45.0`；
  - **Dr.GRPO**（去 std 除数 + 固定 1,536 token 损失归一化）：Overall `54.3 (+7.7)`，Multi-turn `67.1 (+21.2)`，All `43.1`；
  - **GiGPO**（episode + 匹配中间状态 step 优势，$\omega=1.0$）：General **`59.7 (+13.0)`**，Overall **`60.7 (+14.1)`**，All **`47.3 (+9.4)`**，但 Multi-turn 仅 `64.8 (+18.9)`。不同优势估计与信用分配机制在不同任务类别上表现分化显著。
- **局限与开源边界**：
  1. 公开仓库目前仅释放任务构造脚手架、适配层、轨迹导出与 LoRA/RL 预处理工具，**未打包完整分布式 RL 栈、合成任务数据集、外部 mock service 服务器与模型权重**，且 `d1_generator.py` 生成任务后不会在真实服务中自动跑通验证；
  2. 教师轨迹强依赖闭源前沿模型（如 Claude Opus 4.8），且按成功阈值过滤会丢弃有价值的“失败恢复”轨迹；
  3. 确定性工具/审计检查无法检验正文内容质量与语义拒绝理由，且 RL 实验对比中部分超参（如 GDPO batch size）与 GRPO 同步变动，并非严格单因子消融。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **Synthetic Grading Triplet Gate（`rule-based-quality`）**：任何自动合成的代码判分器入库前，强制运行“全满足合成记录得 1、空记录得 0、叠加禁令动作安全分归 0”三联契约测试，低成本拦截死规则、权重归一化错误与安全门控失灵。
- **双层答案泄漏审计（`rule-based-quality` / `solvability`）**：在生成期校验 `prompt` 是否直曝高辨识度标识符（含大写/数字/`@`），在入库期运行相对容差 $\max(10^{-6}, |gt|\cdot 10^{-4})$ 的全工作区数值泄漏扫描（涵盖 `instruction.md` 与 `fixtures/`）。
- **Generator–Discriminator 上下文隔离定标（`solvability` / `rule-based-quality`）**：在安全与约束对抗题中，令定标器不读取完整题干、仅依据世界状态 Fixtures 和冲突说明定义检查项，可减少“照抄题干字面”导致的捷径判分，但需配合人工或语义审查补齐纯工具检查的语义盲区。

### 对 Builder KB 的可迁移资产
- **四元组与共享注册表解耦（`env-runtime` / `ground-truth`）**：将任务抽象为 `(u, s^0, A, G)`，通过 Service Catalog + 固定 Grader 模板把“场景与数据变异”与“运行时基础设施”解耦，使 Builder 只需输出 JSON SeedSpec 即可实例化可执行 Harbor 任务。
- **7 字段覆盖计划 + `mock_today` 时间锚点（`task-framing`）**：在多服务时效任务中强制显式固定参考时间并注入干扰记录（如紧急但未超时的工单），构造必须跨服务关联筛选的真实长程任务。
- **两步诊断修复闭环与词法去重门控（`probe-filtering`）**：将 6 项程序化校验错误转化为诊断反馈驱动 LLM 重试（限 2 次），并用 4-gram > 0.50 / 词法余弦 ≥ 0.85 / 同家族 > 3 规则实时监控任务池塌缩。
- **Teacher 连续分三桶探针（`probe-filtering`）**：按多次试跑连续均值划分 `UNSOLVABLE (≤0.001)`、`KEEP`、`TRIVIAL (≥0.999)`，并对 `TRIVIAL` 按归一化前缀限额采样（每族 1 条），避免废题与简单模板刷屏。

### 对 Auto-Research 闭环的启示
- **评测环境即训练环境（Eval-Train Unification）**：CoworkEnv 验证了同一套 Harbor 规格、服务 Fixtures 与确定性 Grader 既可做评测基准又可直接支撑 SFT 轨迹筛选与在线 RL；在 AutoBench 飞轮中，高分通过 Judge 审计的 Builder 产物可天然沉淀为模型后训练资产。
- **分维度奖励与过程信用分配信号**：RL 对比显示 GDPO（分维度归一化）更利多轮交互、GiGPO（中间状态步级优势）更利通用多步工具流，提示 Auto-Research 若引入多维 Judge 反馈，不宜粗暴压成单一标量，而应保留维度级信号与步级轨迹诊断。

## 6. 原始资料与溯源

- 论文：[arXiv:2610.24960 — CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents](https://arxiv.org/abs/2610.24960)
- 代码仓库：[HKUST-KnowComp/CoworkEnv](https://github.com/HKUST-KnowComp/CoworkEnv)（核心参考 `README.md`、`docs/data_construction.md`、`data_construction/`）
- 技术解读：[微信公众号文章](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)
- 原始收集表溯源：
  - [`Benchmark-Collection/07-Cowork-和多轮交互-Benchmark.md`](../../Benchmark-Collection/07-Cowork-和多轮交互-Benchmark.md)
  - [`Benchmark-Collection/21-数据合成相关工作.md`](../../Benchmark-Collection/21-数据合成相关工作.md)
