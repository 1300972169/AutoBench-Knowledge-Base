---
object_type: SourceCard
id: src-terminal-bench-trajectory-guide
title: "大bench时代生存指南：如何从 Agent 使用轨迹造出 Terminal-Bench 级别题目"
short_name: "大bench时代生存指南 (JamesZhu1102)"
year: 2026
authors_or_org: "James Zhu (@JamesZhu1102, Benchmarks' Last Exam 创始人 / 前 Kimi)"
source_type: essay
domains:
  - code
  - long-horizon
  - general
raw_categories:
  - "19-Auto-Benchmark-相关工作"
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
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 3
verification_paradigm: execution-sandbox
evidence_level: partial-access
primary_urls:
  paper: ""
  code: ""
  blog: ""
  dataset: ""
  social: "https://x.com/JamesZhu1102/status/2126350662892138733"
one_liner: "James Zhu 提出自下而上（Bottom-up）的终端 Agent 造题实战手册：直接从日常 Claude Code/Codex 本机翻车返工日志中按「找→切→造→跑」四步提炼 Terminal-Bench 级容器化考题，并强调必须通过破坏性反测与盲解正测双重考验判分器（注：X 原帖受登录限制，核心要点经多源二手报道交叉核验）。"
status: active
ingested_at: "2026-12-03"
---

# 大bench时代生存指南：如何从 Agent 使用轨迹造出 Terminal-Bench 级别题目

> **Agent 速览**：这篇由 Benchmarks' Last Exam 创始人 James Zhu（`@JamesZhu1102`）于 2026 年 11 月底发表的实践文章，核心反驳「盲目堆砌大而全排行榜」的造榜思维，倡导**自下而上（Bottom-up）从真实 Agent 翻车返工轨迹中收割高质量单题**。文章给出了极具操作性的四步造题工作流——**找（筛本机日志真实能力 Gap）→ 切（从犯错前一刻剥离杂乱上下文）→ 造（还原客观现场进 Docker 容器且绝不泄漏事后提示）→ 跑（干净会话复现验证）**，并专门提出**“判分器自身也要被考”的双重检验原则**（破坏参考解防漏判、盲跑独立正确实现防过拟合误判）。对 AutoBench `Builder KB` 的 `task-framing` 与 `Judge KB` 的 `question`/`rule-based-quality` 具有高度落地指导价值。
>
> **访问透明度声明（`partial-access`）**：原帖托管于 X（Twitter）登录墙后，未能直接抓取原始正文与完整逐字示例；本文所有技术要点均经多个独立中文科技媒体/摘要源交叉核验还原，**未虚构任何原帖未核实的具体任务数、代码片段或量化实验指标**。

## 1. 基本信息与来源溯源

