---
object_type: ExperienceSummary
id: exp-builder-kb-bootstrap-2026-12-03
kb_type: builder
title: "冷启动建库总结：36 项前沿工作中的 Benchmark 造题与环境合成核心经验"
benchmark_or_topic: kb-bootstrap-builder-summary
date: "2026-12-03"
domains:
  - general
  - infra
  - finance
  - code
  - cowork
  - office
  - retrieval
  - multimodal
related_patterns:
  - bkb-single-source-of-truth-world-scene-task
  - bkb-behavior-probe-and-solvability-bucketing
  - bkb-psychometric-blueprint-and-grounded-spec
  - bkb-recipe-runtime-and-harbor-containerization
  - bkb-continuous-upper-bound-and-budget-asymmetry
  - bkb-structured-executor-and-contrastive-refinement
sources:
  - src-envopt
  - src-benchharness
  - src-autobenchmark-meta-ram
  - src-coworkenv
  - src-finmathbench
  - src-sol-execbench
  - src-rsibench-infra
  - src-freshstack
  - src-widesearch
  - src-vidore-v3
  - src-metabench
  - src-mediastormbench-cameralog
  - src-evocowork
status: active
---

# 冷启动建库总结：36 项前沿工作中的 Benchmark 造题与环境合成核心经验（2026-12-03）

> **本文定位**：这是 `builder-kb/experiences/` 的第一篇带时间后缀经验总结，浓缩本次建库精读全部 36 项前沿工作后，最直接指导“如何高效造出高区分度、可执行、低废题率 Benchmark”的实战原则。之后 Agent 每构建完一个新 Benchmark，都应按规范在此目录追加 `<benchmark>_YYYY-MM-DD.md`。

---

## 1. 背景与本次梳理范围

- **覆盖规模**：精读并归档 36 项独立工作（涵盖 Finance、Code、Cowork/Office、Infra、Knowledge Retrieval、AutoResearch、Multimodal 基准及 `EnvOpt` / `BenchHarness` / `Meta RAM` / `CoworkEnv` / `metabench` 等合成框架），提炼出 12 篇 `builder-kb/core/` 专题配方，贯通任务规划、环境构造、真值生成、难度加压与行为探针过滤 5 个阶段。

---

## 2. 本次梳理收敛的核心经验（What Worked）

1. **用“单一真值源（World → Scene → Task）”根治题面、环境与判分器三者脱节**
   - [EnvOpt](../../notes/envopt.md) 证明，把自然语言请求、用户侧白名单事实与状态优先 Checker 从同一个 `setup → make_task(data)` 真值对象同步派生，再配合白盒 `validation_cases` 与 8-rollout 行为探针，可将可学习有效任务比例从 **21.4% 跃升至 58.5%（2.7×）**，并在下游 Qwen3-4B 后训练上带来 **+16.22 pp** 增益。
   - [MediaStormBench-CameraLog](../../notes/mediastormbench-cameralog.md) 用同一套厂商公式代码库同时派生正负样本、合成色卡与解析基线，并加入 `curve_absent` 拒答探针与机身/曲线解耦子集，彻底封死靠元数据或画面先验猜答案的捷径。
2. **结构化规划-执行状态机远胜单次自由提示造题**
   - [BenchHarness](../../notes/benchharness.md) 消融实验显示，移除结构化 6 步 Executor 状态机（Proposal → Design → 参数化工具生成 → Repair → Final Review）后，终审通过率从 **76.7% 暴跌至 18.8%**；借助结构化流程重铸已饱和旧数据（80%–100%）可拉低模型得分 5.8–72.7 pp 并扩大区分度 +2.9–27.3 pp。
   - [AutoBenchmark (Meta RAM)](../../notes/autobenchmark-meta-ram.md) 实证，无约束自主造题迅速饱和（Opus-5 达 98.0），必须挂载细粒度规格（Spec）+ 只读哈希 Grounding 语料，并保留**环外 Held-Out 模型**防止针对单一基线对抗过拟合（挂载后 6 组模型得分立降 28–46.5 分）。
3. **把配方（Recipe）与隔离运行时（Runtime）解耦，用冻结快照保证长期可复现**
   - 跨领域高分基准已高度收敛到 **Harbor / Docker / OCI 标准化封装 + 断网（`nftables`）/ 离线冻结 MCP 或固定网页快照**（[CoworkEnv](../../notes/coworkenv.md)、[EvoCowork](../../notes/evocowork.md)、[FrontierCowork](../../notes/frontiercowork.md)、[BankerToolBench](../../notes/bankertoolbench.md)、[SpecEngineeringBench](../../notes/specengineeringbench.md)、[BrowseComp-Plus](../../notes/browsecomp-plus.md)）。
   - [FreshStack](../../notes/freshstack.md) 展示低成本高新鲜度路线：基于 2023+ 新兴技术文档固定 GitHub 快照 + 多异构检索器 Oracle 池化 + 激进剔除含未支撑要点题（-34.2%），总构造成本仅约 **270 美元**（较人工降 70 倍）。
