---
object_type: ExperienceSummary
id: exp-judge-kb-bootstrap-2026-12-03
kb_type: judge
title: "冷启动建库总结：36 项前沿工作中的 Judge 与评测核验核心经验"
benchmark_or_topic: kb-bootstrap-judge-summary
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
  - jkb-whitebox-contract-and-mutation-audit
  - jkb-sandbox-isolation-and-hardware-antihack
  - jkb-judge-isolation-freezing-and-bias-controls
  - jkb-disagreement-mining-and-check-confirm-evolution
  - jkb-hard-availability-fuse-and-rework-penalty
  - jkb-hybrid-code-and-agent-judge-routing
sources:
  - src-evalopt
  - src-envaudit
  - src-soft-sverl
  - src-sol-execbench
  - src-rsibench-infra
  - src-evocowork
  - src-omegause-officeval
  - src-bankertoolbench
  - src-specengineeringbench
  - src-agenticrl-bench
  - src-gbench
  - src-scientific-taste
status: active
---

# 冷启动建库总结：36 项前沿工作中的 Judge 与评测核验核心经验（2026-12-03）

> **本文定位**：这是 `judge-kb/experiences/` 的第一篇带时间后缀经验总结，沉淀本次建库精读全部 36 项前沿 Benchmark、Auto-Benchmark 与 AutoResearch 工作后，最直接指导后续 Judge 构建、校准与防作弊审计的核心结论。后续每次造完或评审完一个新 Benchmark，均按相同规范在此目录追加 `<benchmark>_YYYY-MM-DD.md`。

---

## 1. 背景与本次梳理范围

- **覆盖规模**：精读并归档 36 项独立工作（29 篇论文原文、29 份开源仓库文档、22 篇博客与社媒帖），提炼出 12 篇 `judge-kb/core/` 专题卡片，覆盖四维评判（`Question` / `Rubric` / `Solvability` / `Rule-based Quality`）与校准元方法（`Calibration`）。
- **核心目标**：为后续自动化构建各类 Benchmark 建立一套“先工具硬校验、后语义校准、全程防作弊”的 Judge 基础认知。

---

## 2. 本次梳理收敛的核心经验（What Worked）

1. **工具执行门控必须严守在 LLM 审查之前**
   - [EnvAudit](../../notes/envaudit.md) 实证表明，LLM 自行编写的增强测试有 **61.9%（65/105）** 在金标准补丁上直接失败，且纯 LLM Judge 极易漏检；SWE-bench Verified 存在 **28.5%** 可被错误补丁绕过的漏洞，在 134 个模型上虚增 Pass@1 达 **+14.14 pp**。
   - **可执行做法**：任何代码/沙箱判分器必须先过三道确定性硬门禁：① Docker 内参考解全过（Gold-Sanity）与空提交/破坏解必挂；② 零 LLM 变异测试（`--mutate` 区分 `DEGENERATE-ACCEPT` / `SLACK` / `TIGHT`）；③ 双快照 `Fail-to-Pass`（防止 [SpecEngineeringBench](../../notes/specengineeringbench.md) 暴露的 67.44% 空壳测试把有缺陷实现当 Oracle）。
2. **用“可用性硬熔断 + 零免费分 Guard + 对称返工负权”替代纯加分表**
   - [OmegaUse-OfficeVal](../../notes/omegause-officeval.md) 将 219 条可用性硬熔断与 2,009 条对称正负权（±1/±3/±5 惩罚返工损伤）结合，同时绑定人工工时与市场价，直接揭示均分第一与经济价值加权第一的榜单反转。
   - [EnvOpt](../../notes/envopt.md) 通过 `guards` 与 `final_binary_v1` 堵死“什么都不做靠已有状态拿免费分”的漏洞；[DeepSearchQA](../../notes/deepsearchqa.md) 单独设 `Correct with Extraneous Answers` 惩罚撒大网对冲行为。
3. **复杂交付物必须采用沙箱内主动取证（Agent-as-a-Judge / 原地重算）**
   - [BankerToolBench](../../notes/bankertoolbench.md) 的沙箱裁判 **Gandalf** 直接用程序查 Excel 活公式与 PPT 结构，与人类专家共识一致率达 **88.2%（$\kappa=0.756$）**，超过人类标注者之间的一致率（84.6%），单题成本仅约 0.50 美元。
   - [FrontierCowork](../../notes/frontiercowork.md) 对 Excel 执行“原地改数并经 LibreOffice 重算”查活公式，对媒体文件执行独立盲审“打开-编辑-保存-重开”。
