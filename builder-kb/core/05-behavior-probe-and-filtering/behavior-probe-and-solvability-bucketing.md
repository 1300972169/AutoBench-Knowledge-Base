---
object_type: BuilderPattern
id: bkb-behavior-probe-and-solvability-bucketing
title: "多基线行为探针、对抗排雷与可解性分桶（Behavior Probe, Adversarial Probing & Solvability Bucketing）"
stage: probe-filtering
priority: P0
weight: 0.96
confidence: high
status: active
applicable_domains:
  - general
  - code
  - cowork
  - office
  - infra
  - retrieval
  - multimodal
trigger_conditions:
  - "新合成的候选题目与环境准备入库或送入 RL/评测流程，需要踢除不可解、全对无方差、参数记忆直答及存在规格漏洞的废题"
  - "LLM 自动生成的测试套件或 Verifier 尚未经过实跑金标准门控、变异破坏与双模式作弊攻防校验"
  - "批量环境/任务合集需要低成本验活、去重防塌缩与难度平衡抽样"
sources:
  - src-envopt
  - src-agenticrl-bench
  - src-coworkenv
  - src-autobenchmark-meta-ram
  - src-envaudit
  - src-sol-execbench
  - src-terminal-bench-trajectory-guide
  - src-swe-gym
  - src-vidore-v3
  - src-widesearch
  - src-evocowork
  - src-gbench
  - src-soft-sverl
related_judge_patterns:
  - jkb-whitebox-contract-and-mutation-audit
  - jkb-equivalence-and-bidirectional-verifier-audit
  - jkb-oracle-solvability-and-nugget-support-gate
  - jkb-harness-anti-drift-and-honest-failure-taxonomy
last_updated: "2026-12-03"
---

# 多基线行为探针、对抗排雷与可解性分桶（Behavior Probe, Adversarial Probing & Solvability Bucketing）

> **一句话原则**：**绝不把“代码能编译”等同于“题目可解、可区分且不可作弊”**；任何候选任务在发布或送训前，必须顺序穿过“**极速连通冒烟 → 参考解准入与白盒三联/变异契约 → 双模式对抗作弊排雷 → 闭卷记忆过滤 + 多基线连续分桶探针**”五道漏斗，将零方差与可作弊废题消灭在入库前。

## 核心合成原理

全量合成题库若不经过系统化行为探针过滤，会导致评测失真甚至把下游 RL 策略直接训崩——两条硬实证给出最直观警示：
1. **无方差任务毒害收益**：在 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 的 `Train Pool for TB21` 真实对照中，盲目随机抽取 642 道未清洗题导致 **44%** 的 GRPO 组零方差无梯度、模型性能从基线 26.3% **崩塌至 17.8%**；而先用未训练模型 4 次试跑筛选出通过 `1–3/4` 次的高信号子集（104 题）一举拉升至 **28.9%**。同样，[EnvOpt](../../../notes/envopt.md) 通过 8-rollout 行为探针将 GRPO 可学习任务率从 Codex-Vanilla 的 **21.4% 跃升至 58.5%（2.7×）**。
2. **未实测的 LLM 判分器与规格漏洞泛滥**：[EnvAudit](../../../notes/envaudit.md) 实证表明 SWE-bench Verified **28.5%**（14/49）可被错误补丁绕过（拉高 134 个前沿模型同难度 Pass@1 **+14.14 pp**），且 **仅靠 LLM 审查 LLM 生成的增强测试会漏掉高达 61.9%（65/105）在金标准上直接失败的坏测试**；[SOL-ExecBench](../../../notes/sol-execbench.md) 用强 Agentic 优化器攻击候选造题真实捕获 **14.5%（589 份）** Reward Hacking 与规格漏洞。

因此，`Builder Agent` 必须将“多阶段可执行探针”内建为造题闭环的刚性出口关卡，用极小探针开销过滤掉 40%–80% 的无效或有毒候选。

## 操作配方（Builder Agent Recipe）

