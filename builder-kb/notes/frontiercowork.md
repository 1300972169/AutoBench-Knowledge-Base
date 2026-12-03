---
object_type: ReadingNote
kb_type: builder
id: bnote-frontiercowork
source_id: src-frontiercowork
title: 'FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work'
short_name: FrontierCowork
year: 2026
authors_or_org: Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)
source_type: benchmark
domains:
- cowork
- office
- long-horizon
- multimodal
raw_categories:
- 07-Cowork-和多轮交互-Benchmark
- 08-Long-Horizon-Benchmark
- 14-Office-Task-Benchmark
relevance: 5
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: https://arxiv.org/abs/2611.41685
  code: https://github.com/nf202/FrontierCowork
  blog: ''
  dataset: ''
  social: ''
one_liner: 清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。
status: active
ingested_at: '2026-12-03'
primary_stage: task-framing
builder_stages:
- task-framing
- env-runtime
- ground-truth
- difficulty-scaling
---

# FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work

> **论文总览**：清华大学（2026-11）发布的 120 题专业协同基准，从**时间轴**（工作接续、长程执行、动态适应）与**空间轴**（需求发现、跨资源依赖、多模态接地）系统刻画六大 Cowork 挑战（每题平均交织 3.9 项挑战），覆盖 Office / 沟通 / 科研 / 工程 / 商业运营 / 媒体设计 6 领域 21 种任务形态，全部封装为 Harbor 容器包并通过六道专家构造门禁，十款前沿模型-Harness 系统中最强者（GPT-6.2 Astra + Codex）均分仅 **58.2 / 100**。

## 1. 论文 / 工作总览

- **核心问题**：现有 Agent 基准大多从空白状态出发、单轮结束、前置写死全部需求、局限在单一应用或短答案输出，且开放交付物往往依赖未经校准的 LLM/人工偏好打分；它们未能刻画真实职场中“接手同事半成品、在需求中途变更下跨多系统保持口径一致并交付可继续编辑的专业产物”的核心难度。
- **时空六维 Cowork 挑战框架（附反事实判定准则）**：只有当“移除该挑战后任务明显变简单”时才标注该标签：
  - **时间轴（Temporal）**：
    1. **工作接续（Work continuation，55% / 66 题）**：在继承的半成品上扩展/修复且不破坏需保留部分（反事实：从零开始）；
    2. **长程执行（Long-horizon execution，95% / 114 题）**：跨阶段维护有效中间结果，如某商业任务在 14 阶段的第 3 阶段撤回临时数据源，后续全依赖前期留存证据（反事实：随时重拉原始输入）；
    3. **动态适应（Dynamic adaptation，46% / 55 题）**：在基准提交后响应中途到达的新政策、纠偏或环境突变并修订已完成工作（反事实：开头一次性给全要求）。
  - **空间轴（Spatial）**：
    4. **需求发现（Requirement discovery，58% / 69 题）**：从模糊委托与可能冲突、过期或越权的分散材料中推理实际生效规则与范围（反事实：完全写明的单指令）；
    5. **跨资源依赖（Cross-resource dependency，97% / 116 题）**：在独立文件、应用与交付物间保持同步一致（单工作簿内跨 Sheet 不算）（反事实：合并为单文件）；
    6. **多模态接地（Multimodal grounding，38% / 45 题）**：解析视觉输入（图表几何方向、截图批注、视频帧）并重新渲染自检视觉交付物（反事实：以纯文本替代图像）。
- **形式化任务模型**：$\tau = (s_0, g, \mathcal{U}, \mathcal{E}, B, V)$，Agent 在时间预算 $B$（单阶段 20–180 分钟，商业多阶段按阶段界定）内产出终态 $s_T$ 与历史 $h_T$，由隔离容器中的隐藏判分器给出 $r = V(s_T, h_T) \in [0,1]$。总分采用**六领域等权均值**，避免题量不均扭曲总榜。

### 关键实验结论与局限

