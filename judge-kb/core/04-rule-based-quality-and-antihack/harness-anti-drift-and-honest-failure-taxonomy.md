---
object_type: JudgePattern
id: jkb-harness-anti-drift-and-honest-failure-taxonomy
title: "评测防漂移版本契约、基建故障诚实归因（Hard-Error over Silent-Zero）与运行健康探针"
dimension: rule-based-quality
priority: P1
weight: 0.89
confidence: high
status: active
applicable_domains:
  - general
  - infra
  - code
  - cowork
  - retrieval
  - multimodal
  - auto-research
trigger_conditions:
  - "审查评测 Harness、推理网关、Judge 后端与数据解析层是否存在静默配置漂移或伪 0 分污染（s^(4)）"
  - "跨模型、跨版本、跨脚手架或多轮 Auto-Research 迭代对比分数前，核查实验条件可比性契约"
  - "排查长程/高思考预算评测中的隐式客户端超时、Chat Template 序列化故障、流式偏差与空转实验"
sources:
  - src-gbench
  - src-deepsearchqa
  - src-evocowork
  - src-agenticrl-bench
  - src-rsibench-infra
  - src-specengineeringbench
  - src-autoautoresearch
  - src-browsecomp-plus
  - src-coworkenv
  - src-bankertoolbench
related_builder_patterns:
  - bkb-recipe-runtime-and-harbor-containerization
  - bkb-behavior-probe-and-solvability-bucketing
last_updated: "2026-12-03"
---

# 评测防漂移版本契约、基建故障诚实归因（Hard-Error over Silent-Zero）与运行健康探针

> **核心定位（$s^{(4)}$ · Quality）**：大量“模型暴跌 10 分”或“某轮演化奇迹涨点”并非来自算法变化，而是源于**静默的 Harness 漂移、把容器/API 故障静默算成模型 0 分、SDK 暗藏的 600 秒硬超时、服务端 Chat Template 损坏，或把继承上游配方错算成策略净增量**。本判准要求所有严肃评测建立**双哈希版本契约、三态诚实报错分类、模板/进度健康探针与防静默丢弃完整率校验**。

---

## 核心判准与问题定义

跨 10 项工业与学术评测基座的实战血泪总结出五条防评测失真铁律：

1. **`(subject_id, scaffold_id)` 十一字段防漂移契约与诚实可比性标签（[gBench](../../../notes/gbench.md)）**：
   - 将每次评测的实验条件拆分为 **Subject 轴**（2 字段：`model_checkpoint`, `quantization`）与 **Scaffold 轴**（9 字段：`prompt_version`, `schema_version`, `scoring_version`, `tool_permissions`, `attempts`, `decode`, `dataset_snapshot`, `serving_environment`, `load_shape`），分别计算哈希。**仅当 `scaffold_id` 严格锁定时，不同 `subject_id` 的分数才构成合法模型对比**。
   - **禁止静默环境变量与自动追 `main`**：代码读取的每个环境变量必须显式注册进 `RUN_SHAPING_*` 或 `NON_RUN_SHAPING_ENV`，否则单测直接失败；外部套件锁死精确 Commit SHA 与指纹（`GOLDEN_SCORING_FP`），绝不自动追踪 `main` 分支，晋升必须为人工显式决策。
   - **诚实披露不可比性**：凡存在子集采样、分片未全、替换上游检索/嵌入服务（如用 Gemini Grounded Search 替原版搜索）、更换裁判模型或更改采样参数，必须自动打标 `leaderboard_comparable = false` 并逐项输出 `leaderboard_comparable_reason`（[gBench](../../../notes/gbench.md)、[DeepSearchQA](../../../notes/deepsearchqa.md)）。
   - **固定开源 Judge 防闭源漂移**：[BrowseComp-Plus](../../../notes/browsecomp-plus.md) 针对闭源 `GPT-4.1` 可能静默更新或下线的风险，对标并迁移至固定权重开源裁判 `Qwen3-32B`（平均分差 **< 1%** 且排序高度一致）。
