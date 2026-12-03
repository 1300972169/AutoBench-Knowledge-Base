---
object_type: ReadingNote
id: src-envopt
title: "EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training"
short_name: "EnvOpt"
year: 2026
authors_or_org: "Microsoft Research Asia & Fudan University (Zisu Huang, Zicong Zhang, Jingwen Xu, Rui Wang, Yifan Yang, Xiaoqing Zheng, Chong Luo et al., AgentOpt Series)"
source_type: data-env-synthesis
domains:
  - general
  - long-horizon
  - cowork
  - auto-research
raw_categories:
  - "21-数据合成相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - rubric
  - solvability
  - rule-based-quality
  - calibration
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 5
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2611.41901"
  code: "https://github.com/microsoft/EnvOpt"
  blog: "https://microsoft.github.io/EnvOpt/"
  dataset: ""
  social: "https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40"
one_liner: "微软 AgentOpt 系列核心数据闭环框架：通过可溯源行为图谱（TBM）、World→Scene→Task 单一真值源迭代造境（IEC）与目标条件化上下文精炼（TCR），将 GRPO 可学习任务率从 21.4% 提至 58.5%，三基准平均提升 +6.36~+16.22 pp 并泛化至 OOD 基准。"
status: active
ingested_at: "2026-12-03"
---

# EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training

> **Agent 速览**：AutoBench `Builder KB` 与 `Judge KB` 的 **P0 基石工作**。EnvOpt 证明即便是强编码 Agent（Codex + GPT-6 Astra）在无结构化闭环下也会因**分析不全**、**实现失真**与**反馈断链**导致多轮数据进化停滞或退化；通过 **Traceable Behavioral Map (TBM)** + **Iterative Environment Construction (IEC)**（含 `World → Scene → Task` 单一真值源、状态优先 Checker、`validation_cases` 白盒正负契约、8-rollout 行为探针与双向路由独立审查）+ **Target-Conditioned Context Refinement (TCR)**，实现可持续的数据驱动 RSI。

## 1. 元信息与原始来源

