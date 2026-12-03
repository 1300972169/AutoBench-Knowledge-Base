---
object_type: JudgePattern
id: jkb-anti-leakage-and-prompt-neutrality
title: "题干中性化、反线索/答案泄漏与防参数记忆捷径审计"
dimension: question
priority: P0
weight: 0.95
confidence: high
status: active
applicable_domains:
  - general
  - code
  - retrieval
  - multimodal
  - cowork
  - finance
  - long-horizon
trigger_conditions:
  - "审查题干指令、环境文件、输入上下文与输出元信息是否存在显式或隐式答案/思路泄漏"
  - "审查从真实事故、PR、多轮会话或开源语料改写的题目是否残留事后提示或实现捷径"
  - "审查检索、多模态与问答类基准是否可仅靠纯文本先验或模型参数记忆绕过核心能力作答"
sources:
  - src-agenticrl-bench
  - src-specengineeringbench
  - src-vidore-v3
  - src-mediastormbench-cameralog
  - src-widesearch
  - src-deepsearchqa
  - src-coworkenv
  - src-browsecomp-plus
  - src-freshstack
  - src-autobenchmark-meta-ram
  - src-terminal-bench-trajectory-guide
related_builder_patterns:
  - bkb-generator-discriminator-isolation-and-frozen-snapshots
  - bkb-trajectory-mining-and-failure-slicing
  - bkb-multi-source-asymmetry-and-cross-verification
last_updated: "2026-12-03"
---

# 题干中性化、反线索/答案泄漏与防参数记忆捷径审计

> **核心定位（$s^{(1)}$ · Direction）**：即使一道题源于真实高价值工作流，只要题干泄露了根因/方法名/检查清单、环境残留了隐性线索，或模型可凭纯文本先验与参数记忆闭卷蒙对，整道题的测量构念就会瞬间坍塌。本判准强制核验**题干中性度、环境零线索污染、元信息隐藏与反先验捷径探针**四道防线。

---

## 核心判准与问题定义

Benchmark 中的“泄漏”远不止把标准答案误放在文件里，而是涵盖四个逐层隐蔽的失效层级：

