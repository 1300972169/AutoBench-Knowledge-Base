---
object_type: BuilderPattern
id: bkb-single-source-of-truth-world-scene-task
title: "World → Scene → Task 单一真值源派生（Single Source of Truth Derivation）"
stage: env-runtime
priority: P0
weight: 0.96
confidence: high
status: active
applicable_domains:
  - general
  - cowork
  - long-horizon
  - multimodal
  - infra
  - finance
trigger_conditions:
  - "需要构建多轮状态交互环境、多服务工作区或带对照实验的复杂合成基准"
  - "历史上出现题干描述、初始数据库/文件状态、用户模拟器事实与判分器检查项互相矛盾（三套口径漂移）"
  - "需要从同一领域物理/数学规则或算子定义批量采样参数化任务变体与对应 Checker"
sources:
  - src-envopt
  - src-coworkenv
  - src-mediastormbench-cameralog
  - src-flashinfer-bench
  - src-frontiercowork
related_judge_patterns:
  - jkb-whitebox-contract-and-mutation-audit
  - jkb-oracle-solvability-and-nugget-support-gate
  - jkb-equivalence-and-bidirectional-verifier-audit
last_updated: "2026-12-03"
---

# World → Scene → Task 单一真值源派生（Single Source of Truth Derivation）

> **一句话原则**：严禁分别独立编写“初始环境状态、用户任务题干、用户模拟器规则、最终判分脚本”四套文本；必须先构建确定性可重置的 **World / Scene 实体世界或单一语义代码库**，从中选定真实存在的目标实体固化为唯一结构化真值 `data`，再由此**同步派生**公开题干、角色可见事实、多阶段挂载包与状态优先 Checker。

## 核心合成原理

可执行环境合成中最致命、最隐蔽的失效模式不是代码报错（`SyntaxError`），而是 **[EnvOpt](../../../notes/envopt.md) 揭示的“可执行实现失真（Unfaithful Realization）”**：环境能无错跑通，但题干提到的订单号在初始数据库里拼写不同、用户模拟器在首轮就把本应通过工具/追问才能拿到的私有信息直接说了出来、或者 Checker 检查的字段名与工具写入的审计键完全脱钩。

单一真值源（Single Source of Truth, SSoT）通过**层次化抽象 + 自顶向下同步派生**根除多端漂移：
1. **三层层次封装（`World → Scene → Task`）**：[EnvOpt](../../../notes/envopt.md) 将底层可重置状态/工具/角色归属/公共业务规则封装进 `World`，用 `Scene` 适配特定工具视图、角色权限与交互策略（所有动作统一走最终 `scene.execute`），再由 `Task` 从同一 `Scene` 采样具体任务实例。
2. **先 `setup` 后 `make_task` 再同步派生三端契约**：先用固定种子调用 `setup` 构造真实状态世界并计算 `state_fingerprint`（校验确定性重置与跨实例零串味）；再由 `make_task` 从**已真实存在的实体**中选定可行目标一次性写入结构化字典 `data`；公开 `request`、用户侧 `user_facts`/`user_rules` 与 `check` 验证逻辑全部**读取同一份 `data` 派生**。
3. **跨领域通用同构性**：这一原则不仅适用于交互沙箱，同样统治了服务编排（[CoworkEnv](../../../notes/coworkenv.md) 四元组 `(u, s^0, A, G)` + 12 服务目录与 `mock_today`）、多模态物理基准（[MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) 以单一 `curves.py` 公式库同步生成调色负例、合成自然图/色卡/重编码集、规范文档与零训练解析基线）与算子协议（[FlashInfer-Bench](../../../notes/flashinfer-bench.md) `Definition` 唯一语义真值且严禁可选参数开关）。

## 操作配方（Builder Agent Recipe）

### 步骤 1：设计可重置的 `World` 与 `Service Catalog`
1. **明确状态容器与工具契约**：
   - 将领域状态拆分为可序列化的底层实体表/文件树（如 [CoworkEnv](../../../notes/coworkenv.md) 的 12 类标准化 JSON Service Catalog：`calendar / contacts / crm / finance / gmail / helpdesk / inventory / kb / ocr / scheduler / todo / config`），并显式声明共享主键（如 `customer_id`）实现跨服务实体联动。
   - 若任务含时效性逻辑（如 SLA 超时、财报截止、历史交易日），必须在 `World` 顶层强制注入单一时间锚点 **`mock_today`**（[CoworkEnv](../../../notes/coworkenv.md)），禁止任何工具或判分器调用系统当前时钟 `datetime.now()`。
