---
object_type: BuilderPattern
id: bkb-trajectory-mining-and-failure-slicing
title: "生产轨迹挖矿与故障前夕切片造题（Trajectory Mining & Pre-Error Slicing）"
stage: task-framing
priority: P0
weight: 0.94
confidence: high
status: active
applicable_domains:
  - general
  - code
  - cowork
  - infra
  - retrieval
  - long-horizon
trigger_conditions:
  - "存在真实 Agent 运行日志（.jsonl）、生产推理/工单/检索 Trace 或社区高赞真实问答可作为原始数据 D_raw"
  - "目标需求要求捕获前沿模型真实能力 Gap 而非闭门造车式玩具题"
  - "需要对大规模失败轨迹做低失真、可溯源的机制压缩，防止 Builder 遗漏隐蔽故障模式"
sources:
  - src-envopt
  - src-terminal-bench-trajectory-guide
  - src-agenticrl-bench
  - src-flashinfer-bench
  - src-freshstack
  - src-rsibench-infra
  - src-bizfinbench-v2
related_judge_patterns:
  - jkb-real-workflow-and-counterfactual-necessity
  - jkb-anti-leakage-and-prompt-neutrality
  - jkb-oracle-solvability-and-nugget-support-gate
  - jkb-disagreement-mining-and-check-confirm-evolution
last_updated: "2026-12-03"
---

# 生产轨迹挖矿与故障前夕切片造题（Trajectory Mining & Pre-Error Slicing）

> **一句话原则**：不要凭空臆造“看似很难”的合成玩具题；优先从真实 Agent 翻车返工日志、生产系统 Trace 与高频用户痛点中挖掘已被验证的能力鸿沟，并通过**可溯源机制归并**与**决策错误前一刻精准切片（Pre-Error Slicing）**将其冻结为无事后提示泄漏的可复现考题。

## 核心合成原理

