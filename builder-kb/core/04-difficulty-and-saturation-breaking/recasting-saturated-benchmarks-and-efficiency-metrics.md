---
object_type: BuilderPattern
id: bkb-recasting-saturated-benchmarks-and-efficiency-metrics
title: "饱和数据集重铸与宽深效率多维加压（Recasting Saturated Benchmarks & Efficiency Metrics）"
stage: difficulty-scaling
priority: P1
weight: 0.91
confidence: high
status: active
applicable_domains:
  - general
  - multimodal
  - retrieval
  - office
  - cowork
  - finance
  - code
trigger_conditions:
  - "现有公开标注数据集或单步主指标已被前沿模型刷至 80%–100% 饱和，难以拉开代际区分度"
  - "预算有限无法从零采集全部原始语料，需要基于存量标注资产低成本重铸高难度、高区分度新基准"
  - "需要打破模型仅凭语义先验猜测、暴力堆砌 Token/耗时或仅在单模态过拟合刷榜的伪高分假象"
sources:
  - src-benchharness
  - src-widesearch
  - src-deepsearchqa
  - src-specengineeringbench
  - src-mediastormbench-cameralog
  - src-finmathbench
  - src-omegause-officeval
  - src-frontiercowork
  - src-evocowork
  - src-vidore-v3
  - src-multikernelbench
related_judge_patterns:
  - jkb-real-workflow-and-counterfactual-necessity
  - jkb-hard-availability-fuse-and-rework-penalty
  - jkb-atomic-checklist-and-weighted-rubric
last_updated: "2026-12-03"
---

# 饱和数据集重铸与宽深效率多维加压（Recasting Saturated Benchmarks & Efficiency Metrics）

> **一句话原则**：不必推倒重来烧钱重采原始素材；通过对已饱和的存量标注数据施加**确定性跨模态干扰重铸**、**广度查全 × 零失误约束**、**跨文件/多页/多缺陷组合放大**、**自然解耦反先验对照**以及**工时/市价/Token 帕累托效率加压**，可在严守题目 100% 合法可解的前提下将模型得分压低 20–70 pp 并显著拉大区分度。

## 核心合成原理

当传统单步 QA、单文件代码修复或单模态办公基准快速饱和时，盲目加长题干或故意制造残缺歧义只会产出“伪难度”——[BenchHarness](../../../notes/benchharness.md) 明确确立了一条铁律：**由残缺、歧义或破损证据导致的“难”绝不计入有效难度，必须倒扣正确性**。真正的高质量抗饱和来自**五条正交且完全客观可验的加压轴**：
1. **旧数据确定性工具重铸（Deterministic Recasting）**：保持底层真值与可解性不变，调用参数化确定性变换工具（多音色重叠混音、带人声歌词干扰、1–5 级可控图像退化、跨模态误导文本/场景干扰、隐式线索外链推理）重包装原准确率 80%–100% 的旧标注数据，实证压低得分 **5.8–72.7 pp** 且把模型间区分度扩大 **+2.9 至 +27.3 pp**（[BenchHarness](../../../notes/benchharness.md)）。
2. **广度查全 × 多实体/多缺陷组合加压（Breadth & Compositional Scaling）**：利用“单步简单但规模零失误极难”与“单模态增益不自动迁移到跨文件协同”的结构性鸿沟——如将单点搜索扩至 1,000–2,000 单元格宽表（整表 SR 压至 **≤5.1%**，[WideSearch](../../../notes/widesearch.md)）、将单 Bug 扩至 4–15 共存跨文件 Bug（跨文件定位暴跌至 **2.0%–7.8%**，[SpecEngineeringBench](../../../notes/specengineeringbench.md)）、将单公式扩至 N4 DAG（GPT-4o **72.9% → 14.0%**，[FinMathBench](../../../notes/finmathbench.md)）、将单模态办公组合为 5.7 个协同输出文件的 Cross-office OOD（Expert 分仅 **3.54–6.06**，[EvoCowork](../../../notes/evocowork.md)）。
3. **破除语义先验与统计偏置（Decoupling Shortcuts）**：利用现实世界自然解耦特例（如尼康机身内录 RED Log3G10，准确率暴跌至 **0.03**）、同语义反事实重编码与缺正确选项拒答探针（[MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md)），以及 Mask-for-Solve 反向求参数 + 50% 表格/单位扰动（[FinMathBench](../../../notes/finmathbench.md)）。
4. **多页分散 × 混合模态 × 跨语言 × 像素溯源叠加**：[ViDoRe V3](../../../notes/vidore-v3.md) 回归证明多页分散每多 1 页 NDCG@10 稳降 **-0.024**（1 页 76.4 → 20+ 页 39.0），混合模态页（45.1）远难于纯文页（59.3），叠加页内视觉边界框溯源后前沿 VLM（0.065–0.089）与人类上限（0.602）出现断崖代差。
5. **饱和主指标转测经济价值与成本帕累托（Economic & Efficiency Framing）**：引入任务级人工工时 $H_t$、市场估价 $P_t$ 与 Token/美元成本前沿，戳穿“靠简单题刷均分”或“暴力堆 4× Token 换微弱提分”的伪领先（[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)、[FrontierCowork](../../../notes/frontiercowork.md)）。