2. **反歧义严格定义原则（Anti-Ambiguity Schema）**：借鉴 [FlashInfer-Bench](../../../notes/flashinfer-bench.md)，在工具/算子 `Definition` 中清晰区分编译期固定 `const` 轴与运行期可变 `var` 轴，**禁止在单一定义内塞入改变核心行为的可选输入或隐式开关 Flag**——行为存在实质差异时必须拆成独立 `Definition` / `Scene`。
3. **确定性重置与交错隔离校验**：每次 `setup(seed)` 后立即计算初始世界状态的加密哈希 **`state_fingerprint`**，自动化验证：① 同 seed 重复初始化指纹 100% 一致；② 多实例交错执行后状态互不污染。

### 步骤 2：在 `Scene` 层强制收敛执行入口与多阶段释放
1. **单一执行总线**：所有工具调用（无论由 Agent 发起、用户模拟器触发还是白盒测试驱动）一律经过 `scene.execute`，统一记录有序执行轨迹与服务审计日志（如 `updated_tickets`、`sent`），杜绝绕过审计直接改内存状态。
2. **多阶段时间线挂载（针对长程动态适应任务）**：参照 [FrontierCowork](../../../notes/frontiercowork.md)，将动态变更事件按阶段放入 `steps/<stage>/`，仅在到达对应阶段时将新指令、变更邮件（本地 Email Workbench）或 Operator 放行通知按需挂载进工作区，同时为前置冻结产物签发哈希收据防止后期误覆盖。

### 步骤 3：严格按 `setup → make_task(data) → derive(request, user_facts, check)` 实例化
1. **实体绑定采样**：在已初始化的 `World/Scene` 上查询真实实体与干扰记录（Distractors，如紧急但未超时的工单），选定目标组合与约束参数，全部写入单一不可变真值对象 `task.data`。
2. **三端同步派生（禁止手工三写）**：
   - **`request`（Agent 可见公开题干）**：由 `task.data` 渲染自然语言委托（保留职场口语度但不偏离 `task.data` 实体约束）；
   - **`user_facts` / `user_rules`（仅用户模拟器可见）**：从 `task.data` **显式白名单筛选**用户掌握的私有事实与回复边界（绝不把完整 `World` 状态或 `task.data` 全部字段倾倒给用户模拟器）；
   - **`check`（状态优先判分器）**：直接引用 `task.data` 生成数据库/文件终态断言、有序时序取证谓词与 Guard 不变式（优先走确定性状态校验，且严禁将初始已满足条件计入免费基础分；配合 `jkb-whitebox-contract-and-mutation-audit` 验收）。

### 步骤 4：物理/数学单一公式库的多路同步派生（非交互/多模态场景）
当任务锚定精确物理、金融或硬件数学规范时，参照 [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) 构建单一代码真值库（如 `curves.py`），用同一套函数同步产出四类资产：
1. **高仿真难负例**（如官方逆公式还原至 Rec.709 后做低反差仿 Log 欺骗调色）；
2. **反事实与控制合成集**（去场景先验合成图、标准色卡、同语义异属性重编码集）；
3. **In-Context 规范摘要文档**（供分级支架评测使用，与代码公式 100% 同口径）；
4. **零训练解析上限基线**（直接验证任务信息论可解性与物理边界）。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：先写 Prompt 再倒推拼凑环境和 Checker**
  - *实证风险*：导致 [EnvOpt](../../../notes/envopt.md) 总结的典型失真——题面约束与底层数据库字段不匹配、或 Checker 仅校验终态而漏检交互时序（让“先撒谎声称已投递、后补投递”拿满分）。
- **Anti-Pattern 2：伪多样性（只改随机姓名/订单 ID）**
  - *实证风险*：[EnvOpt](../../../notes/envopt.md) 明确禁止仅替换随机字符串/ID 充数；`make_task` 必须通过改变拓扑分支、冲突实体数量、权限/回退链条与干扰项结构来产生真实结构多样性。