4. **用程序化公式/信息差构造“确定正确且难记忆”的真值**
   - [FinMathBench](../../notes/finmathbench.md) 利用 148 条可执行公式库 + 参数随机化 + Mask-for-Solve 反向遮蔽未知量 + 层级 DAG 组合设题 + 6 道生成期硬校验，低成本生成绝对准确且不可背题的金融计算题。
   - 造题侧持有完整多源信息/参考规范/解析基线，答题侧只拿到真实业务单路或杂乱文件（[WideSearch](../../notes/widesearch.md)、[SpecEngineeringBench](../../notes/specengineeringbench.md) 中移除 Issue 提示仅给中性 PRD），通过信息差与反事实必要性自然拉高难度。
5. **用连续物理上界、严格全对指标与稀疏 IRT 打破饱和并控制评测成本**
   - 二元 0/1 易饱和时，优先采用有物理/理论上界的连续指标（[SOL-ExecBench](../../notes/sol-execbench.md) 的 `SOL Score` 与优化空间回收率相关性 $r=0.981$，远胜相对加速比的 $r=0.10$），或转向严格整表/整集合全对率（[WideSearch](../../notes/widesearch.md) 整表 SR ≤5.1%；[DeepSearchQA](../../notes/deepsearchqa.md) 存在 13–15 pp 全对鸿沟）与交互轮数/Token/检索开销指标。
   - [metabench](../../notes/metabench.md) 证明，用 1D-IRT + 分位 Fisher 信息可将大题库压缩至 **<3%** 规模（858 题 A 集 + 751 题互斥 B 集 + 选项置换），总榜预测 RMSE 仅 **0.582%（Spearman $r=0.998$）**，非常适合作为迭代期低成本代理评测集。

---

## 3. 核心踩坑与低效尝试警示（What Failed / Anti-Patterns）

1. **只靠闭卷知识就能答对、或包含事后提示泄漏的“假难题目”**
   - 多个基准（[BrowseComp-Plus](../../notes/browsecomp-plus.md)、[WideSearch](../../notes/widesearch.md)、[ViDoRe V3](../../notes/vidore-v3.md)）都把**多模型闭卷面板测试**作为必选剪枝关口；从真实 Agent 轨迹切片造题（[Terminal-Bench 轨迹指南](../../notes/terminal-bench-trajectory-guide.md)）时，必须在错误决策前夕干净切片，严禁在题面泄露事后根因或修复路径。
2. **域内演化提分不等于跨任务泛化，盲目改代码容易引爆工程崩溃**
   - [EvoCowork](../../notes/evocowork.md) 实证，自动化进化（ACE/AHE）在域内能提分 +4.90 / +2.64，但跨文件迁移几乎归零甚至负迁移（+0.03 / -1.72），且 AHE 耗费 4.6× Token 却因改动代码对 `list` 调用 `.split("\n")` 导致 **31/120 次直接崩溃**。教训：演化优先改结构化知识/模板，代码改动必须过边界回归烟雾单测，且必须保留跨任务 OOD 验收集。
3. **忽略行为探针分桶与实例上限，导致易题垄断训练/评测信号**
   - [CoworkEnv](../../notes/coworkenv.md) 与 [EnvOpt](../../notes/envopt.md) 均强调必须用多轮采样过滤掉全过（`TRIVIAL`）与全挂（`UNSOLVABLE`）废题；[SWE-Gym](../../notes/swe-gym.md) 揭示若不设单题采样上限（`Cap=2`），简单题会迅速淹没高难度样本。
4. **混淆“环境构造缺陷”与“任务规划缺陷”**
   - [EnvOpt](../../notes/envopt.md) 在自动修复中明确将缺陷路由为两类：工具崩溃/状态不同步/Checker 误判走 `env_builder` 修环境，题干歧义/任务目标不合理走 `planner` 修题面，避免用改题干去掩盖环境 Bug。

---

## 4. 对 `builder-kb/core/` 的沉淀状态

本次建库已将上述经验系统化拆解为 `builder-kb/core/` 下 5 大阶段的 12 篇配方文档（详见 [`../_index.md`](../_index.md)）。后续每完成一个新 Benchmark 的构建，Agent 需在本目录提交带时间后缀的复盘文件 `<benchmark>_YYYY-MM-DD.md`；仅将跨多个 Benchmark 复现的通用方法提炼进 `builder-kb/core/`，单次业务语料与临时调优保留在当次经验总结中。

---

## 5. 下次构造新 Benchmark 前必查清单

- [ ] **先定蓝图与一手 Grounding**：明确覆盖维度配额并挂载只读原始语料/真实生产轨迹，严禁脱离场景裸生题。
- [ ] **单一真值源派生**：尽量由同一份结构化目标数据同步生成题干、初始环境状态与状态优先 Checker，避免三者口径割裂。
- [ ] **隔离与可复现封装**：容器化断网运行，网页/文档/API 数据做日期冻结快照，确保半年后重跑结果一致。
- [ ] **闭卷与参考解双准入**：参考解在隔离环境内必过（≥0.9/全过），多模型闭卷直答必低分，剔除纯记忆题与无解错题。
- [ ] **多模型行为探针分桶**：用强弱基线多轮探测剔除全对/全错无区分度废题，并保留至少一个不参与迭代反馈的 Held-Out 模型验证泛化。
- [ ] **完成后提交复盘**：把本次良率、有效配方、废题根因与踩坑教训写入 `builder-kb/experiences/<benchmark>_YYYY-MM-DD.md`。
