---
object_type: ReadingNote
kb_type: judge
id: jnote-vidore-v3
source_id: src-vidore-v3
title: 'ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios'
short_name: ViDoRe V3
year: 2026
authors_or_org: António Loison, Quentin Macé, Antoine Edy, Manuel Faysse, Gautier Viaud et al. (Illuin Technology, NVIDIA, CentraleSupélec Paris-Saclay)
source_type: benchmark
domains:
- retrieval
- multimodal
- finance
raw_categories:
- 12-知识检索-Benchmark
relevance: 5
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: https://aclanthology.org/2026.acl-long.755/
  code: https://github.com/illuin-tech/vidore-benchmark
  blog: https://huggingface.co/blog/QuentinJG/introducing-vidore-v3
  dataset: https://huggingface.co/collections/vidore/vidore-benchmark-v3
  social: ''
one_liner: Illuin 与 NVIDIA 投入 12,000 人工小时打造的 10 域企业级多模态跨语言 RAG 基准（26,000 页、3,099 题 × 6 语种、8 公开 + 2 私有盲测），首创盲上下文出题、高召回 VLM 预筛+人工分级相关性/自由边界框定位/答案融合，贯通检索、生成与视觉溯源全链路（ACL 2026）。
status: active
ingested_at: '2026-12-03'
primary_dimension: question
judge_dimensions:
- question
- rubric
- solvability
- calibration
---

# ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios

> **论文总览**：针对现有视觉文档理解（DocVQA）仅限单页、纯视觉检索基准（ViDoRe V1/V2、Jina-VDR）不测生成与溯源的割裂局面，Illuin Technology 与 NVIDIA 联合发布 **ViDoRe V3**（ACL 2026 Long Papers），投入 **12,000 人工小时**（76 名领域专家 + 13 名资深质控）和 **3,000 H100 GPU 小时**，构建涵盖 **10 个专业文档语料库（8 公开 + 2 私有防过拟合盲测集）**、**26,000 页 PDF/图像/转录文本**、**3,099 条人工核验查询（均翻译至英/法/西/德/意/葡 6 种语言）**的全链路多模态 RAG 基准。创新采用“仅看摘要的盲上下文出题”消除简单抽取偏置，构建 **7 类查询 × 3 类句式**双正交体系，并提供页面三分级相关性、**页内像素级自由边界框（Bounding Box）+ 模态标签**及多标注融合金标准答案。评测揭示：同参数量下视觉多向量（Late-interaction）检索器优于文本检索器，但文本 Reranker（`zerank-2` +13.2 NDCG@10）远超现有视觉 Reranker（`jina-reranker-m0` +0.2）；用 6 模型闭卷面板筛出 **Hard 子集**后，图像/混合上下文显著提升最终答题率；而在**视觉溯源边界框定位**上，前沿 VLM（Qwen3-VL 0.089、Gemini 3 Pro 0.065）与人类一致率上限（F1 = 0.602）存在断崖式代差。

## 1. 论文 / 工作总览

企业级文档 RAG 场景同时面临三重学术基准长期回避的真实复杂性：
1. **视觉富文档与跨模态信息耦合**：大量关键事实嵌入复杂表格、统计图表、信息图与工程图纸（如美军空军维护手册、金融 10-K 年报、FDA 监管幻灯片），纯 OCR/文本管线极易丢失版面与视觉语义。
2. **多页非抽取式复杂信息需求**：真实用户提问不仅有疑问句，还有关键词片段、任务指令，且广泛涉及开放式综合、跨实体对比、多跳推理、数值计算与全量枚举，需跨越数页乃至数十页汇集证据。
3. **可信赖的细粒度视觉溯源（Visual Grounding）**：生产级 RAG 必须把答案精确回溯到源页面内的具体区域（Bounding Box），而非仅给出模糊的文档/页码级引用。

**核心定位**：打造管线无关（pipeline-agnostic）、商用许可的端到端多模态 RAG 统一测试床，同时开放每份文档的 **PDF、页面图像与文本转录**三种形态，并配套 `vidore-benchmark` 评测框架（支持任意多阶段/混合/OCR 复杂管线图提交与 MTEB 独立榜单评测）。