## 操作配方（Builder Agent Recipe）

### 配方 1：饱和多模态标注集的确定性重铸流水线（[BenchHarness](../../../notes/benchharness.md)）
1. **筛查可复用母池**：从已饱和（80%–100%）的高质标注数据集检索满足模态与元数据的 Dataset Card，通过 `Assess` 实样抽检确认底层真值无误。
2. **施加正交确定性变换（严禁破坏可解性）**：
   - **听觉加压**：多音色/语速/音量可控 TTS → 多轨目标说话人追踪（speech segment mixing）→ 低/中/高环境噪声注入 → 混入带人声伴奏的背景歌词干扰（Lyric Interference）；
   - **视觉加压**：1–5 级可控图像退化（模糊、光度畸变、压缩伪影、非关键区遮挡）+ 跨模态误导文本（Textual/Scene Misdirection）+ 结合外部实证检索构造多步视觉推理题；
   - **验证信号依赖（TSD）**：确保去掉目标模态信号后无法答对，同时保留 100% 证据对应（参考人工核验达 99.1% 证据对应、98.2% 正确率）。

### 配方 2：跨维度组合加压（宽搜索 / 多缺陷 / 多文件 / 多页 / 高维张量）
按所属领域选择对应组合杠杆：
- **检索与信息收集**：
  - 宽表查全（[WideSearch](../../../notes/widesearch.md)）：定义含唯一主键与 1,000–2,000 原子单元格的结构化表，强制同步输出 **整表 SR（防饱和）+ Row F1 + Item F1（平滑梯度）**；
  - 完备集合（[DeepSearchQA](../../../notes/deepsearchqa.md)）：将 65% 题目设为因果链枚举集合题并加测否定排除约束，强制暴露 13–15 pp“最后一英里”停止准则鸿沟；
  - 文档多页分散 + 像素溯源（[ViDoRe V3](../../../notes/vidore-v3.md)）：提高跨页分散度与图文表混合页占比，并增设 `<bboxes>` 像素级证据定位子任务与跨语言翻译查询。
- **代码与 Infra**：
  - 多缺陷跨文件聚合（[SpecEngineeringBench](../../../notes/specengineeringbench.md)）：在单快照聚合 4–15 个真实 PR，**刻意提高跨文件契约失配 Bug（召回仅 2–8%）与不完整实现（缺失输入校验漏报 93%+）权重**；
  - 张量维度/阶数轴加压（[MultiKernelBench](../../../notes/multikernelbench.md)）：针对“2D 示例无法泛化到 3D 测试”的短板，将输入维度阶数（Rank）与 14 细粒度功能类作为显式加压轴。