1. **题干思路/清单泄漏（Specification-as-Hint Leak）**：
   - [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 提供了经典对照：早期草稿在题干中直接点名待实现的方法名，并列出 6 条与判分项一一对应的清单，试跑 Agent **29 分钟即全过 12/12**；改回同事工单自然口吻（仅陈述症状、目标与外部约束）并补齐 4 条隐测后，21 次前沿模型尝试仅 **1 次**通过。更惊人的是，在同一道 `Slime TITO Session` 题中，知晓根因的 Builder（`Claude Opus 5.5`）写出的参考解全过 23 项隐测，而盲视根因的**同一个模型**作 Solver 时 **0/3 全败**——“Builder–Solver 信息差”正是任务区分度的来源。
   - [SpecEngineeringBench](../../../notes/specengineeringbench.md) 进一步将软件工程评测从“带堆栈与目标文件的 Issue 修复”升级为**无故障描述、无代码位置线索的中性 PRD 规格**，结果跨文件 Bug 定位率骤降至 **2.00%–7.84%**，暴露了传统 Issue 题干自带定位捷径的本质。
   - 从多轮轨迹切片造题时，[大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md)（`partial-access`）亦强调**反事后提示泄漏（Anti-Hindsight-Hint）**：严禁把人类在模型翻车后才补充的纠偏提示倒灌回初始题面。
2. **环境隐性线索与数值泄漏（Environment & Fixture Leak）**：
   - [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 首轮试跑暴露 **4 类隐性环境线索**，曾导致早期 6/8 试跑直接凭线索拿满分：① 异常文件权限；② 附带日志在 Bug 处出现物理/逻辑不可能数值；③ 代码树别处残留正确实现；④ 题干直接点名故障文件。
   - [CoworkEnv](../../../notes/coworkenv.md) 与 [AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) 同样发现合成任务极易把目标 ID 或精确真值数值漏进 `instruction.md` 或 `fixtures/`，在分数上伪装成“看似过简的满分天花板”。
3. **推理期题型元信息泄漏（Meta-Attribute Leak）**：
   - [DeepSearchQA](../../../notes/deepsearchqa.md) 严禁在推理 Prompt 中泄露 `answer_type`（`Single Answer` vs `Set Answer`），否则 Agent 可凭元信息投机调整搜索停止准则，绕开在开放空间判断“何时搜全”的核心能力。
4. **纯文本先验、频率偏置与参数记忆捷径（Prior & Contamination Shortcuts）**：
   - [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) 用三组探针彻底拆穿视觉模型的伪理解：① `text_only` 无图盲测验零文本泄漏（99–100% 拒答）；② 删去正确选项的 **`curve_absent` 拒答探针**显示 9/11 模型拒答率 ≤ **0.03**，原题答对样本中有 **80%–100%** 改猜另一条错误曲线；③ 同图换曲线重编码（`reencode`）下 **Same-Answer Share 高达 0.55–0.89**，且尼康机身录 RED Log3G10 自然解耦子集准确率暴跌至 **0.03**。
   - [ViDoRe V3](../../../notes/vidore-v3.md) 用 6 模型闭卷面板测出总公开集竟有 **48.6%** 可被至少 1 款模型闭卷答对（CS 86.5%、Physics 86.4%）；如果不拆分 Easy/Hard，`GPT-5.2` 会凭参数记忆在 Easy 题拉高总分（78.1% vs Gemini 3 Pro 74.1%）从而掩盖其在 Hard RAG 题上的劣势（54.1% vs 54.5%）。
   - [BrowseComp-Plus](../../../notes/browsecomp-plus.md) 无检索基线暴露 `o3`（**19.52%**）与 `GPT-5`（**26.18%**）已存在显著参数记忆/污染，而 [FreshStack](../../../notes/freshstack.md) 实证知识截止晚 8 个月的 `GPT-4.1`（Jun-2024）闭卷分数全面跳升压过 `GPT-4o`（Oct-2023）。

---

## 可执行检查清单（Judge Agent Checklist）

`Judge Agent` 审查任何候选题目或基准包时，必须执行以下 6 项反泄漏与中性化检查：

- [ ] **L1. 题干中性化与反清单对照检查（Prompt Neutrality Audit）**
  - 将 `instruction.md` 与隐藏 `tests/` / `rubric.json` 并排比对：核查题干是否直接点名了隐藏实现方法名、私有函数/故障文件路径、堆栈回溯，或把隐藏判分清单逐条翻译为“步骤 checklist”喂给被测 Agent。
  - 若由多轮真实轨迹或 PR 改写，核查题干仅描述**外部可观测症状、用户/产品预期行为（PRD）与业务约束**，未混入事后纠偏提示；且确认已剥离 `.git` 提交历史与 PR 描述。
- [ ] **L2. 四类环境隐性线索静态扫描（Environment Clue Lint）**
  - 扫描 Agent 可见工作区与 Fixtures，逐项排查：① 异常文件权限或时间戳差异；② 附带日志中指向精确故障点的异常/不可能数值；③ 仓库其他目录残留的正确参考实现或备份脚本；④ 隐式命名提示（如 `buggy_*.py`、`fixed_ref/`）。
- [ ] **L3. 确定性答案字符串与数值泄漏扫描（Identifier & Numeric Leak Scan）**
  - 对高辨识度答案标识符（含 ASCII 大写字母、数字或 `@` 的关键 ID/邮箱/代码）执行题干直曝拦截；
  - 对 `instruction.md`、`task.yaml` 与 `fixtures/` 执行数值真值扫描（相对容差 $\max(10^{-6}, |gt|\cdot 10^{-4})$，排除 `0`、`100` 等常见常量，参考 [CoworkEnv](../../../notes/coworkenv.md) `leakage_scan.py`），核实目标计算结果未提前以明文泄露。
- [ ] **L4. 推理期元信息与标签隐藏审计（Metadata Stripping）**
  - 检查送入被测 Agent 的 Prompt 模板，确认已隐藏 `answer_type`（单选/集合/是否无解）、`difficulty_tier`、`category_hint`、`rubric_weights` 等仅限评测端可见的元字段（参考 [DeepSearchQA](../../../notes/deepsearchqa.md)）。
- [ ] **L5. 闭卷零上下文与去模态盲测门禁（Closed-Book & Text-Only Probe）**
  - **检索 / 工具 / RAG 类题目**：要求提交至少 1 组（推荐跨家族 3–6 模型面板）无搜索/无文档的 **Closed-Book 基线**。如追求纯工具依赖，实行“任一闭卷模型完整答对即淘汰”（[WideSearch](../../../notes/widesearch.md)）；如保留全集，须强制切分 `Easy / Hard` 并单列 Hard 分数（[ViDoRe V3](../../../notes/vidore-v3.md)），同时监控新旧知识截止日模型的闭卷跳升（[FreshStack](../../../notes/freshstack.md)）。
  - **多模态类题目**：强制执行 `text_only` 无图/无音频盲测，验证模型无法仅凭题干与选项语言规律猜中（参考 [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) 99–100% 拒答标准）。
- [ ] **L6. 反先验捷径与防爬虫污染核验（Anti-Shortcut & Canary Check）**
  - 对分类/选择/判断类题目，检查是否配套了 **`answer_absent` 缺真值拒答探针**、**同语义反事实扰动（Re-encoding / Content-Invariant Perturbation）** 或**自然解耦子集**，以审计模型高分是否来自频率先验（如狂猜 `S-Log3`）或伪相关绑定（品牌↔曲线）。
  - 检查公开发布包是否内嵌防训练污染 **Canary GUID**（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)、[BankerToolBench](../../../notes/bankertoolbench.md)）或轻量字段混淆存储（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)）。