### 关键实验结论与局限

### 核心实验结论（Tables 1–4, Figures 5–7, 15）
1. **视觉多向量检索胜过纯文本，但文本重排器形成“反杀”（Tables 1–2）**：
   - 首阶段检索（10 域宏平均 NDCG@10）：视觉多向量模型 **ColEmbed-3B-v2 达 59.8**（3B 参数），显著超越 8B 文本单向量最强 **Qwen3-Embedding-8B（51.0）** 及纯文本 BM25S（20.3）；同架构下视觉版 Jina-v4（57.6）高于文本版 Jina-v4（50.4）。
   - **但叠加 Reranker 出现剧烈模态分化（Table 2）**：文本管线 `Jina-v4_textual + zerank-2` 暴涨 **+13.2**（50.4 → **63.6**），反超所有纯视觉管线成为全局第一；而视觉重排器 `Jina-v4_visual + jina-reranker-m0` 均值仅微增 **+0.2**（57.6 → 57.8），甚至在 4 个数据集上倒退（如法语金融跌 -6.3）。
2. **细粒度失败诊断：复杂度、视觉混合模态、多页聚合与跨语言（Figures 5–7, Tables 12–13）**：
   - **题型难度阶梯**：ColEmbed-3B-v2 在 Boolean（70.3）/ Numerical（65.8）上最高，在 Multi-hop（53.9）与 Open-ended（48.1）上最低；句式上 Question（61.7）> Keyword（60.1）> Instruction（57.1）。
   - **模态难度阶梯**：Text（59.3）> Chart（56.3）> Infographic（55.2）> Table（53.9）> Image（49.3）> **Mixed 多模态混合页（45.1，最低）**；加性回归残差分析（Figure 14）证明“题型难度”与“模态难度”近似独立叠加，无强交互混淆。
   - **多页分散衰减**：随相关页数从 1 页增至 20+ 页，NDCG@10 从 **76.4 断崖跌至 39.0**；按题型分层的线性回归斜率普遍约 $-0.024/\text{页}$（Table 13），证明跨页分散证据聚合仍是独立瓶颈。
   - **跨语言折损**：跨语言查询比同语言查询低 2–3 个百分点。
3. **端到端生成：图像上下文增益显著、混合检索最优、Hard 题仍存 10 分检索空间（Table 3）**：
   - 固定 Gemini 3 Pro 生成器在 **Hard 子集**上：图像上下文稳定优于文本上下文（Oracle 图像 **64.7%** vs 文本 62.3%，+2.4pp；ColEmbed-3B-v2 图像 **54.5%** vs 文本 51.7%，+2.8pp）；
   - **混合管线**（`Jina-v4_text + zerank-2` Top-5 文本 + `ColEmbed-3B-v2` Top-5 图像）在 Hard 子集拿到非 Oracle 最高分 **54.7%**（vs 最强纯文本 52.1%、最强纯视觉 54.5%），但距图像 Oracle（64.7%）仍有 **10 个百分点**检索 headroom；同时即使在 Oracle 上下文下，Hard 题仍比 Easy 题低 10+ 分，且 GPT-5.2 在 Easy 占优（78.1% vs Gemini 3 Pro 74.1%）而在 Hard 略输（54.1% vs 54.5%），凸显**Easy/Hard 分层防止参数记忆扭曲排名**的极端重要性。
4. **视觉边界框溯源能力严重欠缺（Section 4.3, Tables 4 & 21）**：
   - 全集上，人类标注员一致率上限为 **F1 = 0.602**，而 **Qwen3-VL-30B-A3B 仅 0.089、Gemini 3 Pro 仅 0.065**；即便限定在人类高一致子集（IoU $\ge 0.7$），两模型 F1 也仅 0.311 与 0.208。
   - 页面级对齐（Table 4）揭示 **Recall 是首要瓶颈**：26%–27% 人类标了框的页面被模型完全漏标；定性分析（Appendix J）进一步发现 Gemini 3 Pro 频繁出现“页码偏移 1 页（off-by-one）”且画框过紧，而 Qwen3-VL 倾向画大段落框更接近人类粒度。