- **十款前沿系统主榜（Table 2，每题 1 次，各系统最高推理强度）**：
  - **GPT-6.2 Astra (Codex)** 以 **58.2** 居首（Office 59.1 / Comm 44.4 / Research 73.3 / Eng 62.5 / Business 57.0 / Media 53.0），仍在 6 域中 4 域低于 60，全榜无任何系统在任何领域超 74；
  - 其余头部依次为 **Claude Opus 5.5**（49.5）、**Claude Fable 5.1**（44.9）、**Claude Sonnet 5.5**（41.8）、**DeepSeek V4.1 Flash**（39.7）、Tencent Hy4（30.5）、Kimi K3.1 Pro（30.2）、GLM-5.3 Flash（27.6）、Doubao Seed Evolving（25.4）、Qwen3.8 Max（18.1）；
  - **领域分化与均值难度**：Communication 全榜均值最低（24.5，单笔长事务邮件协调最难仅 21.3），Research 均值最高（51.7）且区分度最大（极差 53.5 分，Office 极差 50.0 分）；系统跨领域排序剧烈洗牌（如 Opus 在四域第二但在 Media 仅列第四，落后 Fable 45.3 与 DeepSeek 39.3）。
- **Token 与成本帕累托前沿（Section 3.5 & Table 7）**：
  - Token 消耗不单调对应高分：Astra/Opus/Sonnet/Qwen 均值 4.4–4.8M tokens/题，而 DeepSeek/GLM/Kimi 达 14.6–18.5M tokens/题；
  - 推理成本帕累托前沿为 **DeepSeek V4.1 Flash**（39.7 分 / **$0.34/题**）→ **Sonnet 5.5**（41.8 / $2.13）→ **Opus 5.5**（49.5 / $3.78）→ **Astra**（58.2 / **$8.58/题**，120 题全测约 $1,029）；Fable 花费与 Astra 相当（$8.60）但低 13.3 分。
- **四项深度案例揭示的典型长程失效模式**：
  1. **状态更新滞后于文本备注（`cd036`）**：第 9 轮新邮件重新打开已定案议题时，Opus 与 Sonnet 把新疑问写进自由文本备注，却将结构化状态字段锁死在第 5 轮旧值（37 次修订中留 5/9 条陈旧值），导致下游按字段筛选失效；
  2. **盲信脚本提取不核对渲染成品（`streets_team_reading_edition`）**：8/10 系统在事实保真维度得 0 分——Opus 按行高拼串混排三栏、Sonnet 裁掉图侧尺寸条、Kimi 错配图文说明却自检汇报“0 missing”；
  3. **“收尾全量重跑”反毁冻结基线（`engineering 33`）**：GLM 在检查点修改代码后，临交卷执行“确认新旧两版均能跑通”命令意外重写了已被哈希收据锁定的 15/28 个草稿文件，反从 100 分归零；
  4. **过度臆测推翻视觉证据（`CB4-MM-012`）**：EIA 流向图分支方向只存在于图像几何中、文本层缺失；DeepSeek 已正确读出负向流出却自行脑补“残差为 0 显得工单无意义”而删项，Qwen 计划写减号但代码写错加号，双双归零。
- **局限与边界**：
  1. 评测对象为“完整模型 + Harness 系统”（Astra 用 Codex、其余 9 个用 Claude Code），未拆解模型与 Harness 的独立贡献；
  2. 每题仅单次运行，未估计多轮采样的方差；
  3. Media 域无确定性参考解，依赖单一闭源 VLM（GPT-6.1 Sol）评审且公开论文未给出 Media 评审模型与人类专家的一致率统计；部分预构建镜像以占位符 Registry 发布，复现需自建镜像与 Model Relay。

## 2. 任务、环境与数据构造机制