- **办公与计算**：
  - 跨文件协同组合（[EvoCowork](../../../notes/evocowork.md)）：要求基于多源输入同步交付 5+ 个口径勾稽、原生可编辑文件（PPT+DOCX+XLSX），并强制作为 **OOD 保留测试集**检验单模态演化是否真泛化；
  - DAG 链式 + 表格/单位扰动（[FinMathBench](../../../notes/finmathbench.md)）：沿 N1→N4 递增公式链深度，叠加 50% Markdown 表格、50% 单位尺度变换（元→万元）与无关干扰项。

### 配方 3：反先验解耦与四级控制诊断矩阵（[MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md)）
构造易被模型背诵高频先验刷分的感知/分类任务时，同步派生三组去快捷对照：
1. **自然解耦子集**：主动采集现实中打破“表面特征 ↔ 目标标签”强绑定的跨范式特例（如尼康机身拍 RED Log）；
2. **同语义反事实重编码 + 缺真值拒答探针**：保持高层画面/文本语义完全不变仅改变底层目标属性（计算 Same-Answer Share），并复制原题删除正确选项（唯一正解变为 `Cannot be determined`）抓出 95%–100% 盲猜切换；
3. **渐进知识支架矩阵**：配套 `无输入 text_only（防文本泄漏）→ 纯输入 → +规范文档 → +专家操作指南`，精准解耦“缺知识 / 缺参考锚点 / 缺底层测量力”。

### 配方 4：经济价值与效率帕累托双轨指标改造
当准确率区分度收窄或需要刻画真实部署 ROI 时，在任务元数据与评测报告层增补两套维度：
- **工时/市价价值加权（[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)）**：采用防拖延/防偷懒激励协议（返工计耗时但激励分清零 + 差值 `>1.3×` 增测第三人 + 取两最短合格均值）测得人工工时 $H_t$，与三专家极差比 $\ge 2$ 裁异常值估价 $P_t$，同步报告 $\mathrm{Score}_{\mathrm{time}} = \sum H_t \cdot s_t$ 与 $\mathrm{Score}_{\mathrm{price}} = \sum P_t \cdot s_t$。
- **成本-Token-时延帕累托报告（[FrontierCowork](../../../notes/frontiercowork.md)）**：按领域等权聚合，强制拆解 `uncached input / cache read / output` 美元成本与耗时，暴露“高 Token 消耗不等于高分”（如 14.6–18.5M tokens 反输给 4.4–4.8M tokens）。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：把“噪声过载/不可辨认”伪装成高难度**
  - *实证风险*：[BenchHarness](../../../notes/benchharness.md) 警示音频噪声/退化若超过人类可辨阈值，题目即变为损坏废题（应扣 Correctness 而非加难度分），且审查器仅读文本转写可能漏检此类声学失真；多模态加压必须控制退化档位并做人类可解性抽检。
- **Anti-Pattern 2：单一极端严格指标造成全员零分失去梯度**
  - *实证风险*：[WideSearch](../../../notes/widesearch.md) 指出 5,000 格里错 1 格即整表 SR 归零（顶尖模型仅 ≤5.1%，单 Agent Pass@128 仍 <20%）；高加压任务必须采用“**严格整任务成功（抗饱和天花板）+ 细粒度行/原子 F1（提供平滑爬坡梯度）**”双指标并行。