### 局限与边界
- **语种与文字系统局限**：源文档仅限英文（7 域）与法文（3 域），6 种查询语言均为高资源西欧拉丁语系，未覆盖中文、日文、阿拉伯文等非拉丁脚本。
- **文档形态偏差**：全部为公开许可的长篇规范 PDF（年报、教材、政府报告、技术手册），未覆盖企业私域中大量短文本、高噪文档（邮件、工单、手写扫描件）。
- **标注主观性与高昂构建成本**：开放式推理与自由边界框天然含主观粒度差异（人类两两 IoU 仅 0.50），且复刻全套流程需 12,000 人工小时 + 3,000 H100 小时（~200 kg $\text{CO}_2\text{e}$），门槛极高。

## 2. 评测与验证机制

ViDoRe V3 将端到端 RAG 拆解为**检索（Retrieval）、答案生成（Generation）、视觉溯源定位（Visual Grounding）**三大独立又联动的评测平面，并配备了极扎实的可靠性与防记忆审计机制：

1. **平面一：跨语言与多阶段页面检索评测**：
   - 主指标为 **NDCG@10**（采用 MTEB 惯例，跨 10 数据集宏平均；利用三级人工相关性 `0=Not Relevant / 1=Critically Relevant / 2=Fully Relevant`）；
   - 对“视觉 Top-5 ∪ 文本 Top-5 去重集合”的混合检索（因集合并集无单一严格排序），改用无序集合指标 **F1@10**（Table 11）；
   - 同时支持**单模型 MTEB 评测**与 **`vidore-benchmark` 复杂端到端管线评测**（要求提交管线模块 DAG 描述 `description.json`、硬件信息与索引/检索延迟，衡量精度-时延权衡）。
2. **平面二：最终答案生成评测 + 闭卷难易分层（Easy/Hard Stratification）**：
   - **防参数记忆污染的 6-LLM 闭卷分层探针（Section 4.2 & Appendix I, Table 22）**：直接将全部公开集查询在**无任何文档上下文**下交给跨家族 6 模型面板（GPT-5-nano、GPT-5-mini、GPT-5、Qwen3-VL-30B-A3B、Gemini 2.5 Flash、Gemini 2.5 Pro）作答；**只要有任意 1 款模型闭卷答对，即划为 `Easy`（占总集 48.6%，如 CS 86.5%、Physics 86.4%）；全部答错才划为 `Hard`（如 Finance-FR 70.0%、Finance-EN 68.3%、Energy 67.5% 均为 Hard）**。这使评测能严格分离“纯参数记忆”与“真实 RAG 检索+阅读增益”。
   - **LLM-as-a-Judge 稳定性双重压测（Appendix I）**：采用 **GPT-5.2（medium reasoning effort）** 对照金标准答案输出三档判别（`Correct` / `Partially Correct` / `Incorrect`，Prompt 见 Figure 24，Pass@1 口径统计正确率）。
     - **Judge 内在方差压测**：在固定 Gemini 3 Pro 输出上独立重复评测 5 次，得分均值 72.09%、标准差仅 **$\sigma = 0.22\%$**，内部一致性 **Krippendorff's $\alpha = 0.91$**；
     - **端到端生成+评判联合压测**：在英法最难两域（Industrial Maintenance 与 Finance-FR）全链路重跑 5 次，得分均值 65.74%、**$\sigma = 0.94\%$**、**$\alpha = 0.80$**，证实评测信号显著高于采样噪声。