- **四阶段构造流水线**：收集领域专家日常高频痛点与交付物预期 → 基于公开真实素材（统计/财报发布、Enron 破产邮件归档、Apache Kafka 邮件列表、EIA 2024 天然气实测流向图、ITDP/UN-Habitat CC BY 4.0 指南、开源 3D 动画与 CAD 零件等）改写为同事/客户视角委托书与完整验收契约 → Harbor 容器打包 → 专家过六道门禁。
- **六领域 21 种任务形态分布**：
  - Office(22)：O1 决策分析(11)、O2 模板填报(4)、O3 文档修复(4)、O4 报告构建(3)；
  - Communication(26)：C1 交易协调(15)、C2 开源发布协调(7)、C3 跨项目承诺追踪(4)；
  - Research(16)：R1 统计断言审计(6)、R2 规则指标计算(4)、R3 记录链接去重(3)、R4 管线迁移复现(3)；
  - Engineering(16)：E1 约束变更设计闭环(6)、E2 控制辨识调参(5)、E3 工程系统修复(5)；
  - Business(20)：B1 财务对账与 ERP 审计(7)、B2 政策审批决策(5)、B3 评审后仪表盘修订(4)、B4 产能规划(4)；
  - Media(20)：M1 影视/动效制作(13)、M2 出版物排版(3)、M3 设计修订(4)。
- **隔离运行与多阶段注入架构**：
  - 全部采用 Harbor 目录规范（`task.toml`, `instruction.md`, `environment/`, `tests/`, `solution/`，多阶段增设 `steps/<stage>/`），下一阶段指令与材料仅在进入该阶段时才挂载入工作区；
  - 领域专属本地服务：Communication 内置按轮投递归档的本地 Email Workbench，Engineering 内置发布变更通知与接收放行决策的 Operator Service，Business 内置跨阶段持久化的电子表格/ERP 系统；
  - 除 Communication 外外网全封禁，仅经 `environment/model-relay/` 白名单中继访问模型网关；容器配额从 Communication 的 1 CPU / 1 GB 扩展至 Media（视频与 3D 渲染）的 4 CPU / 16 GB，镜像通过内容 Digest 锁定。

## 3. 对建造数据集（Builder）的可借鉴经验

- **时空六维挑战清单 + 反事实必要性测试（`task-framing` / `difficulty-scaling`）**：Builder 在设计长程困难题时，可用“移去该特征是否明显变简单”作为造题自检尺，刻意组合**继承半成品 + 中途需求变更 + 跨系统同步 + 视觉专属信息（文本层缺失）**来打破单步问答与纯文本捷径。
- **分阶段按需挂载与本地工作台仿真（`env-runtime`）**：通过 `steps/<stage>/` 动态释放中途变更材料，搭配本地邮件服务器/Operator 服务/持久化 ERP，在完全断网的可复现 Harbor 容器中还原真实多轮职场动态。
- **成本-性能帕累托感知的多域等权聚合（`difficulty-scaling`）**：在多领域混合基准中按领域等权汇总，并统一拆解 uncached input / cache read / output 计价，为后续 Benchmark 区分度与评测性价比评估提供模板。

### 对闭环与演化的延伸启示

- **揭示了自主研究 Agent 的四大“工作管理”硬伤**：前沿模型失败常非知识不足，而是不会做**跨修订状态同步**、**交付前渲染视觉回检**、**修改后保护已冻结基线（防回归覆盖）**以及**不篡改原始实证证据**——这些均是 Auto-Research 闭环中 `Builder` 与 迭代更新流程 Agent 极易踩中的同构陷阱，应固化为系统级护栏（如 Git/哈希基线写保护、修改后强制双端核验）。

## 4. 原始资料与溯源

- 论文：[arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- 代码仓库：[nf202/FrontierCowork](https://github.com/nf202/FrontierCowork)（含 120 题 Harbor 包索引 `tasks.csv` 与领域任务结构）
- 原始收集表溯源：
  - [`Material-Collection/07-Cowork-和多轮交互-Benchmark.md`](../../Material-Collection/07-Cowork-和多轮交互-Benchmark.md)
  - [`Material-Collection/08-Long-Horizon-Benchmark.md`](../../Material-Collection/08-Long-Horizon-Benchmark.md)
  - [`Material-Collection/14-Office-Task-Benchmark.md`](../../Material-Collection/14-Office-Task-Benchmark.md)