- **Anti-Pattern 3：只测等权均分忽略任务经济跨度**
  - *实证风险*：[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 实证 GLM-5.2 以 17.91 居均分第一，但 Qwen3.7-Plus（均分 17.51，成本仅 $0.215/题）在工时加权（34.73 vs 30.13）与价格加权（106.50 vs 93.51）均逆袭第一——均分榜首不等于经济价值榜首。
- **Anti-Pattern 4：重铸过度依赖单一母数据集导致覆盖受限**
  - *边界警示*：[BenchHarness](../../../notes/benchharness.md) 依赖 `General-Bench` 等既有高质量标注源与预置工具库，且产出仍偏静态 QA/单选；若目标需要动态交互与状态修改，应切换至 [World → Scene → Task 单一真值源](../02-environment-and-runtime-synthesis/single-source-of-truth-world-scene-task.md)。

## 实证支撑与来源对比

| 来源 | 饱和破局 / 效率加压机制 | 关键量化实证 |
| :--- | :--- | :--- |
| [BenchHarness](../../../notes/benchharness.md) | 确定性多模态干扰/退化/误导工具重铸旧标注数据集（80%–100% 原准确率） | 6 套配对基准压低同批模型分 **5.8–72.7 pp**，拉大区分度 **+2.9 至 +27.3 pp**；16 套基准人工正确率 **98.2%** |
| [WideSearch](../../../notes/widesearch.md) | 宽表查全（均 938–2,001 原子单元格、44.1 独立网页）+ SR / Row F1 / Item F1 三粒度 | 顶尖 Multi-Agent 整表 SR **≤5.1%**；单 Agent Pass@128 仍 **<20%**（Item F1 ~80%） |
| [SpecEngineeringBench](../../../notes/specengineeringbench.md) | 4–15 共存缺陷 + 无 Issue 中性 PRD + 跨文件/缺失校验缺陷 | 单文件 Bug 定位 40.6%–59.1%，**跨文件暴跌至 2.00%–7.84%**，全 Bug 找全仅 **4%–11%** |
| [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) | 自然解耦子集（尼康录 RED Log）+ 同图重编码 + `curve_absent` 缺选项拒答探针 | 11 模型纯画面 **≤0.20**；解耦子集暴跌至 **0.03**；9 模型缺选项拒答率 **≤0.03**（95–100% 盲猜切换）；重编码 Same-Answer Share **0.55–0.89** |
| [FinMathBench](../../../notes/finmathbench.md) | 反向遮蔽变量 + N1→N4 DAG 组合 + 50% 表格与万元尺度变换 | GPT-4o CoT 准确率从 N1 **72.9%** 断崖跌至 N4 **14.0%** |
| [EvoCowork](../../../notes/evocowork.md) | 单模态反馈 → Cross-office 多文件协同（均 5.7 输出文件/题）OOD 迁移考 | ACE 单模态 ID **+4.90** 但 Cross-office 仅 **+0.03**；Expert 切片 5 大前沿模型仅 **3.54–6.06** |
| [ViDoRe V3](../../../notes/vidore-v3.md) | 多页分散 + 混合模态页 + 6 语种跨语言 + 页内视觉边界框溯源 | 1 页→20+ 页 NDCG@10 **76.4→39.0**（-0.024/页）；视觉边界框 F1 前沿模型 **0.065–0.089** vs 人类 **0.602** |
| [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) & [FrontierCowork](../../../notes/frontiercowork.md) | 人工工时 $H_t$ / 市价 $P_t$ 加权；Token/成本帕累托前沿 | 经济加权导致榜首翻转（GLM-5.2 → Qwen3.7-Plus）；FrontierCowork 帕累托前沿 DeepSeek **$0.34** → Astra **$8.58/题** |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当生产期发现某领域任务组合后依然被前沿模型刷破 80%，但冻结 Judge 确认题目清晰合法时，按本卡五条加压轴（确定性干扰重铸、广度零失误、跨文件/多页组合、反先验解耦、经济效率加权）沉淀新的领域参数化加压配方并上调 `weight`。
  - 若某类重铸变换反复导致冻结 Judge 报 `jkb-real-workflow-and-counterfactual-necessity` 扣分（过度人为失真、脱离真实场景）或可解性下降，则收紧该变换强度上限并下调对应子配方优先级。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 当前待重铸母数据集的具体路径、本轮测试的图像退化级别/噪声信噪比超参、当前一批任务的工时与价格换算系数，均只作为短期配置注入当前 `Builder Agent` 运行环境，不污染长期通用 KB。