- **Anti-Pattern 3：把整份 `World` 状态直接塞进用户模拟器上下文**
  - *实证风险*：用户模拟器在首轮无意泄露本应由 Agent 主动检索或追问才能获得的隐藏事实（如私有取件时间），瞬间击穿信息澄清评测目标（[EnvOpt](../../../notes/envopt.md)）。
- **Anti-Pattern 4：将“未修改无关文件”设为正项得分而非 Guard**
  - *实证风险*：[EvoCowork](../../../notes/evocowork.md) 720 次白盒审计暴露 15/16 道 Spreadsheet 题和 6 道 Document 题因给“保护区未改动”赋正权，导致空输出目录仍残留 0.05–0.25 免费分；安全/不变式约束必须按 [EnvOpt](../../../notes/envopt.md) 放入零免费分 `guards` 熔断项。

## 实证支撑与来源对比

| 来源 | 单一真值源架构形态 | 同步派生对象 | 关键量化实证 |
| :--- | :--- | :--- | :--- |
| [EnvOpt](../../../notes/envopt.md) | `World → Scene → Task`（`setup` + `state_fingerprint` → `make_task(data)`） | 公开 `request` + 白名单 `user_facts` + 状态优先 `check`（含 Guard/Component 与 `final_binary_v1`） | GRPO 可学习任务率由 Codex-Vanilla 的 **21.4% 跃升至 58.5%（2.7×）**；三基准均值提升 **+6.36 ~ +16.22 pp** |
| [CoworkEnv](../../../notes/coworkenv.md) | 任务四元组 $(u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$ + 12 服务目录 + `mock_today` | 跨服务初始 Fixtures + 5 种原子检查原语 Grader 模板 | 同一套 Harbor 环境无缝驱动 SFT（Claw-Eval **46.6 → 64.1**）与 4 种在线 RL（GiGPO **+14.1**、GDPO Multi-turn **+29.0**） |
| [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) | 单一厂商白皮书公式代码库 `curves.py`（12 条公式） | 77 段调色负例 + 600 帧合成场景 + 标准色卡 + 重编码集 + 规范文档 + 解析公式基线 | 彻底消除数据/文档/基线口径漂移；公式基线在合成色卡 **1.00** / 真实色卡 **0.83** / 合成自然图 **0.71**，反衬 11 个 VLM 仅 **≤0.20** |
| [FlashInfer-Bench](../../../notes/flashinfer-bench.md) | FlashInfer Trace 四元组（严禁可选参数/隐式 Flag） | 唯一 PyTorch `run` 语义规范 + 1,600 真实负载 + 多语言 Solution + 不可变 Evaluation | 被 NVIDIA [SOL-ExecBench](../../../notes/sol-execbench.md) 直接继承扩展至 235 题（含反向传播与 NVFP4） |
| [FrontierCowork](../../../notes/frontiercowork.md) | 任务形式化 $(s_0, g, \mathcal{U}, \mathcal{E}, B, V)$ + `steps/<stage>/` | 按阶段释放的本地 Email / Operator / ERP 状态 + 哈希锁定前置产物 | 覆盖 6 专业域 120 题（97% 具跨资源依赖），全部通过六道专家放行门禁 |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 若冻结 Judge 在 `jkb-whitebox-contract-and-mutation-audit` 或 `jkb-oracle-solvability-and-nugget-support-gate` 中反复报告“题干与初始状态不一致 / 用户模拟器泄密 / 空提交残余正分 / 时钟漂移”，应将对应的**程序化脚手架硬校验**（如强制 `state_fingerprint`、`mock_today` 静态检查、Guard 零免费分校验）固化进本卡步骤 1–3 并维持高 `weight`（0.95+）。
  - 跨项目复用的通用服务目录 Schema（如标准文件系统、SQLite、Email/Ticket 审计键命名规范）可沉淀为本卡标准化模板参考。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 针对当前具体业务的特定数据库表结构、实体命名风格、业务字段约束及单次 `Scene` 实现时的局部 Debug 上下文，仅保留在当前 `Builder Agent` 会话与 `Env Builder` 子任务上下文中，不写入通用 KB。