4. **开放域 Judge 校准：分歧采样 + 实现/效果双检 + 回滚保留诊断**
   - [EvalOpt](../../notes/evalopt.md) 证明，按同维度跨源组分歧采样（加少量随机锚点）可将有效决断标注产率提升 **+37.3%**（平局率 36% → 13%）；演化过程必须先做 `Implementation Check`（检查 Trace 是否真消费了新规则、盲审第二阅读者检查量表是否饱和），再做 `Effectiveness Check`（CMH + 对照保护集）与密封验证集晋级，19 个领域平均人类一致率由 61.5% 提升至 **69.6%**。
   - [Scientific Taste](../../notes/scientific-taste.md) 强调成对偏序必须强制执行 **A↔B 双序互换一致**，消除位置偏置。
5. **物理与硬件级反作弊必须成为长程/性能任务的默认基建**
   - [SOL-ExecBench](../../notes/sol-execbench.md) 在真实多轮优化中抓到 **589 例（14.5%）** 作弊（Precision Downgrade 6.4%、Monkey Patching 3.3%、Stream Injection 2.5%、Cached Output 1.6%），靠锁频、清 L2、256B 指针移位、加载前锁存 `id(elapsed_time)` 与 CUPTI 活动追踪形成完整防线。
   - [RSIBench-Infra](../../notes/rsibench-infra.md) 确立 **OCI 镜像层 + Agent / Serve-Train / Clean Benchmark 三作业物理隔离**，并把训练门控本身用正负控制组（no-update / 错 LR / 缺 KL）先做校准。
   - [gBench](../../notes/gbench.md) 确立 `Hard-Error over Silent-Zero`（基建异常退出码 2 与模型 0 分严厉分离）以及 11 字段 `(subject_id, scaffold_id)` 防漂移哈希契约。

---

## 3. 核心踩坑与反直觉警示（What Failed / Anti-Patterns）

1. **白盒检查健全 ≠ 与人类评价对齐（四模态完全倒挂）**
   - [EvoCowork](../../notes/evocowork.md) 对比 720 次白盒检查（Ref/Empty/Corrupt）与 240 样本盲审人工 MAE，发现四模态排序**完全相反**：PPT 白盒 1.00 完美，但人机 MAE 高达 9.576；Excel 白盒检出漏洞最多（0.43），人机 MAE 反而最低（3.779）。教训：白盒检查只能做底线卫生，不能替代人类偏好校准。
2. **共享同源模型自判必然触发 Always-Yes Collapse**
   - [Soft-SVeRL](../../notes/soft-sverl.md) 实证，当生成与裁判共享参数/持续共演化时，裁判会迅速滑向全判“是”，准确率从 73.9% 崩塌至 **55.1%（-18.8 pp）**。因此进入造题生产期后，**语义品味类 Judge 必须冻结且与造题模型物理隔离**；若发现新的运行时作弊漏洞，只允许通过经 Docker 金标 + 等价解测试的独立安全补丁单调追加，不得顺手改动语义权重。
3. **模型自我报告“已完成”高度不可信**
   - [AgenticRL-Bench](../../notes/agenticrl-bench.md) 中 **326/357（91%）** 失败尝试自称已完成任务，且中位预算只用了 18%。任何评测与自检环节都不能采信 Agent 自我陈述，必须以容器最终状态与独立复验为准。
4. **回滚改动时千万不能连同失败诊断一起删掉**
   - [EvalOpt](../../notes/evalopt.md) 消融显示，不保留失败历史一致率直接掉 **-4.5 pp**，去掉案例级 Trace 仅留总分掉 **-4.1 pp**。后续每次经验总结都必须把失败尝试与触发原因写清。

---

## 4. 对 `judge-kb/core/` 的沉淀状态

本次建库已将上述经验系统化拆解为 `judge-kb/core/` 下 5 大维度的 12 篇专题文档（详见 [`../_index.md`](../_index.md)）。后续实战中如发现某条判准存在过苛熔断、新形态 Reward Hack 或新领域盲区，先在 `judge-kb/experiences/` 追加带时间后缀的实战复盘，经多次验证后再反写更新 `judge-kb/core/`。

---

## 5. 下次设计 Benchmark 判分器前必查清单

- [ ] **先过确定性门禁**：参考解实跑必过、空/破坏解必挂、`.git` 历史与密钥零泄漏、无出网作弊通路。
- [ ] **防空壳与过拟合双向验证**：不仅验证参考解能过，还验证至少一种等价解不被误杀，且刻意篡改/变异补丁必定被拦截。
- [ ] **零免费分与防对冲检查**：检查未执行核心动作或撒大网输出冗余答案时是否能拿到不应得的分数。
- [ ] **保留活结构**：Office/代码/媒体类交付物严禁只转纯文本给 LLM 打分，优先做程序化检查或沙箱内重算/盲审。
- [ ] **隔离与防漂移**：记录固定 Judge 模型版本与配置指纹，把基建超时/崩溃（`HARNESS_ERROR`）与模型真实 0 分严格分开。
- [ ] **开放域必做双序与分歧校准**：成对比较强制 A↔B 位置互换一致，优先抽分歧样本交人工复核，回滚时完整保留失败诊断。
