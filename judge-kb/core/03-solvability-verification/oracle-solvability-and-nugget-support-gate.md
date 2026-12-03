---
object_type: JudgePattern
id: jkb-oracle-solvability-and-nugget-support-gate
title: "参考解准入门控、全 Nugget 语料支撑核验与闭环可计算性检查"
dimension: solvability
priority: P0
weight: 0.95
confidence: high
status: active
applicable_domains:
  - general
  - code
  - retrieval
  - finance
  - cowork
  - multimodal
  - long-horizon
trigger_conditions:
  - "审查新造或候选题目是否信息完备、无歧义且在给定环境和预算内客观可解（s^(3) Solvability Verification）"
  - "审查检索/RAG 语料是否全覆盖答案所需的所有原子事实点（Nuggets），无外部隐性知识断链"
  - "审查数学/计算、多选与多轮交互任务是否存在算错真值、精度冲突、多有效答案或信息不可达问题"
sources:
  - src-autobenchmark-meta-ram
  - src-browsecomp-plus
  - src-freshstack
  - src-frontiercowork
  - src-finmathbench
  - src-envopt
  - src-mediastormbench-cameralog
  - src-evocowork
  - src-benchharness
  - src-deepsearchqa
  - src-tritonbench
  - src-terminal-bench-trajectory-guide
related_builder_patterns:
  - bkb-formula-and-programmatic-oracle-synthesis
  - bkb-single-source-of-truth-world-scene-task
  - bkb-behavior-probe-and-solvability-bucketing
last_updated: "2026-12-03"
---

# 参考解准入门控、全 Nugget 语料支撑核验与闭环可计算性检查

> **核心定位（$s^{(3)}$ · Quality）**：不可解题、断链题与真值出错题是 Benchmark 中毒性最强的噪声——它们不仅让强弱模型双双得 0 分丧失区分度，更会在 RL 或 Auto-Research 闭环中把“无法完成的任务”变成永久死梯度或诱发模型靠幻觉/作弊蒙混过关。本判准确立**“参考解隔离实跑准入 + 公开接口信息可达性 + 全 Nugget 语料支撑 + 程序化可计算性与唯一排他性”**的 $s^{(3)}$ 四大硬门禁。

---

## 核心判准与问题定义

一道题“能跑通脚本”远不等于“对未知答案的真实 Agent 可解”。跨 12 篇基准文献的实证将 $s^{(3)}$ 可解性分解为五个逐层收紧的核验面：

1. **参考解隔离实跑准入门控（Reference Solution Admission Gate）**：
   - [AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) 强制规定：在任何 Solver 探针运行前，Harness 必须用**真实隔离 Verifier** 执行提案附带的参考解，仅当得分 **$\ge 0.9$**（确定性二值任务为 **1.0**）才准予入围，否则直接打回修复（最多 10 次重试）。
   - [FrontierCowork](../../../notes/frontiercowork.md) 将其强化为双门禁：**`Solvability Gate`**（参考解必须仅凭 Agent 可见输入与工具在预算内跑通）与 **`Completeness Gate`**（每一条隐藏检查项与允许等价解都必须能从委托书、契约或该阶段可见材料中严格推导，**严禁出题人暗藏未声明的潜规则**）。
   - 同时需防止“低质参考解被误奉为上限”：[TritonBench](../../../notes/tritonbench.md) 先用 GPU Efficiency 反向体检 184 个人类参考算子，发现均值仅 **43.0%** 且有 **19.6%** 效率低于 10%；[EvoCowork](../../../notes/evocowork.md) 对 96 题做分层双盲审查（Krippendorff's $\alpha=0.86$），仍抓出 **10 Flag + 2 Reject**（其中 7 题指令歧义、5 题参考解漏要求），证明“参考解过自带测试”仍需独立完备性复核。
