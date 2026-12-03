---
object_type: JudgePattern
id: jkb-hybrid-code-and-agent-judge-routing
title: "状态优先程序化核验、交付物 Agent-as-a-Judge 与混合判分路由决策树"
dimension: rubric
priority: P1
weight: 0.86
confidence: high
status: active
applicable_domains:
  - general
  - office
  - finance
  - cowork
  - retrieval
  - multimodal
  - code
trigger_conditions:
  - "审查 Benchmark 为不同任务类型选择的验证器范式（纯代码 / 混合路由 / Agent-as-a-Judge / 盲审 VLM）是否合理"
  - "排查用纯文本序列化判分抹平复杂交付物（Excel 公式、原生 PPT、代码仓库状态）或用脆弱正则替代语义核验的设计错误"
  - "审核混合判分系统中确定性分量与语义/视觉分量的解耦记录、容差路由与漂移防护"
sources:
  - src-bankertoolbench
  - src-widesearch
  - src-frontiercowork
  - src-evocowork
  - src-envopt
  - src-omegause-officeval
  - src-bizfinbench-v2
  - src-flashinfer-bench
  - src-coworkenv
related_builder_patterns:
  - bkb-single-source-of-truth-world-scene-task
  - bkb-formula-and-programmatic-oracle-synthesis
  - bkb-structured-executor-and-contrastive-refinement
last_updated: "2026-12-03"
---

# 状态优先程序化核验、交付物 Agent-as-a-Judge 与混合判分路由决策树

> **核心定位（$s^{(2)}$ · Direction）**：判分范式选错，再好的题目与 Rubric 也会全盘失真——把 Excel 序列化成纯文本会抹平所有动态公式，把主观语义硬塞进正则会产生大量误杀，把可确定性核验的数据库状态偷懒丢给 LLM Judge 则会引入高方差与幻觉。本判准提供面向 `Judge Agent` 的**四层判分路由决策树**，严格审查“什么该用确定性代码、什么该用混合列级路由、什么必须上沙箱 Agent-as-a-Judge、什么应极小化保留给主动取证 VLM”。

---

## 核心判准与问题定义

跨 9 项高实证基准的横向对比清晰界定了不同验证范式的能力边界与失效悬崖：

1. **第一铁律：状态优先（State-First）与“声称 ≠ 事实”**：
   - [EnvOpt](../../../notes/envopt.md) 确立 **State-First Scoring**：凡涉及数据库记录、文件系统变更、工具副作用与数值计算，**默认采用确定性程序比对真实终态及有序执行证据**，禁止为了省代码交给 LLM Judge；更严禁仅凭 Agent 的最终文本声称（“我已删除/已发送”）判对，前置授权/澄清约束必须核验**动作构造时的可见观测时序**。
   - 面对非确定性或低精度数值输出，[FlashInfer-Bench](../../../notes/flashinfer-bench.md) 确立**三态数值路由**：① 确定性算子走全元素 `atol + rtol`；② 低精度量化（如 FP8）走严格误差下的 **`matched-ratio` $\rho$（如 0.95）**而非粗暴放宽全局容差；③ 随机采样算子走**分布全变差距离 `TVD < τ` + 硬掩码零违规**。
2. **第二铁律：结构化表格/清单走“语法强检 + 语义主键 Join + 列级分治路由”**：
   - [WideSearch](../../../notes/widesearch.md) 面对平均 938–2,001 个原子单元格的大型 Markdown 表格，拒绝把整表丢给 LLM 笼统打分，而是三段分治：① 语法与列结构强校验（不合法直接 0 分）；② LLM **仅**负责列名与主键实体词表映射，再做确定性表 Join；③ 按列配置验证器——精确字符串、数值容差、日期、URL 全走确定性规则，仅高词面变体列按列批处理调用带列专属 Criterion 的二元 LLM Judge。跨 4 款裁判模型（o4-mini / Gemini 2.5 Pro / GPT-4.1 / Doubao-Seed-1.6）与专家一致率稳定在 **97.8%–98.3%**。