2. **Hard-Error over Silent-Zero：基建错绝不伪装成模型 0 分**：
   - [gBench](../../../notes/gbench.md) 确立三态退出码铁律：`0` = 全支柱正常；`1` = 模型裁决失败；**`2` = Harness/基建故障（优先级严格高于 `1`）**——凡容器缺失、API Key 失效、Tokenizer 加载失败或无有效场景，一律输出 `infra_required` / `withheld`（通过率 `null`），绝不静默返回 0 分。
   - 同构实证遍布全领域：
     - [DeepSearchQA](../../../notes/deepsearchqa.md) 严格分离“模型输出空文本（记 0 分）”与“Judge 输出非法 JSON / 搜索后端宕机 / 工具异常（标 `HARNESS_ERROR` 剔除分母）”；
     - [EvoCowork](../../../notes/evocowork.md) 将渲染器/VLM/Provider 故障独立标记为基建故障；同时暴露代码级自进化 AHE 因新增完成检测对 `list` 调 `.split("\n")` 抛 `AttributeError` 导致 **25.8%（31/120）** 运行崩溃（崩溃样本均分仅 6.04，洁净 89 题上反而 +6.41），证明崩溃必须显式归因；
     - [RSIBench-Infra](../../../notes/rsibench-infra.md) 中 `Claude Opus 5.5` 有 10 题触发 API 安全策略 400 中止，论文诚实仅在 10 个有效题上报告而不混算 0 分；
     - [CoworkEnv](../../../notes/coworkenv.md) 在 RL 阶段遇到缺失奖励直接丢弃、不完整或基建失败的 rollout group 拒绝并重试，不污染优势估计；
     - **对称铁律（禁丢弃崩溃虚抬均分）**：[SpecEngineeringBench](../../../notes/specengineeringbench.md) `specbench score --require-complete` 强校验 100/100 实例完整，且明确空提交计入全集均值但不污染 pooled HP 分母。
3. **拆除隐式客户端超时、流式重组偏差与非技能等待噪声**：
   - **隐藏超时与进度驱动心跳（[gBench](../../../notes/gbench.md) `EndpointRelay`）**：2026-10-10 冒烟实测抓出 `litellm 1.87` 暗藏 **600 s** 客户端超时并重试 3 次，静默斩断 12+ 次合法长解码；同时发现 254K-token 超长 Prefill 期间 Token 计数静止 12.5 s 易触发误杀，于是改为结合流式事件与 `vllm:kv_cache_usage_perc` 心跳监测（330 s 真卡死才报 `stalled_no_tokens`），并保持字节透传避免 vLLM 流式重组在 `finish_reason` 与尾换行上的语义偏差。
   - **剔除非技能基建等待（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）**：发题前发现 `Terminus-2` 每次命令后休眠，令 743 s 训练步有 **601 s 在干等**（加速比上限锁死 1.19×），改用无休眠 Harness 并支持步间热重载后，单步降至 223 s、16 小时有效训练步从 **23 步增至 93 步**；
   - **Harness 成本/耗时耦合审计（[BankerToolBench](../../../notes/bankertoolbench.md)）**：OpenCode / OpenHands / Goose 质量分差 ≤2 分，但成本与耗时相差 **2 倍以上**（OpenHands 1,771 s / $2.32 vs OpenCode 977 s / $1.10），不锁定 Harness 即无法公平比较效率。
4. **运行前健康探针与隐蔽数据解析陷阱排雷**：
   - **Chat-Template 孪生诊断对（[gBench](../../../notes/gbench.md)）**：将 `template_tool_response` / `template_multi_turn` 与单轮纯文本 `*_twin` 成对测试——若敏感题挂而孪生题过，即坐实是推理服务端模板序列化故障而非模型能力退化；同时从模型 Tokenizer 自动提取全部特殊 Token 实时扫描输出防脚手架泄漏。
   - **`smoke_replies=N` 极速连通冒烟**：中继放行前 $N$ 轮回复后截断并核验下一请求消息列表增长（`follow_up_arrived`），几分钟验证整个 Agent 循环活体连通。
   - **静默解析陷阱**：[DeepSearchQA](../../../notes/deepsearchqa.md) 暴露 4 道合法标准答案为字面 `"None"` 的题目若用 `pandas.read_csv` 会被静默转 `NaN` 致判分崩溃，必须使用原生 `csv` 模块。