2. **公开接口信息可达性（Public-Interface Reachability ≠ White-Box Pass）**：
   - [EnvOpt](../../../notes/envopt.md)（`solvability_guide.md` 与 `generation_guide.md`）一针见血地划出白盒与可解性的边界：**白盒参考序列能跑通仅证明代码无 Bug，不能证明真实 Agent 可从公开信息发现解法！** 必须通过 `validate_interaction(probe)` 仅调用公开观测与工具接口检验四大支柱——`tool_consistency`（工具签名与实际行为一致）、`information_access`（解题所需关键事实可通过公开交互获取）、`interaction_progress`（存在清晰显式终止路径，不死循环）与 `reward_alignment`；同时行为探针 8 条全触发截断（`CUTOFFS`）一律禁入。
   - [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md)（`partial-access`）也强调多轮会话切片重构的考题必须在 **Clean Session（干净上下文）** 中复现可解，剔除隐性依赖前期未保留对话状态的伪题目。
3. **证据闭环与全 Nugget 支撑门控（Oracle Upper Bound & All-Nugget Support）**：
   - **静态语料检索/RAG 必须堵死隐性外部知识断链**：[FreshStack](../../../notes/freshstack.md) Stage 5 执行激进硬过滤——不仅剔除全题零支撑样本（**11.8%**），更直接剔除**包含哪怕 1 条无任何文档支撑的 Nugget 的题目（34.2%）**，确保保留题的每个原子事实在固定 GitHub 语料内均有多篇正例支撑（均 2.9–5.7 篇/Nugget）。
   - [BrowseComp-Plus](../../../notes/browsecomp-plus.md) 对 1,005 题强制要求标注员标出每条线索的**原文 text span**并确认无外部依赖可完整推导，筛掉 **17.4%** 脏题（保留 830 题），精准清除了原版 BrowseComp 中的三类典型不可解题：**实体同名混淆**、**42 题隐性依赖实时动态 API（Google Maps 测距）**与 **13 题多解/格式歧义**；随后把全部标注正例文档直接喂给非推理 `GPT-4.1` 做 **Oracle 上界校验**，取得 **93.49%** 并对其余 6.51% 全量人工复核确认证据完备无断链。
4. **程序化可计算性与多选唯一排他性检查（Computability & Exclusivity）**：
   - [FinMathBench](../../../notes/finmathbench.md) 为数学/金融计算题树立 6 道生成期可计算性门禁：① 符号完备；② 表达式执行器（Groovy/Python）实跑无异常；③ 参数与结果全部落入业务值域及跨变量约束；④ **LLM 改写回检**——禁止 LLM 擅自把比例小数改 `%`、丢失原始金额数值或私自插入“保留几位小数”造成与 `ROUND_SIZE=8` 真值精度冲突；⑤ 嵌套替换槽位在主问题中恰好出现一次；⑥ 合成后重算真值并复验全部约束。
   - [BenchHarness](../../../notes/benchharness.md) 明确多选题唯一排他性定义：**题干可解 ∧ 标答满足全部条件 ∧ 不存在第二个也满足条件的竞争选项**；并在模型错题精炼前强制先核验错题本身的参考答案无误。
   - [DeepSearchQA](../../../notes/deepsearchqa.md) 采用“3 名评审员盲视参考答案独立检索解题 → 分歧仲裁 → 凡题干歧义一律淘汰”并锁定静态历史统计年份与权威信源。
5. **物理/信息论可解性上界锚定（Physical & Representation Solvability）**：
   - 面向底层感知/多模态任务，[MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) 用**零训练解析公式基线**锚定物理可解上限（合成色卡 **1.00**、真实色卡 **0.83 [28/30]**、合成自然图 **0.71**），并逐像素验证 10-bit→8-bit 无损 WebP 转换 RMS 误差仅 **1.4** 且公式基线 **0.71 → 0.71 零掉点**，从而科学区分“模型不会测像素”与“输入压缩/物理病态不可解”。

---

## 可执行检查清单（Judge Agent Checklist）