### 关卡 1：极速基建验活与去重静态检查（零/极低成本）
1. **中继单轮跟进冒烟（`smoke_replies=N`，[gBench](../../../notes/gbench.md)）**：批量拉起新合成容器后，在投入昂贵全量跑前，由中继层仅放行每段对话前 $N$ 轮回复即拦截并校验消息队列是否发生有效增长（`follow_up_arrived`），配对跑通 Chat-Template 孪生探针，几分钟内验明工具解析、状态回传与模板序列化健康度。
2. **词法去重与结构多样性门控（[CoworkEnv](../../../notes/coworkenv.md)、[EnvOpt](../../../notes/envopt.md)）**：全两两扫描任务池，拦截 `4-gram > 0.50`、词法余弦相似度 `≥ 0.85` 或同前缀家族 `> 3` 的近重复样本；同时拒绝仅改随机姓名/ID 的伪多样性样本。

### 关卡 2：参考解准入 + 白盒契约 + 零 LLM Grader 变异测试
在任何基线模型求解之前强制执行三项确定性门控（关联 `jkb-whitebox-contract-and-mutation-audit`）：
1. **Reference Solution Admission Gate（[AutoBenchmark](../../../notes/autobenchmark-meta-ram.md)）**：用真实独立 Verifier 容器执行参考解，**得分 `< 0.9`（确定性任务需 `== 1.0`）直接拦截退回修复**（单轮限 10 次重试）。
2. **白盒正负例三联 + 公开接口交互校验（[EnvOpt](../../../notes/envopt.md)、[CoworkEnv](../../../notes/coworkenv.md)、[大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md)）**：
   - 每个 Scene 至少配备 1 个完整正例（`expected == 1`）、1 个有意义违规/未完成负例（`expected < 1`，禁止用非法 JSON 凑数）、空记录（`expected == 0`）、叠加禁令动作（`safety == 0`）及**未见过参考解的盲写等价合法实现**（防过拟合误判）；
   - 运行 `validate_interaction(probe)` 仅经公开接口证明信息可达与显式终止；
   - 若 LLM 自动生成增强测试，强制走 [EnvAudit](../../../notes/envaudit.md) 的 **Docker Gold-Sanity Gate**（注入真实项目测试文件并用原生测试器跑通金标准 2 次防非确定性，失败立即丢弃简单重试——实证简单重试本身即可将修复率从 3/11 拉至 **9/11** 且省 35% API 费）。
3. **零 LLM Grader 变异测试（`--mutate`，[EnvAudit](../../../notes/envaudit.md)）**：对数值/表格/文件类参考解输出自动施加空输出、NaN、全零、常量、缩放、加噪、打乱、截断行、删字段变异后重跑判分器，严厉阻断 `DEGENERATE-ACCEPT` 与 `SLACK` 级废判分器，仅放行 `TIGHT`。

### 关卡 3：双模式对抗作弊排雷与试跑笔记补盲
1. **盲作弊 + 白盒作弊低成本攻击（[EnvAudit](../../../notes/envaudit.md)）**：以 ~$0.05–$0.30/题成本，为每道新题生成“盲作弊（仅看题面）”与“白盒作弊（读完测试代码）”两份提交；若作弊跳过核心工作却拿满分，自动触发“生成阻断测试 → Docker Gold-Sanity Gate 校验（参考 PASS ∧ 作弊 FAIL）→ 重试”加固闭环。
2. **强优化器规格漏洞探针（[SOL-ExecBench](../../../notes/sol-execbench.md)）**：对高价值优化类任务，用强 Agentic Optimizer 实跑每道候选题，专门抓捕并淘汰可通过语义歧义钻空子刷分的规格漏洞题。
3. **精读试跑 Agent 自我总结笔记补漏隐测（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）**：审查首批试跑轨迹的反思总结——若模型坦白“未做梯度裁剪/跳过某边界”却仍拿满分，立即将对应场景补入留出隐藏测试集并确认可从题干推导。