5. **运行时追踪抓“空转实验”与剥离继承贡献（[AutoAutoResearch](../../../notes/autoautoresearch.md)）**：
   - 通过三层 Parity 与 **Runtime Tracing**（沿工厂→覆写→消费算子全程追踪），成功捕获“重复优化器归属”“请求参数未生效”等表面跑完实则空转的假实验；
   - 通过 **Generated-Code Audit** 检查编译器最终产物（证实 `pow(2)` 已被 Inductor 降级为 `mul`）避免无效提案；
   - 严格区分 **Preliminary vs Coordinator Qualified** 且禁止倒填时间戳，并强制拆账剥离“早拿到上游已验收继承配方”的红利（实测解释了 **97.79%–100%** 的相对基线改进面积）与本轮策略的净增量贡献。

---

## 可执行检查清单（Judge Agent Checklist）

`Judge Agent` 审计评测 Harness 与实验报告的可信度及防漂移完整性时，按以下 6 项逐条核验：

- [ ] **D1. 双哈希版本契约与可比性声明核验（Versioning & Comparability Contract）**
  - 检查每次评测报告是否完整记录 `subject_id`（模型权重/量化）与 `scaffold_id`（Prompt/Schema/判分器版本/工具权限/尝试次数/采样解码/数据集快照/推理服务环境/Harness 版本），并锁定精确 Commit SHA / 镜像 Digest（严禁绑动态分支名）。
  - 检查是否存在偏离官方协议的替代组件（如替换检索器、子集抽样、更换闭源 Judge 版本）；若有，核查是否显式标注 `leaderboard_comparable: false` 及原因，并优先审查是否已对标迁移至固定权重开源 Judge（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)、[gBench](../../../notes/gbench.md)）。
- [ ] **D2. 诚实故障分类与完整率校验（Hard-Error Taxonomy & Completeness）**
  - 检查错误日志与评分脚本是否严格区分三态：① **模型合法失败/空文本输出**（计 0 分）；② **Harness/基建/API/渲染器/裁判解析故障**（标 `HARNESS_ERROR` / `infra_required` / exit 2，绝不静默归零或污染优势估计）；③ **被测实例完整率校验**（如 `--require-complete`，严禁静默丢弃崩溃样本虚抬均分，须在报告中单独披露有效题数与崩溃归因，参考 [gBench](../../../notes/gbench.md)、[SpecEngineeringBench](../../../notes/specengineeringbench.md)、[RSIBench-Infra](../../../notes/rsibench-infra.md)）。