`Judge Agent` 审核 $s^{(3)}$ 可解性维度时，按以下 6 项硬门禁逐一验证：

- [ ] **S1. 隔离参考解准入实跑与清洁会话复现（Oracle Admission & Clean Session）**
  - 在目标沙箱与隔离 Verifier 上实际运行参考解，确认得分达到准入门槛（确定性任务严格 `1.0`，复杂开放近似任务 $\ge 0.9$），且耗时/资源落在 Agent 同等预算内。
  - 核查参考解是否仅使用了对 Agent 公开可见的文件、输入与工具，**未动用隐藏环境变量、私有路径或前置隐式会话记忆**（Clean Session 可复现）。
- [ ] **S2. 隐藏验收条件可推导性审计（Completeness Gate / Anti-Hidden-Rules）**
  - 将 `tests/` / `rubric.json` 中的每一条检查项逐一回溯到 `instruction.md`、任务契约与工作区可见材料，核实**无任何未声明的隐性义务**（如未约定的文件名、字段格式、排序规则、边界异常处理或隐藏精度要求）。
  - 对多阶段任务，逐阶段核查该阶段判分项是否仅依赖截至该阶段已挂载的可见材料（[FrontierCowork](../../../notes/frontiercowork.md)）。
- [ ] **S3. 公开接口信息可达与终止路径核验（Public-Interface Reachability）**
  - 面向交互式多工具/多轮环境，核查所有求解必需的事实、实体 ID、权限前置条件与工具接口均可通过公开 `observe/call/say` 路径发现；确认存在明确的正常终止条件，排除环境死循环、工具签名/文档与实现不一致或 100% 预算截断（`CUTOFFS`）缺陷（[EnvOpt](../../../notes/envopt.md)）。
- [ ] **S4. 封闭语料全 Nugget 支撑与 Oracle 上界核验（All-Nugget Support & Oracle Bound）**
  - 面向离线检索/RAG/文档问答基准，核查答案拆解出的**每一条原子事实点（Nugget）**是否都在固定语料中有对应原文 text span 支撑（任一 Nugget 零支撑即判不可解，参考 [FreshStack](../../../notes/freshstack.md)）；
  - 核查是否剔除了隐性依赖外部实时 API（如在线地图测距、动态网页）或实体同名混淆的脏题，并建议抽验“喂入全正例文档给非推理基线模型”的 Oracle 准确率（参考 [BrowseComp-Plus](../../../notes/browsecomp-plus.md) 93.49% 标准）。
- [ ] **S5. 数值可计算性、单位/精度一致与多选唯一性检查（Computability & Exclusivity）**
  - 针对计算/金融/科学题：复跑确定性公式/代码核算真值；检查题干数值与真值生成参数逐一吻合（防 LLM 擅改小数为 `%` 或换算漏改单位）；严查题干是否混入与评测容差冲突的舍入指令（如“保留两位小数”配高精度精确比对，参考 [FinMathBench](../../../notes/finmathbench.md)）。
  - 针对多选题：验证**存在唯一正确选项**（无并列等价干扰项，且标准答案严格满足题干所有条件，参考 [BenchHarness](../../../notes/benchharness.md)）。
- [ ] **S6. 输入保真度与信息理论上限审计（Input Fidelity & Theoretical Bound）**
  - 针对多模态/图像/音视频任务，核查输入转码、降采样、音频混音或页面截断（如前 512 tokens 截断覆盖率，[BrowseComp-Plus](../../../notes/browsecomp-plus.md) 实测 86.5%）是否毁掉了答题所需的底层信号；若存在解析/轻量程序基线，优先核验其表现以确认任务未落入物理病态不可解区（[MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md)）。

---

## 反模式与常见 Reward Hack / 失效案例