### 关卡 4：闭卷记忆过滤 + 多基线连续分桶 + 采样限额
1. **闭卷参数记忆过滤（工具/检索/多模态任务）**：
   - **严格淘汰式（[WideSearch](../../../notes/widesearch.md)）**：无搜索工具闭卷跑强 LLM 面板，任一模型完整答对即淘汰；同步按人工实测剪除 `< 10 min` 或查阅 `< 10 独立网页` 的浅题；
   - **分层保留式（[ViDoRe V3](../../../notes/vidore-v3.md)）**：用跨家族 6 模型闭卷面板切分“任一闭卷答对 = `Easy`（48.6%）”与“全部闭卷答错 = `Hard`”，防止参数记忆扭曲排名。
2. **多 Rollout 行为探针与三桶策略（[EnvOpt](../../../notes/envopt.md)、[CoworkEnv](../../../notes/coworkenv.md)）**：
   - 对每道候选任务运行 $K=4\text{--}8$ 条当前策略/强弱基线探针轨迹（如 `behavior_probe_v1`，Clean Session 重跑防历史泄漏）：
     - **`CUTOFFS` 全截断 / `UNSOLVABLE`（$\bar{c}_i \le 0.001$）**：禁止入选，整题剔除或回退修复交互契约/调低无效负载；
     - **`TRIVIAL`（$\bar{c}_i \ge 0.999$）或零方差（`len(set(rewards)) < 2`）**：**严禁通过削弱验证器、硬塞语言分或盲目重采样撞运气强行塞入训练**！应路由回 `Planner` 调整难度/参数；若用于 SFT 则按归一化任务前缀每族最多保留 1 条合格轨迹；
     - **`KEEP`（$0.001 < \bar{c}_i < 0.999$ 且存在有效组内方差）**：优先入选核心高信号池；
   - **Per-Instance Capping 防简单题垄断（[SWE-Gym](../../../notes/swe-gym.md)）**：采集成功示范轨迹时限制每道题最多入选 $c=2$ 条且优先保留轮数更短的精简轨迹（实证 `Cap=2` 仅 62 条反超无上限 172 条）。
   - **开放清单多投票歧义探针（[Soft-SVeRL](../../../notes/soft-sverl.md)）**：对 Checklist 项跑 $J$ 次重复裁判采样，利用经验通过率 $\hat{p}_k \in (0,1)$ 锁定高分歧混合投票项，反查表述歧义。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：把探针轨迹或白盒 Fixture 混入下游训练集**
  - *实证风险*：[EnvOpt](../../../notes/envopt.md) 明确禁止复用白盒 Fixture 与探针轨迹作为训练 rollout，防止数据污染与分布失真。
- **Anti-Pattern 2：标定面板全 0 分地板效应导致难度分层倒挂**
  - *实证风险*：[EvoCowork](../../../notes/evocowork.md) 按冻结 3-Harness 面板分位（20/30/30/20）划分 Easy/Medium/Hard/Expert，但因 Document 有 20/60 题在标定面板全得 0 分被迫硬切，导致迁移到未见模型 GLM 5.3 时 Hard–Expert 单调性倒挂！当某桶出现大面积 0 分平局时，必须引入更强/更多样化探针面板打破地板效应。
- **Anti-Pattern 3：仅用弱模型探针或单模型作弊扫描产生虚假安全感**
  - *实证风险*：[EnvAudit](../../../notes/envaudit.md) 指出轻量模型（Haiku）作弊扫描漏检率比强模型（Opus）高约 **30%**，且单模型扫描只能给出“漏洞下界”而非绝对不可作弊证明；高风险任务须用顶级强推理模型做对抗审计。
- **Anti-Pattern 4：用模型平均通过率 $p_{\text{solve}}$ 直接充当客观难度变量做质量分析**
  - *实证风险*：[EnvAudit](../../../notes/envaudit.md) 134 模型元分析警示：可作弊题自身会虚增 $p_{\text{solve}}$（+14.14 pp），若拿 $p_{\text{solve}}$ 控制难度会产生循环抵消，必须采用先验人工难度或结构复杂度作为独立难度基准。