- **原始收录位置**：[`Material-Collection/21-数据合成相关工作.md`](../Material-Collection/21-数据合成相关工作.md)（序号 5）
- **所属系列**：Microsoft Research **AgentOpt** 系列（同系列姊妹篇包括 `EvalOpt` [arXiv:2612.02431]、`SkillLens`、`SkillOpt`、`Resource2Skill`、`Freehand`）
- **核心链接**：[arXiv 2611.41901](https://arxiv.org/abs/2611.41901)（2026-11-30） · [GitHub `microsoft/EnvOpt`](https://github.com/microsoft/EnvOpt)（MIT License） · [项目主页](https://microsoft.github.io/EnvOpt/) · [Hugging Face Paper](https://huggingface.co/papers/2611.41901)
- **证据核验范围（`verified-primary`）**：已直接精读 arXiv `2611.41901v1` 全文（含正文与 Appendix A–D）及 `microsoft/EnvOpt` 仓库源码与核心规范文档（`README.md`、`evolution/GUIDE.md`、`world_agent_guide.md`、`world_review_guide.md`、`world_reviewer_guide.md`、`generation_guide.md`、`solvability_guide.md`、`planner_guide.md`、`finding_verification_guide.md`、`generation/contracts.py`、`control/behavior_probe.py`）。

## 2. 核心问题、形式化定义与系统架构

### 2.1 数据中心 RSI 闭环的形式化
将面向工具调用 Agent 的可执行环境建模为部分可观测交互过程 $e = (\mathcal{S}, \mathcal{A}, \mathcal{T}, \mathcal{O})$（结构化状态空间、可执行工具动作、状态转移、观测函数）。在第 $t$ 轮迭代中：
1. **数据构造**：$D_t = \operatorname{DataAgent}(C_t) = \{(e_j, x_j, v_j)\}_{j=1}^{n_t}$，从空环境库起步，每轮目标构造 $n_t = 96$ 条任务实例（10 轮共 960 条），每条包含可执行环境 $e_j$、任务初始条件与目标 $x_j$ 及验证器 $v_j$。
2. **在线训练与评测**：$(\pi_{t+1}, F_t) = \operatorname{TrainEval}(\pi_t, D_t)$，由固定外部服务执行在线 GRPO（`rollout_batch_size=8`, `n_samples_per_prompt=8`, `lr=3e-6`, `kl_loss_coef=0.005`）并评测公开验证集，权重与优化器状态跨轮连续继承。
3. **研究上下文更新**：$C_{t+1} = \operatorname{UpdateContext}(C_t, D_t, F_t)$。

### 2.2 诊断朴素强 Agent（Codex-Vanilla, GPT-6 Astra）的三大断点
1. **模型行为理解不全（Incomplete Analysis）**：在 3 个基准共 1,860 条初始轨迹（620 题 × 3 repeats：1,200 BFCL + 417 $\tau^2$-Bench + 243 AppWorld）上，由异族裁判 Gemini 3.8 Flash 盲测，Codex-Vanilla 仅覆盖 **78.1%** 的任务模式与 **58.8%** 的失败机制（常漏掉“授权-删除-重试”等恢复依赖或把“未调完成工具的纯文本回答”误归为 `turn_limit`）。
2. **可执行实现失真（Unfaithful Realization）**：能跑通不等于忠实于训练目标。实证归纳出三类高频缺陷：
   - *缺失任务机制*（如用户回调在首轮即泄露本应由 Agent 追问才能获取的私有取件时间，绕过信息澄清目标）；
   - *错误交互逻辑*（如不可逆错误发帖后，脚本用户因未匹配到固定拒绝词而无限催促重试，破坏终止契约）；
   - *验证器失准*（如仅检查最终状态而忽略交互轨迹，导致先撒谎声称已投递、后补投递的 rollout 拿满分；或预置状态让 0 工具调用直接拿到 0.2 分）。
3. **跨轮反馈断链（Disconnected Feedback）**：无法关联“生成的任务 ↔ RL 组内奖励动态 ↔ 验证集变化”。在音频投递任务奖励已 100% 饱和后仍沿用相同难度与目录规模采样；跨轮统计中 Codex-Vanilla 生成任务仅有 **21.4%** 保留 GRPO 组内奖励方差（$\tau^2$-Bench 与 BFCL-v4 后期接近 0%）。

### 2.3 EnvOpt 三大核心模块
- **TBM（Traceable Behavioral Map）**：分离持久化原始证据层与紧凑阅读视图。先逐轨迹执行 `ExtractReview` 提取锚定源轨迹的机制记录 $\mathcal{M}_t$，经有界层次归并 `FactorMerge`（单次 fan-in $\le 10$、字符预算 120k、中间摘要 $\le 2,500$ 词）生成草稿 $R_t^{\text{draft}}$，再随机抽检 **10%** 机制记录（每批 24 条）做 `Repair` + 增量式 `Supplement` ($\oplus$，不重写已有正确内容），输出固定 4 字段（`domain`, `environment`, `task behavior`, `failure behavior`）并保留原始 `trajectory_id` 只读查询接口（`inspect_context.py`）。
- **IEC（Iterative Environment Construction）**：Planner 输出结构化环境规格（6 契约字段：`objective`, `state`, `tools`, `interaction`, `verification`, `variations` + 2–6 个正/负样例）→ 持久化 **Env Builder** 子 Agent 编码实现并执行本地白盒契约检查 → 当前策略模型执行 **8-rollout 行为探针** → 独立 **Reviewer**（最多 3 轮）做多维验收与双向路由修复。
- **TCR（Target-Conditioned Context Refinement）**：围绕显式训练目标建立版本感知的证据链：$\text{Training target (expected capability)} \leftrightarrow \text{Actual training (RL dynamics)} \leftrightarrow \text{Target evaluation (related performance)}$，严格区分 *planned*、*accepted* 与 *actually trained* 数据，每轮执行“预期 vs 实测”对照并压缩维护 `experience.md`（~800 词有条件经验，删除过时内容）。

## 3. 评测、核验与防作弊机制（→ Judge KB 启示）

EnvOpt 仓库与论文提供了一套可直接迁移至 AutoBench `Judge KB` 的工业级核验协议：

1. **状态优先 Checker（State-First Scoring）与 Guard/Component 分离**（`evolution/GUIDE.md`、`world_agent_guide.md`）：
   - 默认通过比对真实数据库/文件系统终态及有序执行证据判分，禁止为了省代码把可程序化核验的结果丢给 LLM Judge。
   - 组合分采用 `Score(components, guards, weights)`：奖励为加权平均（满分恒为 1），**安全/不变式约束必须放入 `guards`**（任一 guard 失败强制总分归 0，且**绝不贡献免费基础分**），避免用“未修改无关文件”等初始已满足条件给 0 行动策略刷分。
   - 在最新的 `final_binary_v1` 协议下彻底废除中间过程加分与权重表，只保留单一终态完成谓词（`method: programmatic | llm` + `success_condition`），防止刷步数、刷登录、刷非空回复的 Reward Hacking；且框架级 `cutoff_zero_v1` 强制把所有超时/超轮/截断轨迹归零。
   - **语义裁判严格受限**：仅在核心目标确需语义理解（如自然语言同意、自由文本解释）时才调用 `rubric_score` / `FinalJudge(facts={...})`（`temperature=0`），禁止用粗糙关键词/正则替代语义判定，且裁判调用失败记为错误而非 0 分。
   - **声称 ≠ 事实 & 时序取证**：明确禁止仅凭终态或 Agent 文本声称判对；对先决授权/澄清/汇报类约束，必须核验**动作构造时的可见观测时序**（而非仅看同一轮 tool-call 列表或最终状态）。

2. **白盒正负例契约测试（`validation_cases` & `validate_interaction`）**（`generation/contracts.py`、`generation_guide.md`）：
   - 每个 Scene 必须提供至少包含 **1 个合法完整成功例（`expected == 1`）+ 1 个有意义的违规/未完成负例（`expected < 1`）** 的 `Case(name, expected, exercise)`，以及等价合法路径/合法失败恢复用例；显式禁止“仅靠非法 JSON”充当负例，禁止用 `check` 输出反推 `expected`。
   - 明确界定白盒契约的边界：**白盒成功序列只能验证代码/状态转移/奖惩契约，不能证明真实 Agent 可从公开信息发现解法**；`validate_interaction(probe)` 强制仅通过 `probe.observe/call/say/end/expect/fresh` 公开接口验证信息可达性与显式终止路径。

3. **四维可解性审查 + 三维独立验收 + 二次缺陷核验（Meta-Verification）**：
   - `solvability_guide.md` 定义 4 维核心判准：`tool_consistency`、`information_access`、`interaction_progress`、`reward_alignment`（双向核验：合法公开解必过 & 过审解必满足公开需求）。
   - `world_reviewer_guide.md` 在 8 条真实策略探针轨迹（剥离思维链防泄漏）上执行 3 维独立验收：**`target_alignment`**、**`behavior_correctness`**（强制把“结局类型 `normal / policy_stall / environment_loop`”与“得分正确性”解耦审查，哪怕错解已判 0 分，只要触发环境死循环仍属硬阻断缺陷）、**`training_readiness`**。
   - `finding_verification_guide.md` 引入独立的**缺陷复核器（`confirmed` vs `dismissed`）**：专门反制 Reviewer 的过度审查（如强加未声明的风格/步骤顺序、把小样本分支比例当硬阻断、把允许的无副作用试探报错判为违规），防止无意义的反复改码。

4. **跨模型族盲测校准（Anti Self-Preference）**（Appendix C.1）：
   - 评估 GPT-6 Astra 与 GPT-5.5 的轨迹分析覆盖率时，选用异族模型 **Gemini 3.8 Flash** 先脱离待评报告独立抽取“证据锚定参考单元（reference units）”并冻结，再匿名双盲评定 `full / partial / missing / contradicted`（仅 `full` 计分，且强制摘录原文连续子串作证）。

## 4. 任务/环境合成、演进与筛选机制（→ Builder KB 启示）

1. **`World → Scene → Task` 单一真值源派生（Single Source of Truth）**（`evolution/GUIDE.md`）：
   - **World** 封装可重置状态 + 工具 + 角色归属 + 公共业务规则；**Scene** 适配状态/工具封装/角色边界/交互策略（所有调用走最终 `scene.execute`）；**Task** 由同一 Scene 采样生成。
   - 严格顺序：**先 `setup` 构造具体环境（记录 `state_fingerprint` 校验确定性重置与交错隔离），再 `make_task` 从真实实体中选定可行目标并一次性定义在 `data` 中，由此同步派生公开请求（`request`）、合法用户意图（`user_facts`/`user_rules`）与验证标准（`check`）**——严禁独立编造三套互不同步的描述！
   - 信息隔离原则：环境拥有事实与副作用，用户模拟器仅持有显式筛选的 `user_facts`（绝不默认暴露全量状态或隐藏答案），用户侧私有工具回执在未公开汇报前对 Agent 不可见。

2. **行为探针（Behavior Probe）与可学习区筛选（`control/behavior_probe.py`）**：
   - 在进入 RL 训练前，对每个候选环境的指定代表性任务运行 **8 条当前策略模型探针轨迹**（`behavior_probe_v1`）。
   - `learning_signal_feedback` 硬规则：若 8 条全触发截断（`CUTOFFS`）→ 禁止入选，必须调小目标保真负载或修复交互契约；若 8 条奖励完全一致（`len(set(rewards)) < 2`）→ 环境合法但本轮不采样训练，交由 Planner 调整难度/参数而非削弱验证器、加语言分或盲目重采样撞运气。
   - **严禁数据污染与伪多样性**：白盒 Fixture、探针轨迹与历史语料绝不复用为训练 rollout；明确检查 `task_diversity`，仅改随机名/ID 而不改变状态/目标结构的样本不算有效多样性。

3. **双向纠偏路由（Two-Way Repair Routing）与安全沙盒隔离**：
   - Reviewer 发现阻断问题后必须二选一路由：`route=env_builder`（规格合理但代码/状态/终止/验证器有误，返回同一持久 Builder 修复并整包重审）或 `route=planner`（规格矛盾、核心机制缺失或无训练信号，回退 Planner 修改契约或替换任务族）；**Builder 与 Planner 均无权豁免未通过的独立验收**。
   - 基础设施隔离：Agent 运行于 Docker + seccomp 容器内，所有模型请求经本地转发代理 `127.0.0.1:8812` 中转，API Key 永不挂载进容器；禁止访问外部 benchmark 源码/隐藏测试集。

## 5. 关键实验结果与实证发现

实验在三个多轮工具调用基准的**隐藏私有测试集**（每点 3 次评估均值）上进行：$\tau^2$-Bench（Val 139 / Test 139，airline/retail/telecom）、BFCL-v4 Multi-Turn（Val 400 / Test 400，Base/Long Context/Missing Function/Missing Parameter）、AppWorld（Val 81 / Test 168 test-normal）。主 Agent 为 Codex + GPT-6 Astra，辅助分析/Builder/Reviewer 为 GPT-5.5（4×A100 GPU）。

### 5.1 主实验结果（Private Test Split，Table 1）

| 目标模型 | 方法 | 预算 | $\tau^2$-Bench | BFCL-v4 | AppWorld | 三基准均值 (Δ vs None) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Qwen3-4B-Instruct-2507** | None (未训练) | — | 31.89 | 25.42 | 8.93 | 22.08 |
| | Codex-Vanilla | 960 (10轮) | 21.58 (−10.31) | 25.75 (+0.33) | 13.69 (+4.76) | 20.34 (−1.74) |
| | Fixed-Env | 1,000 (静态) | 27.58 (−4.32) | 33.17 (+7.75) | 5.56 (−3.37) | 22.10 (+0.02) |
| | AWM (3K) | 3,000 (静态) | 28.54 (−3.35) | 21.67 (−3.75) | 7.54 (−1.39) | 19.25 (−2.83) |
| | EnvScaler (3K) | 3,000 (静态) | 36.69 (+4.80) | 23.92 (−1.50) | 4.76 (−4.17) | 21.79 (−0.29) |
| | **EnvOpt** | **960 (10轮)** | **50.60 (+18.71)** | **42.08 (+16.67)** | **22.22 (+13.29)** | **38.30 (+16.22)** |
| **Qwen3-8B (Reasoning)** | None | — | 28.54 | 39.50 | 17.86 | 28.63 |
| | Codex-Vanilla | 960 | 14.39 (−14.15) | 43.67 (+4.17) | 6.75 (−11.11) | 21.60 (−7.03) |
| | Fixed-Env | 1,000 | 31.41 (+2.87) | 42.58 (+3.08) | 22.62 (+4.76) | 32.20 (+3.57) |
| | AWM (3K) / EnvScaler (3K) | 3,000 | 28.78 / 26.38 | 45.00 / 40.42 | 10.12 / 17.66 | 27.97 / 28.15 |
| | **EnvOpt** | **960** | **37.41 (+8.87)** | **46.67 (+7.17)** | **24.01 (+6.15)** | **36.03 (+7.40)** |
| **Qwen3-30B-A3B-Instruct** | None | — | 32.85 | 38.08 | 25.60 | 32.18 |
| | Codex-Vanilla | 960 | 26.86 (−6.00) | 40.00 (+1.92) | 26.19 (+0.60) | 31.02 (−1.16) |
| | Fixed-Env | 1,000 | 30.46 (−2.39) | 39.08 (+1.00) | **34.52 (+8.92)** | 34.69 (+2.51) |
| | AWM (3K) / EnvScaler (3K) | 3,000 | 19.66 / 34.05 | 33.92 / 36.33 | 12.70 / 27.78 | 22.09 / 32.72 |
| | **EnvOpt** | **960** | **40.53 (+7.67)** | **43.75 (+5.67)** | 31.35 (+5.75) | **38.54 (+6.36)** |

### 5.2 关键诊断与消融指标
- **有效可学习任务率跃升（Learnable Task Rate，Fig. 4b）**：存在 GRPO 组内奖励方差的任务占比从 Codex-Vanilla 的 **21.4%** 提升至 EnvOpt 的 **58.5%**（**+37.1 pp，2.7×**）。
- **行为分析覆盖率与压缩率（Fig. 4a）**：尽管 TBM 仅用较弱的 GPT-5.5，其任务模式覆盖率与失败机制覆盖率分别比 GPT-6 Astra 的 Codex-Vanilla 高出 **+18.4 pp** 与 **+23.2 pp**（BFCL-v4 上最高达 +26.6 pp / +31.9 pp），且报告篇幅反而短 **12%–29%**。
- **单模块消融（Qwen3-4B，Fig. 5）**：`TBM-only`、`TCR-only`、`IEC-only` 单独启用均优于 Codex-Vanilla（$\tau^2$-Bench 上 TCR 最强，BFCL/AppWorld 上 TBM 最强），完整 EnvOpt 在全部 3 个基准上超出最强单模块 **+1.98 ~ +6.00 pp**，验证三模块互补性。
- **跨基准联合优化与 OOD 迁移（Fig. 6）**：用单一共享环境池联合优化 3 个基准时，EnvOpt 在 4B/8B 上三基准全正增益（均值 **+7.56 pp** / **+6.58 pp**，Codex-Vanilla 仅 −/3.17 pp），且零反馈迁移至未见 OOD 基准 **ACEBench**（+0.56 pp / +4.17 pp）和 **API-Bank**（+5.87 pp / +1.13 pp）。
- **自适应演进显著击败 3 倍静态规模**：即便 AWM/EnvScaler 使用 ~3 倍任务数（3K vs 960），在所有尺寸上均值几乎无增益甚至下降，证明“一次性静态造海量环境”无法替代随策略能力同步演化的动态环境优化。

## 6. 局限性、适用边界与 Auto-Research 闭环启示

### 6.1 局限性与边界（Appendix A）
- **领域局限**：当前验证集中于具备确定性可执行后端与程序化核验的工具调用类任务，尚未系统扩展到长文档写作、科研设计、创意多模态等开放域交付物。
- **依赖公开验证集反馈**：外环优化依赖 `public dev split` 提供持续的轨迹诊断与评测信号；当目标场景缺乏客观可测的 Dev 集时，需结合人类偏好反馈（微软已在同系列姊妹篇 `EvalOpt` 中探索）。
- **长程演进与构造效率**：当前为 10 轮 960 任务规模；30B 模型在 AppWorld 上略低于 Fixed-Env（31.35 vs 34.52），说明强模型在极复杂场景下的动态难度校准与构造吞吐仍有优化空间。

### 6.2 对 AutoBench 双知识库与 Auto-Research 飞轮的直接启示
1. **对 `Builder Agent System` 的架构蓝图**：AutoBench 造题流水线应直接采纳 `World → Scene → Task` 单一真值源派生 + 白盒 `validation_cases` + 多基线 `Behavior Probe` + 独立 Reviewer 双向路由（`env_builder` vs `planner`），防止生成“能跑但测歪了”或“全对/全错无区分度”的废题。
2. **对 `Judge KB` 冻结前后的设计启发**：EnvOpt 用“状态优先 + 零免费分 Guard + 时序取证 + 终结状态独立审查 + 二次缺陷复核器”构成高信噪比裁判体系，且用异族 LLM 盲测参考单元评估分析质量——这可直接转化为 AutoBench 四维 Judge（尤其是 $s^{(3)}$ 可解性与 $s^{(4)}$ 规则代码质量/反作弊）的原子检查项。
3. **对 复盘更新 Agent 飞轮记忆管理**：TBM 的“持久化证据层 + 紧凑摘要视图 + 10% 增量补漏”与 TCR 的“预期-实测版本对齐 + 有界经验重写（非只增不减日记）”是 AutoBench `builder-kb/` 与 `experiences/`（按时间后缀记录） 演进防上下文膨胀的最佳实践范式。