| 反模式 / 失效案例 | 具体机制与真实证据 | 造成的危害 |
| :--- | :--- | :--- |
| **隐藏未声明的“潜规则”检查项** | [EvoCowork](../../../notes/evocowork.md) 96 题双盲审核抓出 7 题指令歧义与 5 题参考解漏要求；[FrontierCowork](../../../notes/frontiercowork.md) 与 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 均强调必须专人/独立双 Judge 复核全部高频失败隐测项确实可从题干推导。 | 正确按需求实现的 Agent 莫名得 0 分，任务演变成“猜出题人心思”。 |
| **把白盒脚本跑通等同于公开可解** | [EnvOpt](../../../notes/envopt.md) 暴露出白盒测试因直接知晓内部状态而跑通，但真实 Agent 仅靠公开观测无法发现私有信息或因脚本用户未匹配固定拒绝词而陷入无限催促死循环。 | 所有被测模型在真实交互中全军覆没或 100% 触发 `CUTOFFS`。 |
| **封闭语料隐性缺环（Missing Nugget / 实时 API 依赖）** | [FreshStack](../../../notes/freshstack.md) 发现高达 **34.2%** 的候选社区问答至少有 1 条 Nugget 在官方 GitHub 语料中找不到文档支撑；[BrowseComp-Plus](../../../notes/browsecomp-plus.md) 从原版 BrowseComp 筛掉 **17.4%** 脏题，含 **42 题**隐性依赖 Google Maps 实时测距、**13 题**多解未收全及同名人物张冠李戴。 | 在离线评测中成为绝对不可解题，压低真实上限并扭曲检索器对比。 |
| **LLM 包装题干破坏数值与精度契约** | [FinMathBench](../../../notes/finmathbench.md) 源码实证，LLM 把公式参数改写成自然语言时极易私自把比例小数写成 `%`、漏写金额数字或自作主张添上“结果保留两位小数”，与程序算出的 8 位精度真值直接冲突。 | 算对的模型因舍入或单位口径冲突被精确匹配误判零分。 |
| **音频/视觉转码或质检模态退化** | [BenchHarness](../../../notes/benchharness.md) 坦承音频题的 LLM 质检仅看转写文本与合成参数而非真实波形，可能漏检背景音过度掩蔽人声导致人类也听不清的不可解题。 | 混入声学/视觉上已损毁的伪难题，污染难度评估。 |
| **未审计参考解自身质量短板** | [TritonBench](../../../notes/tritonbench.md) 反向测试发现 **19.6%** 开源人类参考算子 GPU 效率低于 10%，[AgenticRL-Bench](../../../notes/agenticrl-bench.md) 中 91% 未解尝试（326/357）自称完成且常拿“自己写的错参考实现测自己写的错代码”。 | 若把未经独立验证的参考解当真值，会直接把错误或极低效基准固化进题库。 |

---

## 实证支撑与来源对比