当 `Builder Agent` 直接面向海量原始轨迹或宽泛领域从零编题时，极易同时掉进两个陷阱：其一是“分析不全”——在 [EnvOpt](../../../notes/envopt.md) 对 1,860 条初始多轮轨迹的盲测中，即便最强编码代理 Codex (GPT-6 Astra) 直接阅读日志，也仅覆盖 **78.1%** 的任务模式与 **58.8%** 的失败机制（常漏掉“授权-删除-重试”等恢复依赖，或把纯文本敷衍交卷误归为 `turn_limit`）；其二是“时间线泄漏与伪真实”——直接把人类事后纠偏提示或故障根因写进题干，令题目退化为顺藤摸瓜的定向填空（见 [AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。

本模式以三条底层机制打通从真实生产矿脉 $D_{\text{raw}}$ 到高区分度任务种子：
1. **持久化证据层 × 有界层次压缩（Traceable Behavioral Map, TBM）**：将原始轨迹作为只读持久化证据层，先逐条提取锚定 `trajectory_id` 的机制记录，再做有界 fan-in 层次归并并随机抽检补漏（增量 $\oplus$ 而非全量重写），确保长程失效机制不被上下文窗口静默截断。
2. **故障前夕切片与 Builder–Solver 信息差（Pre-Error Slicing & Information Asymmetry）**：仅从 Agent 做出错误判断前一刻 $t^*$ 切入并还原当时客观可见的文件/状态/流量，剥离 `.git` 历史与事后人类纠偏提示，并将题面改写为同事 Slack/工单自然口吻——让“知晓根因的 Builder”与“只见症状的 Solver”之间保持真实信息差。
3. **生产流量与真实社区问答驱动的分布保真**：对 Infra/RAG/金融等有在线流量的场景，直接采集真实服务 Trace、社区采纳问答或平台聚类查询，按性能敏感轴或业务场景去重保留真实长尾噪声，而非均匀随机造输入。

## 操作配方（Builder Agent Recipe）

### 步骤 1：多源原始矿脉准入过滤（Find）
按领域选择对应 $D_{\text{raw}}$ 采集协议，所有候选种子必须满足“**上下文已充分 ∧ 确属模型自身能力 Gap ∧ 客观可改进**”三联门槛：
- **Coding / 终端 / RL 研发轨迹**：扫描本地或团队 Agent 会话日志（如 `~/.claude/projects/`、`~/.codex/sessions/` `.jsonl` 轨迹，参考 [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md)）或真实上游缺陷/事故修复（参考 [AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。剔除用户漏给上下文、外部网络抖动导致的伪失败，专捞“信息充分却做出看似合理实则错误判断、且经多轮人类返工后产出质变”的会话。
- **Infra / 系统 Trace 抓取**：在真实生产引擎（如 SGLang 服务 DeepSeek-V3 / Llama-3.1-8B / Qwen3-30B-A3B 跑 ShareGPT 流量，见 [FlashInfer-Bench](../../../notes/flashinfer-bench.md)；或将 Terminal-Bench 2.1 的 20 会话 / 894 请求转写为 128-token 块前缀复用的 Mooncake Trace，见 [RSIBench-Infra](../../../notes/rsibench-infra.md)）录制完整调用与序列结构。
- **社区长问答 / 真实用户日志**：抽取新兴技术域（如 2023 年后新生态、帖子数 $\ge 50$）带高赞采纳答案且含代码/堆栈的 Stack Overflow 350–500 token 长问题（[FreshStack](../../../notes/freshstack.md)），或对真实业务查询聚类脱敏后**刻意保留拼写错误与上下文噪声**（[BizFinBench.v2](../../../notes/bizfinbench-v2.md)）。

### 步骤 2：TBM 可溯源失败机制提取（Analyze）
当候选轨迹规模超过单次上下文（如 $>50$ 条轨迹），严禁一次性塞给单 Agent 总结，必须执行 [EnvOpt](../../../notes/envopt.md) 的四步 TBM 管线：
1. **`ExtractReview`**：逐轨迹抽取锚定 `trajectory_id` 的结构化机制记录 $\mathcal{M}_t$；
2. **`FactorMerge`**：执行有界层次归并（单次 `fan-in <= 10`、单批字符预算 `<= 120k`、中间摘要 `<= 2,500` 词）生成草稿 $R_t^{\text{draft}}$；
3. **`Repair` + 增量 `Supplement` ($\oplus$)**：随机抽检 **10%** 原始机制记录（每批 24 条）回查草稿漏项，仅做增量修补与补充，禁止整篇重写导致旧机制丢失；
4. **固定 4 字段输出**：每类机制固化为 `(domain, environment, task behavior, failure behavior)`，同时保留只读原始轨迹按 ID 钻取接口（类似 `inspect_context.py`）。

### 步骤 3：故障前夕切片与反事后泄密重构（Cut & Frame）
针对单条高价值翻车轨迹定位错误决策节点 $t^*$：
1. **最小充分切片**：截取 $t^*$ 前一刻的工作区文件、精确依赖版本与客观线索，到交付不合格产物为止；剥离前期无关闲聊与试错噪音。
2. **彻底清理 4 类环境泄密与 Git 历史**：参考 [AgenticRL-Bench](../../../notes/agenticrl-bench.md)，发题前强制剥离 `.git` 目录，并执行静态 Lint 扫描剔除 4 类初稿高频泄密线索——① 异常文件权限；② 随环境附带日志在 Bug 处出现不可能数值；③ 代码树别处残留正确实现；④ 题干直接点名故障文件。
3. **同事口吻中性改写（Anti-Hindsight Leak）**：将题干改写为真实同事工单/Slack 委托（仅陈述症状、验收目标与约束），**严禁写入原会话中人类在模型翻车后才给出的纠偏提示**，**严禁列出与判分检查项一一对应的实现清单或方法名**。
4. **性能感知去重（Trace 类场景）**：参照 [FlashInfer-Bench](../../../notes/flashinfer-bench.md)，按影响性能的关键轴（如 batch size、平均序列长度）去重裁剪（每定义保留 ~50 代表负载），数值敏感边界以 `safetensors` 落盘，其余存随机种子。

### 步骤 4：干净会话复现与脱敏验证（Clean Replay）
在全新隔离容器与 Clean Session 中重跑原模型与参考解：验证原能力 Gap 稳定复现（若消失则排查漏装依赖、偶发抖动或隐式泄漏），并完成私有密钥、内部域名与 PII 脱敏。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：把检查清单与故障文件名直接写进题干**
  - *实证风险*：[AgenticRL-Bench](../../../notes/agenticrl-bench.md) 初稿在题干命名待实现方法并列出 6 条与判分项一一对应的清单，试跑 Agent 仅 29 分钟便全过 12/12；改回同事自然口吻并补入 4 条隐测后，21 次前沿模型尝试仅 1 次通过。
- **Anti-Pattern 2：未清隐性环境线索导致“看线索猜答案”**
  - *实证风险*：[AgenticRL-Bench](../../../notes/agenticrl-bench.md) 首轮试跑因残留异常权限/异常日志值/树中残留正确实现/点名故障文件，6/8 试跑凭线索拿满分。
- **Anti-Pattern 3：切片过度裁剪或漏给当时客观前置条件**
  - *边界警示*：真实长会话多目标高度交织，若误切掉当时已存在的客观约束，会导致任务欠规格化（全模型 0 解）；必须由 Clean Session 参考解验证兜底（关联 `jkb-oracle-solvability-and-nugget-support-gate`）。
- **Anti-Pattern 4：过度依赖单一来源导致覆盖偏置或隐私违规**
  - *边界警示*：纯生产日志/GitHub 轨迹往往高度集中于高频热门场景（如 [TritonBench](../../../notes/tritonbench.md) 中 Attention 占 20.0%），需配合 [心理测量学蓝图](./psychometric-blueprint-and-grounded-spec.md) 做长尾补盲；且本机开发日志含密钥与专有代码，自动化切片前必须走强制脱敏门禁。
- **证据透明度边界**：[大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md) 为 `partial-access`（X 原帖受登录墙限制，核心“找→切→造→跑”四步法与日志路径经多源二手交叉核验，具体案例数未获一手直读，工程细节应优先以 [EnvOpt](../../../notes/envopt.md) 与 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 一手源码为准）。

## 实证支撑与来源对比

| 来源 | 原始矿脉形态 $D_{\text{raw}}$ | 核心提取/切片机制 | 关键量化实证 |
| :--- | :--- | :--- | :--- |
| [EnvOpt](../../../notes/envopt.md) | 3 基准 1,860 条多轮失败轨迹 | TBM（逐轨迹抽取 → fan-in≤10 层次归并 → 10% 抽检增量补漏） | 仅用弱模型 GPT-5.5 的 TBM 较 GPT-6 Astra Codex-Vanilla 任务模式覆盖 **+18.4 pp**、失败机制覆盖 **+23.2 pp**（BFCL 最高 +31.9 pp），报告反而短 **12%–29%** |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 真实 Agentic-RL 6 子系统生产故障 | 剥离 `.git` + 同事口吻改写 + Builder/Solver 流量信息差 + 4 类环境线索清查 | `Slime TITO` 同款 Opus 5.5 造题过 23/23 隐测、盲做 **0/3 全败**；19 题前沿系统 pass@1 最高仅 **14.0%**（11/19 全员 0 解） |
| [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md) (`partial-access`) | Claude Code / Codex 本机返工日志（`.jsonl`） | 找（真 Gap）→ 切（错误决策前一刻）→ 造（Docker + 禁事后提示）→ 跑（Clean Session） | 确立“单道真实痛点好题胜过宏大合成榜”的自下而上范式 |
| [FlashInfer-Bench](../../../notes/flashinfer-bench.md) | SGLang + ShareGPT 线上推理调用流 | 严格 `const/var` 轴归并 + 按 batch/seq 性能感知去重 | 抽取 **41 个核心推理定义、1,600 个真实负载**，经 `apply()` 热替换仅 **1–2µs（<0.8%）** 开销 |
| [FreshStack](../../../notes/freshstack.md) | Post-2023 新兴技术 Stack Overflow 采纳长问答 | 350–500 token 真实长问题 + 共现标签 GitHub 仓库快照 | 全 5 域 672 题总构造 API 费仅 **$260–$275**（较 ~$20K 人工降本 ~70×） |
| [RSIBench-Infra](../../../notes/rsibench-infra.md) | Terminal-Bench 2.1 真实 Agent 轨迹 | 转写 20 会话 / 894 请求为 128-token 块前缀复用 Mooncake Trace | 真实复现长上下文 prefill、KV 复用与跨机通信瓶颈 |
| [BizFinBench.v2](../../../notes/bizfinbench-v2.md) | 中美股市真实业务平台用户查询 | 聚类脱敏 + 保留错别字/无关噪声 + 三级专家筛查 | 28,860 题中 GPT-5 零样本仅 **61.5%**（人类专家 84.8%），垂类微调模型反被通用模型反超 |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当多批次生产中冻结 Judge 在 `jkb-real-workflow-and-counterfactual-necessity` 或 `jkb-anti-leakage-and-prompt-neutrality` 持续报“题面透题 / 环境泄密 / 漏捕失败机制”时，将新发现的**通用泄密模式**（继权限、异常日志、代码树残留、点名文件之后的第 5、6 类）或 **TBM 归并预算参数**（fan-in、抽检比例）固化回本卡步骤 2–3，并上调本卡 `weight`。
  - 若生产数据证明某领域（如纯创意开放域）缺乏可切片的确定性 $t^*$，应在本卡「适用边界」中精确收窄 `applicable_domains` 并路由至 `bkb-psychometric-blueprint-and-grounded-spec`。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 针对当前具体数据集的日志目录结构、业务领域脱敏正则词表（如特定公司名、内网域名）、以及本轮刚暴露的某单一任务初稿口吻生硬问题，直接以临时上下文补丁注入 `Builder Agent` 运行提示词，验收通过即释放，避免污染长期通用知识库。