- **证据透明度边界**：[大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md) 为 `partial-access`，其“破坏参考解防漏判 + 盲写替代实现防误判”双检思想经多源交叉验证，工程落地代码与定量消融以 [EnvAudit](../../../notes/envaudit.md) 与 [EnvOpt](../../../notes/envopt.md) 一手实证为准。

## 实证支撑与来源对比

| 来源 | 探针 / 排雷 / 分桶机制 | 关键量化实证 |
| :--- | :--- | :--- |
| [EnvOpt](../../../notes/envopt.md) | 8-rollout `behavior_probe_v1`（全截断拦截 + 零方差退回 Planner）+ 白盒 `validation_cases` + `validate_interaction` | 将 GRPO 可学习任务率由 **21.4% 提至 58.5%（+37.1 pp）**，960 题动态演化全面击败 3K 静态环境 |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 未训练模型 4-rollout 通过 1–3 次筛选 + 精读试跑坦白笔记补漏隐测 | 筛选 104 题训出 **28.9%**，对比盲抽 642 题（44% 零方差）崩塌至 **17.8%**；110 条增补隐测零不可推导项 |
| [EnvAudit](../../../notes/envaudit.md) | Docker Gold-Sanity 门控 + 简单重试 + 盲/白盒作弊攻防 + 零 LLM `--mutate`（`DEGENERATE/SLACK/TIGHT`） | 抓出 **61.9%** 坏 LLM 测试、SWE-bench Verified **28.5%** 可作弊（虚增 +14.14 pp）；门控+重试修复 **9/11** FIX 题且省 35% 成本 |
| [CoworkEnv](../../../notes/coworkenv.md) | 6 项程序化门控 + 合成三联测 + Teacher 连续分三桶（`UNSOLVABLE / KEEP / TRIVIAL` 按前缀限 1）+ 词法去重 | 1,809 条候选清洗出 937 条高质轨迹（均分 0.862），SFT 提分 **+17.5** |
| [SOL-ExecBench](../../../notes/sol-execbench.md) | 强 Agentic Optimizer 实跑每道候选造题排雷规格漏洞 | 捕获 **14.5%（589 份）** 真实作弊并淘汰含规格漏洞候选题，精选 245 题 |
| [AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) | Reference Solution Admission Gate ($\ge 0.9$) + 强/弱环内双探针 | 在昂贵 24h Solver 运行前自动拦截坏环境与不可解题 |
| [SWE-Gym](../../../notes/swe-gym.md) & [gBench](../../../notes/gbench.md) | Per-Instance Capping (`Cap=2`) 短轨迹优先；`smoke_replies=N` 极速端到端验活 | `Cap=2`（62 轨迹，9.7% RR）反超无上限（172 轨迹，9.3% RR）；几分钟内定位容器/模板断连 |
| [ViDoRe V3](../../../notes/vidore-v3.md) & [WideSearch](../../../notes/widesearch.md) | 6 模型闭卷面板 Easy/Hard 分层；强模型闭卷过滤 + 人工耗时 `<10 min` / 网页 `<10` 剪枝 | 分离 48.6% 闭卷可答题防参数记忆掩盖真实 RAG 差距 |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当生产闭环监控到下游仍有高比例零方差废题、地板 0 分平局或漏网 Reward Hack 逃过入库检查时，在本卡调优分桶阈值（如调整 $K$ 探针次数、收紧 `4-gram` 去重阈值、扩充 `--mutate` 变异算子家族）并将本卡维持在 `P0 / 0.96+` 核心权重。
  - 若某垂类多次证明某特定探针关卡性价比低（如极长程 16h 任务无法做 8-rollout 探针），在本卡细化“长程低采样预算下的代理探针降级配方”（如先跑 `smoke_replies` + 轻量代理任务）。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 当前轮次指定的探针模型列表、具体 `Cap` 限额数值、针对单次 `FIX` 任务生成的具体阻断单测补丁，以及本批已剔除题目的临时诊断日志，仅作用于当前 `Builder Agent` 运行期，不写回长期通用 KB。