3. **平面三：页内视觉边界框溯源（Visual Grounding, Section 4.3 & Appendix H）**：
   - 给定候选页面图像，要求 VLM 在回答文本中以内联 XML 标签 `<bboxes image="N">[[x_min, y_min, x_max, y_max], ...]</bboxes>` 标出证据区域（每页最多 5 框，相邻逻辑单元合并）。
   - **区域合并 + 多标注员最佳匹配（Zone-based Best-Match F1）**：先将每名标注员在同一页的所有框合并为单一像素区域（zone），计算预测区域与每位标注员区域的像素级 **IoU 与 F1（Dice 系数）**，取与 1–3 名标注员中的**最高 F1**——尊重证据框粒度存在多种合理切分的客观主观性，并以人类标注员两两一致率（平均 **IoU = 0.497, F1 = 0.602**）作为明确的人类上限参照；同时在**高一致子集（两两平均 IoU $\ge 0.7$）**上复核，排除标注主观性干扰。
4. **倾斜分布下的一致率指标防陷阱（Appendix D, Table 7）**：
   - 因候选页先经 VLM 预筛，导致送审页面中正例高度倾斜，传统机会校正指标 Krippendorff's $\alpha$ 会因“期望随机一致率虚高”而出现悖论性偏低（$\alpha = 0.469$）；论文明确同时报告对患病率偏斜稳健的 **Gwet's AC2 = 0.760**，并展示逐数据集细分表（仅 Physics 偏低为 0.334，其余 9 域在 0.714–0.809 之间）。

## 3. 对评价数据集（Judge）的可借鉴经验

- **多模型闭卷面板做 Easy/Hard 分层防参数记忆扭曲（`solvability` / `calibration`）**：针对 RAG 或工具检索类基准，用跨家族 6 模型零上下文探针自动切分“闭卷可答（Easy）”与“闭卷全灭（Hard）”——论文实证若不做此切分，GPT-5.2 会凭参数记忆在 Easy 题拉高总分而掩盖其在真实 Hard RAG 题上的劣势。
- **两级方差压测认证 Judge 稳定性（`calibration`）**：不仅在固定输出上跑 5 次算 Judge 内在 $\sigma$ 与 Krippendorff's $\alpha$（$\sigma=0.22\%, \alpha=0.91$），还在最难子集上跑 5 次全链路生成+评判算端到端信噪比（$\sigma=0.94\%, \alpha=0.80$）。
- **偏斜样本池必报 Gwet's AC2 而非只报 Krippendorff's $\alpha$（`calibration`）**：当人工质检对象经过模型高召回预筛形成严重类别偏斜时，传统 chance-corrected 指标会悖论性坍缩，Judge KB 应显式规定在预筛质检场景联合报告 `Gwet's AC2`。
- **主观定位任务的“人类上限参照 + 多标注员 Best-Match + 高一致子集复核”（`rubric`）**：对边界框/证据段高亮等存在合理粒度分歧的评测，不应强求唯一金框，而应取与多标注员的 Best-Match F1、同时标明人类标注员间一致率作上限，并在高一致子集（IoU $\ge 0.7$）验证差距并非标注噪声所致。

### 对闭环与校准的延伸启示

- **跨模态 RAG 管线搜索空间的明确高收益盲区**：ViDoRe V3 清晰标出了三大亟待突破的科研靶点：(1) **多语言视觉 Reranker**（当前 `+0.2` 远落后于文本重排 `+13.2`）；(2) **跨页分散证据检索**（每多 1 页 NDCG@10 稳降 ~0.024）；(3) **端到端页内视觉边界框溯源**（模型 0.089 vs 人类 0.602）。在 Auto-Research 面向多模态检索系统的自动结构演化中，这三点提供了明确的假设生成与棘轮验收方向。

## 4. 原始资料与溯源

- 原始调研汇总条目：[12-知识检索-Benchmark.md](../../Material-Collection/12-知识检索-Benchmark.md)（序号 5，ViDoRe V3）
- 正式论文（ACL 2026 Long Papers）：<https://aclanthology.org/2026.acl-long.755/>
- 发布博客与 MTEB 榜单：<https://huggingface.co/blog/QuentinJG/introducing-vidore-v3> · <https://leaderboard.mteb.org/benchmark/ViDoRe%28v3%29>
- 数据合集与评测仓库：<https://huggingface.co/collections/vidore/vidore-benchmark-v3> · <https://github.com/illuin-tech/vidore-benchmark>