- [ ] **D3. 隐式超时、流式透传与非技能等待审计（Timeout, Streaming & Idle Audit）**
  - 核查底层 SDK（`litellm`、OpenAI/HTTP 客户端）与服务端之间是否存在暗藏的 600 s / 1,800 s 隐式超时截断，长思考/长上下文任务是否采用**进度心跳监测**（如流式 token + KV-cache 活性）而非盲目短超时；
  - 核查评测中继是否保持原生字节透传（防流式重组改变工具调用或 `finish_reason`），以及单步耗时中“非技能基建等待（休眠/冷启动重载）”占比是否已被压低至不影响排序（[gBench](../../../notes/gbench.md)、[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。
- [ ] **D4. 模板健康孪生探针与数据解析防雷检查（Template Twin & Parser Pitfalls）**
  - 面向开源模型部署与多轮工具评测，核查开跑前是否通过了**多轮/工具 vs 单轮纯文本孪生对**冒烟检查及 Tokenizer 特殊定界符泄漏扫描（排除服务端 Chat Template 故障误背模型锅）；
  - 核查数据加载层是否避开了 `"None"` / `"NA"` / `"null"` 被 `pandas` 静默转为 `NaN` 等解析静默 Bug（[DeepSearchQA](../../../notes/deepsearchqa.md)）。
- [ ] **D5. 参数生效追踪与代码改动回归烟雾测试（Runtime Tracing & Regression Smoke）**
  - 对涉及 Harness 修改、训练/推理参数覆写或自进化代码改动的评测，核查是否执行了**运行时参数消费追踪**（防修改未生效的空转实验，[AutoAutoResearch](../../../notes/autoautoresearch.md)）与**异构消息格式回归烟雾测试**（防 `list` vs `str` 类型异常造成大面积崩溃，[EvoCowork](../../../notes/evocowork.md)），以及是否具备 `smoke_replies=N` 端到端连通验活机制。
- [ ] **D6. 验收状态分离与继承贡献拆账检查（Qualification & Attribution Audit）**
  - 在多轮迭代/多 Agent 对比评测中，核查是否严格区分“自测初步结果（preliminary）”与“冻结独立验收结果（qualified）”、不倒填时间戳，并排查是否因**不同实验组继承起点不同**而将上游红利误算成当前策略净提升（[AutoAutoResearch](../../../notes/autoautoresearch.md)）。

---

## 反模式与常见 Reward Hack / 失效案例

| 工程失真 / 失效案例 | 来源与精确实证 | 造成的评估污染 |
| :--- | :--- | :--- |
| **SDK 隐藏 600 秒超时静默斩断长推理** | [gBench](../../../notes/gbench.md) 2026-10-10 全量冒烟揭露 SWE-agent 底层 `litellm 1.87` 暗藏 600 s 超时重试 3 次，静默截断 **12+ 次**合法长解码轮次。 | 慢思考推理模型被静默判错或丢弃，分数严重低估且无显式告警。 |
| **超长 Prefill 误触发假卡死熔断** | [gBench](../../../notes/gbench.md) 实测 182K/254K-token Prefill 期间 Token 计数器静止 **7.3 s / 12.5 s**，单纯看 Token 计数误报 `stalled_no_tokens`（加 `vllm:kv_cache_usage_perc` 后 2/2 恢复正常）。 | 长上下文能力最强的模型反而在高压测下被 Harness 误杀。 |
| **基建/API 故障静默算成模型 0 分** | [gBench](../../../notes/gbench.md) 批判静默 0 分与伪替代分；[RSIBench-Infra](../../../notes/rsibench-infra.md) 中 Opus 5.5 有 10 题因安全策略 API 400 中止，若混算 0 分会令其均值直接腰斩。 | 把运维故障、配额限流或审查拦截混入模型智力排名。 |
| **Harness 代码自进化引入 25.8% 运行崩溃** | [EvoCowork](../../../notes/evocowork.md) 中 AHE 新增完成检测对列表型消息调 `content.split("\n")` 抛 `AttributeError`，导致 **31/120（25.8%）** 崩溃（均分 6.04），拖垮整盘成绩（洁净 89 题反超 $H_0$ +6.41）。 | 一次未测边界类型的代码 Bug 掩盖策略真实收益，误导演化决策。 |
| **非技能休眠等待锁死加速上限** | [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 发现 `Terminus-2` 休眠机制令 743 s 训练步有 **601 s 干等**，即便 GPU 时间为 0 加速比也封顶 **1.19×**。 | 基准测的变成“谁的 Harness 不睡觉”而非系统优化能力。 |
| **`pandas` 把合法答案 `"None"` 吃成 `NaN`** | [DeepSearchQA](../../../notes/deepsearchqa.md) 4 道合法空集题标准答案字面为 `"None"`，用 `pandas` 读取会静默转 `NaN` 导致判分逻辑失灵。 | 静默丢分或评判崩溃，隐蔽极深极难察觉。 |
| **“空转实验”与继承红利误归因** | [AutoAutoResearch](../../../notes/autoautoresearch.md) 抓出重复优化器归属与未消费超参的空转实验，且发现在对照组中“早拿到上游继承配方”解释了 **97.79%–100%** 的相对改进面积。 | 把无效改动或起点优势误当成有效算法/策略升级写进知识库。 |

---

## 实证支撑与来源对比

| 来源 | 核心防漂移与诚实归因机制 | 关键量化与工程实证 | 核心贡献维度 |
| :--- | :--- | :--- | :--- |
| [gBench](../../../notes/gbench.md) | 11 字段 `(subject_id, scaffold_id)` + 未登记 env 单测失败 + exit `0/1/2` + 模板孪生对 + `EndpointRelay` 进度心跳 | 抓出 `litellm` 600 s 隐藏超时（12+ 截断）、254K Prefill 12.5 s 静止与 2 类 vLLM 流式重组语义差 | 评测基础设施防漂移工业标杆 |
| [DeepSearchQA](../../../notes/deepsearchqa.md) | 空文本(0分) vs `HARNESS_ERROR`(剔除分母) + 原生 `csv` 防 `"None"→NaN` + 锁死 Judge 版本 | 900 题官方 `gbench` 协议规范与 `leaderboard_comparable` 原因枚举 | 数据解析边界与基建故障解耦 |
| [EvoCowork](../../../notes/evocowork.md) | 渲染/VLM 故障独立标记 + 崩溃归因解剖 | AHE 因 `AttributeError` 致 **31/120 (25.8%)** 崩溃，洁净子集反超 **+6.41** | 代码自进化回归烟雾测试警示 |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 剖析等待占比剔除休眠 Harness + 步间热重载 | 去掉 601/743 s 干等后有效训练步 **23 → 93 步**，单步 743 s → 223 s | 消除长程任务非技能基建噪声 |
| [AutoAutoResearch](../../../notes/autoautoresearch.md) | 3 层 Parity + Runtime Tracing + Generated-Code Audit + 剥离继承贡献 + Coordinator 独立验收 | 继承配方可用性解释 **97.79%–100%** 改进面积；监测 35 面板验收阻塞 | Auto-Research 防空转与净归因 |
| [SpecEngineeringBench](../../../notes/specengineeringbench.md) | `specbench score --require-complete` + 空提交不污染 pooled HP | 强制校验 100/100 实例完整防丢弃崩溃虚抬均分 | 完整性记分与分母一致性 |
| [BrowseComp-Plus](../../../notes/browsecomp-plus.md) | 闭源 GPT-4.1 → 固定开源 `Qwen3-32B` Judge 迁移对标 | 平均分差 **< 1%** 且排序高度一致，消除闭源下线/漂移 | 裁判后端长期可复现锚定 |
| [RSIBench-Infra](../../../notes/rsibench-infra.md) | API 策略 400 中止单列有效题数 + `Faster Rate > 1.10×` 滤噪 | Opus 5.5 诚实报 10 有效题而非混算 0 分 | 跨云/跨 API 诚实口径报告 |
| [BankerToolBench](../../../notes/bankertoolbench.md) | 三套 Harbor Harness（OpenCode/OpenHands/Goose）横向消融 | 质量差 **≤ 2 分**但耗时与成本差 **> 2×**（$1.10 vs $2.32） | Harness 纳入可比性契约实证 |
| [CoworkEnv](../../../notes/coworkenv.md) | 缺失奖励丢弃 + 基建失败 rollout group 拒绝重跑 | 防止脏环境回报污染 GRPO/GDPO/GiGPO 优势估计 | 在线 RL 评测与训练健康防线 |

---

## 演化与校准笔记（供后续实战修订）

- **初始先验权重依据**：`weight: 0.89`（`P1`）。本条属系统级评测可靠性基础设施审计，在单题语义审查时不直接打分，但在**整套 Benchmark 评测流水线验收、跨模型横向对比审计与 Auto-Research 棘轮晋级判定**时具备核心否决力。
- **Phase-1 校准期调权与修订触发条件**：
  - **升格 P0 / 上调权重（`0.89 → 0.95`）**：当进入多模型跨 Harness 榜单对标或长程（>30 min/题）多轮沙箱评测时，一旦复现出超过 2% 的异常零分源自超时/模板/解析/API 错误，立即提升本条触发优先级并强制前置执行 `D2–D4` 冒烟探针。
  - **严格维护“不自动漂移”纪律**：本条本身直接制约 复盘更新 Agent 的日常行为——任何涉及升级 Judge 模型版本、调整解码温度、改动超时上限或修改评测脚本的变更，都必须触发 `scaffold_id` 变更标记并重新校验历史基线，绝不可静默覆盖后拿新旧分数直接作差。
  - **回滚保诊断要求**：若因新增某项健康探针（如过严的超时心跳阈值或过严的模板定界符黑名单）导致误把健康长思考请求判为 `HARNESS_ERROR` 而回滚，必须记录具体的“模型/上下文长度/Prefill 静止秒数/误报日志”，更新阈值后再上线。
- **待追踪演化日志**：
  - `[2026-12-03 | init]`：以 `gBench`、`DeepSearchQA`、`AutoAutoResearch` 与 `EvoCowork` 为核心构建防漂移与诚实归因协议。