| 来源 | 可解性核验核心机制 | 关键量化实证 | 适用任务类型 |
| :--- | :--- | :--- | :--- |
| [AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) | 隔离 Verifier 参考解准入门控（$\ge 0.9$） | 拦截不可解/坏环境于昂贵 Solver 之前（单轮限 10 次重试） | 长程 Harbor 自动造题 |
| [BrowseComp-Plus](../../../notes/browsecomp-plus.md) | 强制原文 text span 人工核验 + GPT-4.1 全正例 Oracle 上界 | 筛净 **17.4%** 原版脏题（1,005→830）；Oracle 达 **93.49%**，余 6.51% 人工确证无断链 | 离线固定语料多跳深搜 |
| [FreshStack](../../../notes/freshstack.md) | 全 Nugget 二元支撑硬过滤 | 剔除全零支撑 **11.8%** + 任一零支撑 Nugget **34.2%** | 社区问答 × 技术文档 RAG |
| [FrontierCowork](../../../notes/frontiercowork.md) | `Completeness Gate` + `Solvability Gate` | 120 题全量过六道专家放行门禁，杜绝潜规则 | 跨多系统多阶段专业交付 |
| [FinMathBench](../../../notes/finmathbench.md) | 6 道 Groovy 执行期 + 文本回检可计算性门禁 | 500 次约束重试 + 拦截擅改 `%`/“保留小数” + 精确替换校验 | 公式驱动金融/数学推理 |
| [EnvOpt](../../../notes/envopt.md) | 4 维可解性协议 + `validate_interaction(probe)` 公开接口验活 | 区分白盒代码通过与公开信息可达，禁入全 `CUTOFFS` 环境 | 多轮交互工具环境 |
| [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) | 零训练解析公式基线上界 + 像素下采样保真量化 | 合成色卡 **1.00** / 真实色卡 **0.83** / 自然图 **0.71**；10→8bit RMS **1.4** 零掉点 | 底层像素定量感知多模态 |
| [EvoCowork](../../../notes/evocowork.md) | 96 题分层 3 人双盲包审 | Krippendorff's $\alpha=0.86$；抓出 **10 Flag + 2 Reject** 并修订复验 | 原生 Office 多模态交付 |
| [BenchHarness](../../../notes/benchharness.md) | 多选唯一排他性定义 + 精炼前错题真值复核 | 人工核验 3,200 题正确率达 **98.2%**、证据对应 **99.1%** | 多模态旧数据重铸定制 |
| [DeepSearchQA](../../../notes/deepsearchqa.md) | 3 人盲视答案独立检索 + 分歧淘汰 + 静态时间/权威源锁定 | 900 题全量盲审淘汰歧义题 | 实时开放网页多步查全 |
| [TritonBench](../../../notes/tritonbench.md) | 参考解自身硬件效率逆向审计 | 揭露 **19.6%** 人类参考算子效率 **<10%**（均值 43.0%） | 代码/算子性能参考基准 |
| [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md) | Clean Session 干净会话独立复现（`partial-access`） | 剔除依赖隐式历史状态的伪考题（无一手量化表） | 终端轨迹重构考题 |

---

## 演化与校准笔记（供后续实战修订）

- **初始先验权重依据**：`weight: 0.95`（`P0`）。题目本身可解且真值无误是评测合法性的地基，多项实证（如 FreshStack 34.2% 断链、BrowseComp 17.4% 脏题、EvoCowork 12/96 瑕疵）证明未过可解性门控的题库必然充斥大量有毒样本。
- **Phase-1 校准期调权与修订触发条件**：
  - **触发强化检查项（权重可推至 `0.97`）**：若在生产试跑中发现多款前沿模型全得 0 分且事后人工复查确属题干漏约束、语料缺证据或真值算错，则立即强化对应子项（`S2` / `S4` / `S5`）在 Judge Prompt 中的显式取证要求（强制 `Judge Agent` 逐条列举“隐测项 → 题干原文引文”映射表）。
  - **警惕“激进过滤清掉最难长尾题”的权衡**：[FreshStack](../../../notes/freshstack.md) 诚实指出，激进剔除含未支撑 Nugget 的题目（34.2%）虽保高信噪比，但也可能误删“当前池化检索器未捞到文档的最难长尾题”。当校准期发现 `S4` 导致高价值难题被过度误删时，不应放宽支撑门槛，而应反馈给 `Builder KB`（`bkb-behavior-probe-and-solvability-bucketing`）扩充异构检索池（如补入 BM25 与 Oracle 反捞）。
  - **回滚保诊断要求**：若某次修改可解性审查 Prompt（例如收紧对口语化真实职场适度歧义的容忍度）导致误杀 [BankerToolBench](../../../notes/bankertoolbench.md) / [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 这类“刻意保留自然高层委托风格”的优质题而被回滚，必须记录“合法业务高层留白 vs 不可推导潜规则”的精确判别样例。
- **待追踪演化日志**：
  - `[2026-12-03 | init]`：综合 12 篇文献编译 $s^{(3)}$ 首号 P0 门控卡片，贯通参考解隔离实跑、公开接口可达性、全 Nugget 支撑与程序可计算性校验。