| 字段 | 内容 |
| :--- | :--- |
| **完整标题** | 大bench时代生存指南：如何从 Agent 使用轨迹造出 Terminal-Bench 级别题目 |
| **作者 / 背景** | James Zhu（`@JamesZhu1102`，Benchmarks' Last Exam 创始人，前 Kimi 成员） |
| **发布时间** | 2026 年 11 月底 |
| **来源类型** | `essay`（一线评测工程实战指南 / X 长文） |
| **证据等级** | `partial-access`（X 原始链接不可免登录直抓；核心观点、四步法与判分器双检机制经多路公开 Web 检索交叉印证；具体细节与案例数量未直接核验，已严格留白不杜撰） |
| **主要链接** | [X 原帖](https://x.com/JamesZhu1102/status/2126350662892138733) |
| **原始调研溯源** | [19-Auto-Benchmark-相关工作.md](../../Benchmark-Collection/19-Auto-Benchmark-相关工作.md) |

---

## 2. 核心架构与方法论（How It Works）

### 2.1 核心理念：为什么“单道好题”胜过“宏大榜单”
- **以真实能力 Gap 为第一性原理**：高质量 Benchmark 的本质不是拼题量，而是定义**具备真实经济/工程价值、且当前主流前沿模型明确做不好**的能力鸿沟（Gap）。
- **天然矿脉就在日常 Session 日志中**：开发者日常使用 Claude Code、Codex 等 Coding Agent 做科研、系统运维与工程开发时，频繁出现「模型在工作区做出糟糕产出 → 人类经几十轮纠偏返工才勉强可用」的真实长程会话；这些真实痛点远比闭门造车的合成玩具题更有区分度与现实意义。

### 2.2 候选轨迹准入标准（什么样的 Trace 值得出题）
并非所有报错或长对话都适合改造成 `Terminal-Bench` 级题目，合格轨迹必须同时满足三点：
1. **确属模型自身能力 Gap（排除信息缺失）**：在模型做出错误决策**之前**，上下文与工作区中已经存在足够线索，模型却做出了「看似合理实则错误」的判断——严格剔除因用户漏给 Context 或外部网络抖动导致的伪失败。
2. **显式返工与结果质变信号**：用户明确表达对产出不满意并要求返工，经过多轮长程纠偏后结果发生显著改善（证明任务客观可改进、且存在明确的“更好标准”）。
3. **高领域价值与难度门槛**：对应软件工程、科学计算、运维排障等高价值痛点，且前沿模型稳定踩坑。

### 2.3 从轨迹到题目的四步实操闭环（找 → 切 → 造 → 跑）

| 步骤 | 核心操作 | 关键工程约束（防污染/防失真） |
| :--- | :--- | :--- |
| **1. 找（Find）** | 检索本机 Agent 会话日志（如 Claude Code 的 `~/.claude/projects/`、Codex 的 `~/.codex/sessions/` 等 `.jsonl` 轨迹），可直接让 Agent 协助批量扫描筛选高返工、真实能力 Gap 会话。 | 过滤「用户没说清」和「环境偶发故障」样本，聚焦信息充分却判断失误的会话。 |
| **2. 切（Cut）** | **从 Agent 做出错误判断的前一刻切入，到其交付不合格产物时终止**；剔除前期查文献、闲聊、无关试错等噪音，只保留解题所必需的最小上下文与工作区初始态。 | 保持独立考点切片的自洽性与最小充分性，避免杂乱历史干扰归因。 |
| **3. 造（Setup）** | 将故障发生前已存在的代码、特定版本依赖、数据与工具打包进独立隔离容器（Docker），形成类似 `Terminal-Bench` 的可复现沙箱，并编写确定性单测/校验脚本（Verifier）。 | **严禁时间线泄漏（Anti-Hindsight Leak）**：只还原当时客观可见的线索，绝不能把人类事后才补充的解题提示强行写进题面。 |
| **4. 跑（Run）** | 在**全新干净上下文（Clean Session）**下让目标模型从同一起点重跑解题，检验原错误是否稳定复现，并横向跑多个模型/Harness 观察难度分布。 | 若旧错误消失，需排查是环境漏装、偶发随机性还是新模型已攻克；若全部模型均挂，需反查题面合理性与可解性。 |

### 2.4 进阶核心：判分器（Verifier）自身也要被考
参考与同期工作 *SessionFarmer*（*Harvesting SWE Benchmarks from Wild Vibe Coding Sessions*, Nov 2026）一致的评测工程理念，写完 Verifier 后必须做**双向压力测试**：
1. **防漏判（Mutation / Negative Check）**：在参考答案/补丁上**故意破坏某项核心需求**，验证测试套件能否敏锐捕获并判为失败（杜绝弱测试放水）。
2. **防误判（Alternative-Solution / Anti-Overfitting Check）**：让一个**未见过参考解**的独立 Agent 给出另一种合法但写法不同的正确实现，验证判分器不会因死板耦合参考解的私有函数名、内部路径或特定编码风格而误判零分。

---

## 3. 关键实验设置与实证结论（Verified Empirical Results）

> **证据边界说明**：本源为实践指南型技术长文而非正式实验论文，且 X 原帖受平台访问限制未能全文直读。经多源二手技术报道交叉验证，可确认的核心内容集中在上述方法论框架、日志定位路径（`~/.claude/projects/`、`~/.codex/sessions/`）、四步切片重构流程与判分器双向校验原则；**原帖是否包含额外统计表、具体题库规模或模型榜单数字目前未获一手核实，故不予臆测记录**。

---

## 4. 对 AutoBench 双知识库的可迁移启示

### 4.1 Judge KB（评价、核验与校准）
- **`question`（真实痛点与反事后提示审查）**：
  - 审查题目是否来自真实能力 Gap（而非人为臆造的玩具难题）；
  - 新增一条极具针对性的 **反事后提示泄漏（Anti-Hindsight-Hint）检查**：对照原始轨迹与重构题面，核查题面是否不当地塞入了原会话中人类在模型翻车后才补充的纠偏提示，或相反地遗漏了当时已有的客观前置信息。
- **`solvability`（干净上下文复现核验）**：要求所有从多轮轨迹提炼的任务必须在 Clean Session 中完成端到端可解性复现，剔除依赖隐式历史状态才可解的伪题目。
- **`rule-based-quality`（判分器双向体检协议）**：把「**破坏参考解测漏判（防假阳）** + **独立盲解测误判（防假阴/防实现过拟合）**」固化为 AutoBench `Judge Agent` 验收所有确定性代码判分器的标准双检清单。

### 4.2 Builder KB（造题、环境与数据合成）
- **`task-framing`（轨迹挖矿式原始数据源 $D_{\text{raw}}$）**：明确把「本机/团队生产级 Coding Agent 的多轮返工轨迹日志（`.jsonl`）」列为 AutoBench Builder 的一级高质量原始输入源，并按「上下文充分 ∧ 显式用户返工 ∧ 纠偏后质变」三联过滤器自动挖掘候选种子。
- **`env-runtime`（故障前夕精准切片与容器还原）**：建立「决策分叉点前夕切片（Pre-Error Slicing）」机制——在轨迹中定位错误决策节点 $t^*$，将其前一刻的文件系统、依赖版本与客观可见线索固化为不可变 Docker 镜像。
- **`probe-filtering`（双盲 Verifier 自检与 Clean-Session 难度复测）**：在 Builder 生成 Verifier 后自动派生两类验证探针（变异损坏补丁 + 盲写替代实现），全部通过后再投放多模型 Clean Session 复跑，过滤偶发波动题与全死题。

### 4.3 Auto-Research 闭环与演化机制
- **“生产即造题”飞轮接口**：提供了一种与纯合成造题互补的持续数据回流路径——日常 Agent 在真实业务中每次暴露的能力短板都能自动沉淀为新的回归考题，驱动 Benchmark 随真实前沿痛点自然演化，而非在封闭合成空间内自嗨饱和。

---

## 5. 局限性、失败模式与边界条件

1. **原始文献访问受限（`partial-access`）**：因 X 帖子需登录访问，无法核验原作者可能附带的具体 Prompt 模板、脱敏脚本细节或实际案例失败率，直接复现时需结合 [EnvAudit](./envaudit.md) 与 `SessionFarmer` 等公开实现补齐工程细节。
2. **隐私与脱敏风险**：个人或企业真实 Agent 会话日志常包含专有代码、密钥、内部域名与业务数据，自动化切片与容器化前必须引入严格的脱敏与机密清理步骤。
3. **切片边界的人为主观性**：真实长会话中多个子目标高度交织，准确识别“错误发生前到底哪些上下文是客观必需、哪些是事后提示”在高度自动化的流水线中较容易误切，可能引发欠规格化（导致全部模型失败）或过度提示（导致题目过易）。
4. **领域适用边界**：本指南最契合「具备明确文件系统/命令行状态与确定性验收标准」的软件工程、科研计算与运维终端任务，对缺乏客观单测的纯开放创意/审美类任务需结合 [EvalOpt](./evalopt.md) 或 [Soft-SVeRL](./soft-sverl.md) 的 Rubric/偏好机制。

---

## 6. 关联知识图谱与检索线索

- **本批核心方法横向关联**：
  - 判分器“防漏判”的自动化实现直接对应 [EnvAudit](./envaudit.md)（对抗 Exploit + 金标准门控 + 变异测试），且 EnvAudit 实际审计并修复了 Terminal-Bench 2.0/2.1 的判分漏洞；
  - 与 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) 形成「真实开发翻车轨迹驱动（Bottom-up）」vs「精选科学 Grounding 语料驱动（Top-down）」的两条互补造题路径；
  - 与同期自动化论文 `SessionFarmer`（*Harvesting SWE Benchmarks from Wild Vibe Coding Sessions*）高度呼应。
- **其他跨库关联 ID**：`src-envopt`（白盒正负例契约测试对应“防漏判/防误判”）、`src-frontiercowork`（Harbor 真实专业工作流）、`src-swe-gym`。
- **检索关键词**：`大bench时代生存指南`, `JamesZhu1102`, `Terminal-Bench`, `trajectory-to-task`, `找切造跑`, `clean session`, `防漏判`, `防误判`, `SessionFarmer`, `partial-access`。