3. **第三铁律：复杂原生交付物严禁“序列化再判分”，必须原地执行重算或升级 Agent-as-a-Judge**：
   - **纯代码路线（能编译就编译）**：[FrontierCowork](../../../notes/frontiercowork.md) Office 域在 LibreOffice 中打开交付物、**原地篡改输入单元格并重算活公式**；Engineering 域在 CAD/EnergyPlus 等原生工具链重放；[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 通过人机四步分歧消解把 2,228 条细则全部编译为纯 Python 代码（94 题跨平台静态解析 + 6 题 Windows Office COM），彻底消除 LLM 裁判版本漂移。
   - **沙箱 Agent-as-a-Judge 路线（当细则达百条级且涉及复杂语义/财务勾稽）**：[BankerToolBench](../../../notes/bankertoolbench.md) 针对传统 `serialize-then-grade` 抹平 Excel 公式的致命缺陷，推出与被测 Agent 共享沙箱与 MCP 的 **Gandalf the Grader**——主动编写 `openpyxl` / XML 脚本检查真实动态公式、敏感性 Data Table 结构、PPT 版式与跨表财务勾稽，对 1,356 条专家共识准确率达 **88.22%**（$\kappa = 0.756$，**超越人类专家间 84.6% / $\kappa = 0.692$**），单题成本仅 **$0.50**。
4. **第四铁律：视觉/创意 VLM 评审坚持“最小化保留 + 主动取证交互 + 双分量独立留存”**：
   - [FrontierCowork](../../../notes/frontiercowork.md) 仅将无法程序化判定的 Media 域（20/120 题）交给独立盲审模型，且强制要求模型**自行渲染证据帧**、**实际执行“打开→编辑→保存→重开”原生项目副本**测试可编辑性，并把**“忠实于委托与源事实”**列为 5 维必选项之一；
   - [EvoCowork](../../../notes/evocowork.md) 对 PPT 与部分跨文件任务采用 $0.7\,r^{\text{det}} + 0.3\,r^{\text{vis}}$ 混合公式并**独立留存两分量**，同时用硬实证敲响警钟：纯代码白盒检查得分最高的 PPT（1.00）恰恰与人类共识 MAE 误差最大（**9.576**），而 Excel 人工 MAE 最小（**3.779**），且演化出的 Playbook 会尝试“在表格与文本框双写数字”钻纯文本抽取器的空子。
5. **第五铁律：警惕“脆弱正则误杀”与“纯审计日志语义盲区”**：
   - [BizFinBench.v2](../../../notes/bizfinbench-v2.md) 虽以全规则判分实现 100% 复现，但明确记录了 `Grok-4` 等模型推理计算正确却因输出格式遵循偏差被规则判零的案例，代码端必须做 `</think>` 剥离、倒序末位提取与中英双语键名映射；
   - [CoworkEnv](../../../notes/coworkenv.md) 与 [EnvOpt](../../../notes/envopt.md) 亦明确自省：纯工具/审计日志检查无法核验自然语言正文质量或欺诈拒绝理由，凡核心目标确需语义理解时必须路由至独立受控的 `temperature=0` LLM Judge（绝不拿粗糙关键词/正则凑数）。

---

## 可执行检查清单（Judge Agent Checklist）

`Judge Agent` 审查目标 Benchmark 的判分器架构时，对照以下路由决策清单逐项核验：

- [ ] **H1. 路由决策树合规性核验（Paradigm-to-Task Fit）**
  - 按交付物与真值形态核验路由是否得当：
    1. **状态/代码/数值/严格结构化输出** → 必须走**确定性代码/仿真器/三态数值校验**（`atol+rtol` / `matched-ratio` / `TVD+mask`），禁止无理由降级为 LLM 打分；
    2. **大型结构化表格/异构多列清单** → 推荐**语法强检 + LLM 仅做列名/主键对齐 Join + 规则/LLM 列级分治**（[WideSearch](../../../notes/widesearch.md)）；
    3. **复杂原生多文件交付（Excel 活公式 + PPT + 跨文档勾稽）** → 严禁纯文本序列化再打分！必须走**原生应用重算（LibreOffice/COM）**或**沙箱内可执行脚本的 Agent-as-a-Judge**（[BankerToolBench](../../../notes/bankertoolbench.md)、[FrontierCowork](../../../notes/frontiercowork.md)）；
    4. **设计/影音视觉质量或开放自然语言说理** → 仅限该部分路由至**盲审 VLM / `temperature=0` 受控 LLM Judge**，且尽量要求主动取证（自渲染帧、实测重开编辑）。
- [ ] **H2. 原生结构与活逻辑防伪审计（Anti-Serialization & Live-Formula Check）**
  - 针对电子表格/文档/演示文稿/工程文件任务，检查判分器是否核验了**原生可编辑对象与动态逻辑**（如 `openpyxl`/XML 检查公式单元格、原地修改输入重算、拒绝以静态截图或硬编码死值冒充图表与模型）。
- [ ] **H3. 混合判分双分量留存与抗双写审计（Component Logging & Anti-Duplication）**
  - 若采用确定性 + VLM/LLM 混合打分（如 `0.7 det + 0.3 vis`），核查是否**分别落盘记录各分量得分**而非仅保留单一黑盒总分，以便诊断是事实错还是排版错；
  - 检查文本/结构抽取器是否能防御“在表格与文本框重复堆砌关键词/数字以刷高抽取命中率”的投机行为（参考 [EvoCowork](../../../notes/evocowork.md) ACE 72 条 Playbook 暴露的轻度 Specification Gaming）。
- [ ] **H4. 纯规则解析器健壮性与防格式误杀审计（Parser Hygiene Check）**
  - 对全规则正则/JSON 抽取判分器，检查是否妥善处理了：推理模型 `</think>` 思维链标签剥离、长回复倒序末位答案抽取、弯引号/千分位逗号/货币符号/中英双语键名归一化、词边界精确匹配（防 `4` 误中 `14`，见 [gBench](../../../notes/gbench.md)），并区分“格式解析失败”与“推理算错”。
- [ ] **H5. 纯工具日志盲区与时序取证检查（Semantic Gap & Temporal Proof）**
  - 若判分器仅检查工具调用与后台审计日志，核查任务需求中是否包含“向用户解释原因/核实欺诈理由/征得明确同意”等正文语义目标——若有，必须补配受控语义 Judge，严禁遗漏或用死板关键词正则替代；
  - 核查涉及先决条件的约束是否验证了**执行时序**（动作发生时前置证据已可见），杜绝“先谎称完成再事后补做”。
- [ ] **H6. 语义/Agent Judge 维级精度与成本-方差审查（Judge Precision & Cost Check）**
  - 凡引入 LLM / Agent-as-a-Judge，核查是否报告了**分维度 Precision / Recall / FPR**（警惕如 [BankerToolBench](../../../notes/bankertoolbench.md) 中 `Instruction Following` 维度 FPR 高达 **39.6%** 的局部短板）、固定裁判模型版本与单题成本/耗时帕累托表现，并确保裁判调用异常记为基建错而非 0 分。

---

## 反模式与常见 Reward Hack / 失效案例

| 反模式 / 失效案例 | 具体机制与真实证据 | 判分危害 |
| :--- | :--- | :--- |
| **Serialize-then-Grade 抹平活公式** | [BankerToolBench](../../../notes/bankertoolbench.md) 指出，把 Excel 导出为纯文本/CSV 后交给文本 LLM 打分，会彻底丢失单元格是否包含真实公式的信息，完全抓不到 Claude Opus 4.5/4.6 系统性硬编码静态数值的缺陷。 | 无法区分真实可复算财务模型与写死的静态假表。 |
| **把视觉/文本抽取器当万能白盒** | [EvoCowork](../../../notes/evocowork.md) 中 ACE 自动演化出的 Playbook 学会“在表格和文本框里双写关键数字”以迎合抽取式代码判分器；同时实证 PPT 白盒三联测 1.00 却对应最高人类误差（MAE **9.576**）。 | 判分器被表面冗余绕过，且自动分与人类真实观感严重脱节。 |
| **只看终态不看时序放过“先撒谎后补做”** | [EnvOpt](../../../notes/envopt.md) 实证，仅查最终数据库状态而不核验交互轨迹时序，导致先向用户撒谎称“已投递”、事后再补调投递工具的 rollout 照样拿满分。 | 奖励不诚实交互策略，破坏安全与流程前置契约。 |
| **死板正则把“推理对但格式微偏”判零** | [BizFinBench.v2](../../../notes/bizfinbench-v2.md) 附录记录 `Grok-4` 推理计算正确却因格式包裹略微偏离正则协议被规则直接判零；[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 高严苛纯代码细则亦导致初级人类均分仅 **27.79**。 | 混淆“格式指令遵循”与“领域推理能力”，产生假阴性偏差。 |
| **放宽全局容差掩盖低精度算错** | [FlashInfer-Bench](../../../notes/flashinfer-bench.md) 批判在 FP8 等低精度算子上靠一味调大全局 `atol/rtol` 兼容极少数离群点，实则会把系统性算错的内核一起放过（须改用 `matched-ratio` $\rho$）。 | 弱化数值底线，令实质错误的低精度实现蒙混过关。 |
| **盲信单一 LLM 整体评判大表** | [WideSearch](../../../notes/widesearch.md) 任务单表常含 1,000–5,000 单元格，整表丢给 LLM 既超上下文又极易漏检单格错漏；必须先做主键映射 Join 再逐格混合核验。 | 无法提供精确的 Row/Item F1 梯度信号与稳定一致率。 |

---

## 实证支撑与来源对比

| 来源 | 核心判分路由范式 | 关键量化实证 | 优势与暴露边界 |
| :--- | :--- | :--- | :--- |
| [BankerToolBench](../../../notes/bankertoolbench.md) | 沙箱 **Agent-as-a-Judge**（Gandalf + `openpyxl`/XML + MCP） | 1,356 条共识准确率 **88.22%**（$\kappa=0.756$ > 人类 84.6%），**$0.50/题**，3 次重跑 $\sigma=0.4\text{ pp}$ | 破除序列化失真；但 `Instruction Following` FPR 达 **39.6%** |
| [WideSearch](../../../notes/widesearch.md) | 语法强检 → LLM 主键映射 Join → **列级规则/LLM 混合分治** | 跨 4 款裁判模型与专家一致率 **97.8%–98.3%**；处理均 938–2,001 单元格 | 兼顾语义对齐弹性与单元格级零漏检精度 |
| [FrontierCowork](../../../notes/frontiercowork.md) | **5 域程序化**（含原地改数重算/原生仿真）+ **1 域主动取证 VLM** | 120 题仅 20 题 Media 用 VLM（自渲染帧+重开编辑+事实忠实维） | 最小化 VLM 暴露面，最大化客观可复现 |
| [EvoCowork](../../../notes/evocowork.md) | 交付物感知混合（Word/Excel 纯代码；PPT 70% det + 30% VLM） | 人工 $\alpha \in [0.969, 0.994]$；MAE Excel **3.779** < Cross **7.393** < Word **8.501** < PPT **9.576** | 实证白盒与人类对齐正交，须独立留存双分量 |
| [EnvOpt](../../../notes/envopt.md) | **State-First** 确定性终态/时序核验 + 受限 `FinalJudge(T=0)` | 防止“声称≠事实”与粗糙正则误判，支撑可学习任务率跃升 2.7× | 清晰划定代码与语义裁判职责边界 |
| [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) | **100% 纯代码编译**（人机四步分歧消解，94 静态 + 6 Windows COM） | 2,228 条规则零 LLM 漂移；初级人类基线 **27.79** vs 最优 LLM 17.91 | 永久可复现，但存在跨平台 COM 门槛与偏严倾向 |
| [BizFinBench.v2](../../../notes/bizfinbench-v2.md) | 纯规则正则/JSON + 业务容差（SA 10% / SPP 1%）+ 在线撮合绩效 | 28,860 题无 Judge Model；需 `</think>` 剥离与倒序提取防格式误杀 | 极高吞吐零裁判成本，但对输出格式敏感 |
| [FlashInfer-Bench](../../../notes/flashinfer-bench.md) | **三态数值路由**（全元素容差 / FP8 `matched-ratio` / 随机 `TVD`+掩码） | 41 算子 1,600 真实负载精准验证确定性、量化与采样三类核函数 | 为非确定性/近似数值任务确立分型校验模板 |
| [CoworkEnv](../../../notes/coworkenv.md) | 5 原语确定性工具/审计 Grader + 多轮对话独立 LLM Judge | 确定性通路支撑 SFT/多算法 RL；主动披露纯日志检查的语义盲区 | 工具态与对话态双通路解耦范例 |

---

## 演化与校准笔记（供后续实战修订）

- **初始先验权重依据**：`weight: 0.86`（`P1`）。相比一票否决级的反作弊/防泄漏门禁，判分范式路由存在明显的成本–精度–可复现性帕累托权衡（如纯代码 0 漂移 vs Gandalf $0.50/题高覆盖），因此设为高权重 `P1`，鼓励 `Judge Agent` 结合领域与预算做条件判断而非教条式一刀切。
- **Phase-1 校准期调权与修订触发条件**：
  - **上调权重（`0.86 → 0.93`，升格 P0）**：若校准期面向复杂多文件 Office / 金融 / 工程交付物任务，且人工偏序频繁揭露“采用纯文本序列化或粗糙正则的候选判分器错判严重，显著落后于 Agent-as-a-Judge 或原生重算方案”。
  - **补充维级路由细则**：当使用 Agent-as-a-Judge（如 Gandalf 模式）时，若某特定子维度（如 `Instruction Following`）的 FPR 持续 $> 20\%$，应通过本条引导将该子维度进一步拆解为确定性代码预检（如文件存在性、字数/页数/格式校验），仅把剩余纯语义判断留给 Agent Judge。
  - **回滚保诊断要求**：若将某类任务的推荐路由从混合判分改写为纯代码（或反向）后，在 `CHECK` 集上导致人类一致率下降或单题判分成本失控而回滚，必须记录“任务域、人机 MAE / $\kappa$ 变化、单题成本与 FPR 分解”，避免后续误判同一边界。
- **待追踪演化日志**：
  - `[2026-12-03 | init]`：基于 9 篇文献构建四层判分路由决策树，明确划定纯代码、列级混合、沙箱 Agent-as-a-Judge 与最小化 VLM 的工程边界。