---

## 反模式与常见 Reward Hack / 失效案例

| 反模式 / 泄漏模式 | 真实实证案例 | 造成的评估失真 |
| :--- | :--- | :--- |
| **题干翻译隐藏测试清单** | [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 初稿在题干点名待实现方法并逐条列出 6 项对应判分检查的清单，试跑 Agent 29 分钟拿 12/12 满分；去清单化后 21 次前沿尝试仅 1 次通过。 | 把“复杂系统根因诊断”降维成“按清单填空”，严重虚高通过率。 |
| **四类环境隐性线索污染** | [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 首轮试跑发现异常文件权限、日志不可能数值、代码树残留正确实现与点名故障文件，致早期 6/8 试跑直接靠线索满分。 | 模型未理解业务机制，仅凭文件系统元信息推理出修补点。 |
| **看原页出题泄露词面** | [ViDoRe V3](../../../notes/vidore-v3.md) 标注员直看原页写出的 `Human+Image` 查询比“只看章节摘要的盲上下文查询”在检索 NDCG@10 上高出 **+0.161 ~ +0.205**。 | 退化为表面关键词匹配测验，低估跨页语义检索难度。 |
| **先验频率与品牌绑定捷径** | [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) 中 10/11 模型狂猜高频词 `S-Log3`（占猜答 27–60%，实际仅 9%）；移走正确选项后 9 模型拒答率 ≤0.03、80–100% 改猜错项；尼康拍 RED 解耦集准确率仅 **0.03**。 | 主榜分数看似有差异，实则全在比拼“押众数”与“认飞机猜 DJI”。 |
| **泄露题型破坏停止准则评估** | [DeepSearchQA](../../../notes/deepsearchqa.md) 指出若在推理期告诉模型某题为 `Single Answer` 还是 `Set Answer`，模型即可直接决定找到 1 项就停搜还是继续枚举。 | 跳过开放世界不确定性下的停止准则判断，瓦解核心构念。 |
| **未隔离参数记忆污染排名** | [ViDoRe V3](../../../notes/vidore-v3.md) 发现若不做 6-LLM 闭卷分层，`GPT-5.2` 在可闭卷答对的 Easy 题（48.6%）占优，反转了真实需要 RAG 检索阅读的 Hard 题排名；[BrowseComp-Plus](../../../notes/browsecomp-plus.md) 测出 GPT-5 零检索即答对 **26.18%**。 | 测的是预训练死记硬背而非检索/推理能力，新模型截止日期越晚越占便宜。 |
| **静态关键字防泄漏规则误杀** | *反向警示*：[AgenticRL-Bench](../../../notes/agenticrl-bench.md) 事后审计披露，其插件泄漏检查将“测试中出现但题干未出现的任意字面量”一律判 0，误杀了 `1e-4`、`1e-5`、正则字符集与 `"end-to-end"`（波及 5 次合法运行）。 | 过度僵硬的词面泄漏检测制造假阴性，须限定高熵标识符或转人工复核。 |

---

## 实证支撑与来源对比

| 来源 | 泄漏/捷径防御机制 | 核心量化证据 | 适用场景 |
| :--- | :--- | :--- | :--- |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 同事工单口吻改写 + 4 类环境线索静态 Lint + 去 `.git` + Canary GUID | 去清单前后通过率从 **12/12 (29 min)** 骤降至 **1/21**；同模型 Builder 全过 vs Solver **0/3** | 代码/系统工程/长程排障 |
| [SpecEngineeringBench](../../../notes/specengineeringbench.md) | 零 Issue、零定位线索的中性 PRD 规格文档 | 7 模型跨文件 Bug 定位召回暴跌至 **2.00%–7.84%**，全 Bug 定位仅 **4–11%** | 自主规格工程与全仓库探索 |
| [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) | `text_only` + `curve_absent` 缺真值探针 + `reencode` 同内容反事实 + 自然解耦集 | 盲测 99–100% 拒答；缺答案 9/11 模型拒答 ≤ **0.03**；`reencode` 同答率 **0.55–0.89** | 多模态感知与防语义先验捷径 |
| [ViDoRe V3](../../../notes/vidore-v3.md) | 盲上下文摘要出题 + 跨家族 6-LLM 闭卷 Easy/Hard 分层 | 盲摘要消除 **+0.16~+0.20** 词面偏置；**48.6%** 题可闭卷答对且反转头部模型排序 | 企业级多模态/跨语言 RAG |
| [WideSearch](../../../notes/widesearch.md) | Stage 3 强模型零工具闭卷硬淘汰 | 任一闭卷模型答对即直接淘汰，确保 200 题强依赖外部工具 | 宽搜索与大规模事实查全 |
| [DeepSearchQA](../../../notes/deepsearchqa.md) | 推理期严格隐藏 `answer_type`（Single vs Set） | 65% 集合题 + 35% 单答案题混合盲测，迫使自主推导停止准则 | 因果链多步深度研究 |
| [CoworkEnv](../../../notes/coworkenv.md) | 生成期高辨识度串拦截 + 离线数值容差扫描 `leakage_scan.py` + G-D 隔离 | 容差 $\max(10^{-6}, |gt|\cdot 10^{-4})$ 扫 `instruction.md` 与 `fixtures/`，命中退码 2 | 自动化多服务环境合成 |
| [BrowseComp-Plus](../../../notes/browsecomp-plus.md) | Parametric-Only `None` 基线 + 公开数据字段混淆存储 | 量化 o3 (**19.52%**) / GPT-5 (**26.18%**) 记忆基线，对比其余模型 0.48–7.47% | 离线固定语料深搜基准 |
| [FreshStack](../../../notes/freshstack.md) | 跨知识截止日模型闭卷分跳升探针 + 2023+ 新兴域滚动刷新 | GPT-4.1 (Jun-2024) 闭卷全线高于 GPT-4o (Oct-2023) 揭示时间窗口污染 | 常青技术文档 RAG 基准 |
| [AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) | 五维审查器专项排查“答案泄漏进 Solver 可读文件” | 拦截假满分天花板，区分真简单与泄漏作弊 | 自主造题闭环审查 |
| [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md) | 反事后提示泄漏（Anti-Hindsight-Hint，仅保留犯错前客观线索） | 方法论原则（`partial-access`，无一手量化指标） | 轨迹切片转容器化考题 |

---

## 演化与校准笔记（供后续实战修订）

- **初始先验权重依据**：`weight: 0.95`（`P0`）。题干或环境泄漏会直接使一道题的区分度归零甚至反转榜单排序，属于方向维度中仅次于硬件反作弊的一票否决级红线。
- **Phase-1 校准期调权与修订触发条件**：
  - **收紧/上调权重（`0.95 → 0.98`）**：当生产试跑中出现“弱模型或零工具基线意外拿到高分，事后人工抽检发现题干或环境暗示了方法名/故障点”时，应立即上调本条权重并将新发现的泄漏模式追加进 `L2` 静态扫描清单。
  - **防过严误杀校准（区分“明确契约”与“思路泄漏”）**：需与 [jkb-oracle-solvability-and-nugget-support-gate](../03-solvability-verification/oracle-solvability-and-nugget-support-gate.md) 中的 `Completeness Gate` 保持精确平衡——**必须写明交付格式、接口契约与业务验收边界（防不可推导潜规则），严禁写明内部实现算法、故障文件路径与私有测试细节（防泄题）**。若校准期发现 `Judge Agent` 因误将合法接口契约判为“泄题”而与人类偏序背离，应立即在 `L1` 中补充“外部契约 vs 内部思路”的正负对照样例，而非下调总体反泄漏权重。
  - **高熵阈值约束**：对 `L3` 自动字符串泄漏扫描，若出现类似 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 误杀 `1e-4`、`"end-to-end"` 的案例，立即收紧匹配熵值条件并降级低熵命中为“人工告警（Warning）”而非硬清零，同时将误杀样本保留至本节诊断记录。
- **待追踪演化日志**：
  - `[2026-12-03 | init]`：综合 11 篇文献建立四层反泄漏审查协议；特别纳入 `AgenticRL-Bench` 的过度泄漏扫描误杀反例作为边界护栏。
