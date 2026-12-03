---
object_type: SourceCard
id: src-browsecomp-plus
title: "BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents"
short_name: "BrowseComp-Plus"
year: 2026
authors_or_org: "Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al. (University of Waterloo, CSIRO, UQ, CMU)"
source_type: benchmark
domains:
  - retrieval
  - long-horizon
raw_categories:
  - "12-知识检索-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - solvability
  - rule-based-quality
  - calibration
builder_stages:
  - env-runtime
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 4
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://aclanthology.org/2026.acl-long.1023/"
  code: "https://github.com/texttron/BrowseComp-Plus"
  blog: "https://texttron.github.io/BrowseComp-Plus/"
  dataset: "https://huggingface.co/datasets/Tevatron/browsecomp-plus"
  social: ""
one_liner: "将 OpenAI BrowseComp 锚定到 100,195 篇固定人工核验语料（含证据/答案文档与困难负例），首次将深度搜索 Agent 推理能力与检索器贡献彻底解耦的 Cranfield 式评测基准（ACL 2026）。"
status: active
ingested_at: "2026-12-03"
---

# BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents

> **Agent 速览**：针对实网搜索评测存在的“网页动态漂移 + 检索期数据污染 + 黑盒商业搜索 API 不可控”三大痛点，BrowseComp-Plus 对 OpenAI BrowseComp（1,266 题）执行反向证据挖掘、人工文本跨度（text span）核验与子查询困难负例挖掘，筛选出 **830 道可解多跳深搜题** 与 **100,195 篇固定离线语料**。支持端到端 Agent 评测（Accuracy / Evidence Recall / Search Calls / Calibration Error / Citation Recall）与纯检索器 Cranfield/TREC 评测（Evidence & Gold `qrels`）双轨解耦；证明强检索器（BM25 → Qwen3-Embedding-8B）不仅可将 GPT-5 准确率从 55.90% 推升至 70.12%（Sonnet 4 / Opus 4 准确率翻倍以上），还能同步减少搜索轮次与 API 成本。

## 1. 核心问题与方法设计

传统深度搜索 Agent 基准（如原版 BrowseComp、BrowseComp-ZH、MedBrowseComp）直接调用实时黑盒 Web Search API，导致两个根本性评测失效：
1. **公平性与可复现性缺失（Fairness）**：
   - **语料动态漂移与检索期污染（Search-time Data Contamination）**：网页随时间增删改，且难题答案本身可能被公开索引泄露（论文引用 Han et al., 2025 指出 Humanity's Last Exam 仅在 HuggingFace 上就存在 3% 答案泄露）。
   - **检索算法不透明**：不同厂商 API 的检索排序策略不同且静默更新，端到端分数混淆了“模型推理力”与“搜索引擎质量”。
2. **检索贡献不可归因（Disentanglement）**：在 LLM 能力飙升背景下，社区质疑强检索器是否已边际递减；但在黑盒 Web API 下无法固定 Agent 控制检索器变量，也无法固定检索器公平对比不同 Agent。

**方法定位**：将经典信息检索的 **Cranfield 范式** 扩展至多轮 Agentic Deep Search，把实时互联网替换为**固定、人工核验、含困难负例的 100K 离线文档库**，并以统一函数调用接口（默认返回 `top_k=5`、每篇截断前 512 tokens；消融支持 `get-document` 全文阅读工具）对外提供局部检索环境。

## 2. 评测机制与验证设计（Judge 视角）

BrowseComp-Plus 构建了**端到端 Agent + 纯检索器 + 引用归因 + 置信度校准 + 无检索参数记忆基线**的五维立体评估体系：

1. **端到端短答案准确率（Accuracy）与 Judge 可复现迁移**：
   - 论文主表沿用原版 BrowseComp 协议，采用 **GPT-4.1** 作为 LLM-as-a-Judge（Prompt 见论文 Figure 8），要求先抽取 `extracted_final_answer`、对比 `[correct_answer]` 给出 `reasoning`，再输出二元 `correct`（允许数值微小误差，拒绝任何歧义/不等价）与抽取 `confidence`。
   - **关键工程防漂移改进（Appendix G & `docs/llm_as_judge.md`）**：由于闭源 GPT-4.1 存在版本漂移或下线风险，官方在仓库与榜单中正式切换为开源固定的 **Qwen3-32B** 作为默认 Judge。Table 10 对比了 Substring Match、GPT-4.1 Judge 与 Qwen3-32B Judge：两者排序高度一致，平均分差 **< 1%**（例如 GPT-5 + Qwen3-Embed-8B 在 GPT-4.1 / Qwen3-32B / Substring 下分别为 70.12% / 71.69% / 65.18%），而 LLM Judge 显著优于简单子串匹配处理格式变体。
2. **过程与证据级指标（解耦“蒙对”与“搜到”）**：
   - **Evidence Recall**：Agent 整个多轮交互轨迹检索过的所有文档并集（`retrieved_docids`）对人工标注证据文档（evidence docs）的召回率。
   - **Citation Recall 与 Cited Ratio**：强制 Prompt 输出行内引用 `[docid]`，衡量最终解释中**实际引用**的证据文档比例（Citation Recall）及“已搜到证据中被正确识别并引用”的比例（`Cited Ratio = Citation Recall / Recall`）。
   - **Search Calls 与 API 成本**：记录平均搜索调用次数与实测美元开销（Table 9），捕捉“以更多搜索步数换精度”与“以更强检索器省步数省钱”的本质差异。
   - **Calibration Error（C.E.）**：沿用 HLE 与 BrowseComp 口径，基于模型输出的 0%–100% 置信度计算校准误差。
3. **参数记忆对照（Parametric-Only “None” Retriever）**：
   - 每款 LLM 均加测无检索工具的闭卷基线，量化题目泄露/参数记忆贡献。实验发现绝大多数模型闭卷仅 0.48%–7.47%，唯独 o3（19.52%）与 GPT-5（26.18%）显著偏高，提示原版 BrowseComp 可能已存在训练期污染风险。
4. **纯检索器 TREC 评测与双层相关性标注**：
   - 区分两类标准 `qrels`：`qrel_evidence.txt`（回答问题必需的推理链支撑文档）与 `qrel_gold.txt`（不仅必需，且语义上直接包含最终答案的文档，不局限于精确子串匹配，涵盖计数/改写/日期格式变换），用 `pyserini.eval.trec_eval` 计算 `Recall@{5,100,1000}` 与 `nDCG@10`。
5. **统计显著性与数据防泄漏**：
   - Appendix F 对所有 Agent×Retriever 组合执行两两 **McNemar's test**（$p \le 0.05$）；HuggingFace 公开的查询与文档字段采用混淆（obfuscated）存储，需通过脚本解密防爬虫直接入库预训练。

## 3. 任务/环境与数据构造机制（Builder 视角）

围绕“全链条证据完备性 + 足够干扰难度 + 科研可承受算力规模”三大约束，BrowseComp-Plus 采用**反向证据挖掘 → 人工跨度核验 → 子查询困难负例挖掘 → Oracle 可解性验证**的四阶段构造流水线：

1. **阶段一：答案已知条件下的反向证据挖掘（Reverse-Engineering Evidence Gathering）**：
   - 从 BrowseComp 的 **1,266** 道 QA 出发，同时向带联网搜索的 **OpenAI o3** 提供“问题 + 标准答案”，要求反向输出三列表格：`clue`（题干线索）× `url` × `evidence`（原文依据）。
   - o3 对 124 题失败（格式错或低置信度拒答），剩余 1,142 题使用 Selenium 抓取并用 Trafilatura 解析正文；因模型幻觉 URL 或抓取失败，剔除含任意不可抓取 URL 的 137 题（避免推理链缺环），保留 **1,005** 题进入人工核验。
2. **阶段二：强制 Span 标注的人工可解性核验（Human Verification）**：
   - 招募 14 名 IR 研究组高校学生（含 6 名在读或已毕业 IR 博士），经 1 小时训练集培训 + 40 分钟边界案例教学视频，总计投入 **> 400 人工小时**。
   - 核验强制两条硬约束：(1) 不能只点确认，必须在网页正文中**显式标出支撑每条线索的 text spans**；(2) 判断所有线索与文档集合组合后，人类能否**完整、无外部依赖地**推导出答案，同时标出语义级 `gold_docs`。若 o3 结果不足，标注员需自行联网补搜至少 20 分钟后才能判定放弃。
   - 质控：每人随机抽样 10 题在群内交叉复审，一致率 **> 80%**；若发现系统性错误，要求该标注员返工重标全部历史样本。
   - **清洗掉的典型原题缺陷（Appendix A）**：1,005 题中最终仅 **830** 题通过核验（通过率 82.6%），暴露并剔除了原版 BrowseComp 三类废题：(a) **事实错误/同名混淆**（如把同名但不同人的书作者与演员当成同一人）；(b) **强依赖外部动态工具**（42 题需反复调用 Google Maps 测距，静态网页无法替代 API）；(c) **多解/格式歧义**（13 题如论坛多作者用户名仅收录其一）。
3. **阶段三：子查询拆解式困难负例挖掘（Hard Negative Mining）**：
   - 用 GPT-4o 将每道复杂题拆解为平均约 **7 条独立自包含、去代词的子查询**（Prompt 见 Figure 6），每条子查询调 SerpAPI 拉取最多 100 条 Google 结果，同样经 Selenium + Trafilatura 抓取解析，去重合并构成高迷惑性干扰库。
4. **最终语料统计与设计检验**：
   - 语料总计 **100,195** 篇文档，覆盖 **830** 题；每题平均 **6.1** 篇 evidence docs、**2.9** 篇 gold docs、**76.28** 篇 hard negatives；文档平均长度 **5,179.2 词 / 32,296.2 字符**。
   - **截断覆盖校验**：Figure 3(b) 验证截断前 512 tokens 时，仍有 **86.5%** 的题目在至少一篇 gold doc 中包含答案。
   - **Oracle 可解性验证（Section 5.3）**：将所有正例文档直接喂给非推理模型 **GPT-4.1**，准确率达 **93.49%**；对剩余 6.51% 错题全部人工复核，确认证据完备、错误全源于 GPT-4.1 自身推理失误，从而从实验侧强力背书了语料与题目的闭环可解性。
   - **语料规模鲁棒性检验（Appendix D）**：将 100K 语料与 FineWeb-edu 10BT 合并扩充近 100 倍至 **9,771,311** 篇文档：BM25 因 IDF 估计改善反而略升，稠密检索器因大量未标注文档进入前列分数略降，但检索器与 Agent 的**相对排序结论完全不变**，验证 100K 困难负例子采样语料足以作为高性价比科研代理环境。

## 4. 关键实验结论与局限 / 边界

### 核心实验结论
1. **检索器仍是现代深搜 Agent 的关键瓶颈，且“提准又省钱”**：
   - Table 1 显示，所有测试模型从 BM25 换用 Qwen3-Embed-8B 均大幅跃升：GPT-5 从 55.90% → **70.12%**（搜索次数 23.23 → 21.74，API 成本 $400.36 → $360.71）；o3 从 49.28% → 63.49%（$836.35 → $740.79）；Sonnet 4 从 14.34% → 36.75%；Opus 4 从 15.54% → 36.14%（单次全量跑批成本达 $1,842–$2,044）；开源最强 gpt-oss-120B-high 从 28.67% → **42.89%**（超越 Opus 4），而 Qwen3-32B 与 SearchR1-32B 仅 3.49%/3.86% → 10.36%（平均搜索仅 0.9–1.7 次）。
   - **对比实网参照**：GPT-5 接入 Google Search API 准确率为 59.9%（Figure 1），低于搭配 Qwen3-Embed-8B 的离线语料（70.12%）。
2. **Agent 靠搜索步数与推理深度换效果，检索器/Reranker/阅读工具叠加增益显著**：
   - **推理预算缩放（Table 4）**：`gpt-oss-20B`（配 Qwen3-Embed-8B）从 low → medium → high，准确率从 13.37% → 29.88% → 34.58%，证据召回从 17.37% → 41.31% → 49.29%，搜索次数从 1.87 → 13.64 → 23.87，且校准误差从 36.34% 降至 27.81%。
   - **Reranking 收益（Appendix C, Tables 5–6）**：在 Qwen3-Embed-8B 基础上叠加 Qwen3-8B 对 Top-20 重排，GPT-4.1 端到端准确率从 35.42% 跃升至 **47.11%**，gpt-oss-20B-high 从 34.58% 升至 **40.24%**；纯检索 Top-100 重排下 Qwen3-32B 可将 Evidence Recall@5 提升 +20.5 个百分点。
   - **全文阅读工具（Table 3）**：新增 `get-document` 后，GPT-4.1 准确率从 35.42% → **43.61%**（平均调用 1.85 次读全文），而 Qwen3-32B 仅 10.36% → 11.69%（仅调用 0.27 次），说明弱工具使用能力会制约工具增益。
3. **检索到 ≠ 会引用**：所有模型的 Citation Recall 均明显低于 Search Recall（如 gpt-oss-120B-high 召回 52.63%，但 Cited Ratio 仅 55.73%；Opus 4 召回 50.84% 但 Cited Ratio 达 72.13%）。
4. **生态广泛复用**：被 NVIDIA Nemotron 3.5 发布评测、Databricks KARL 及 HarnessOpt-Bench 复用（HarnessOpt-Bench 在固定模型下测得起始与最佳现成流程分别为 46.2% 与 70.1%）。

### 局限与边界
- **False Negatives（假阴性）不可避免**：无法对 100K 语料穷举标注，可能存在未标注但含有效证据的网页。
- **采集模型偏差（o3 Selection Bias）**：初始线索 URL 由 OpenAI o3 提出，可能隐含偏向该模型易检索的网页分布（尽管经人工修改补搜）。
- **纯文本静态边界**：仅处理 Trafilatura 抽取的静态文本，未覆盖动态交互网页、多模态图表与未解析 PDF；也排除了需实时 API（如地图测距）的任务。
- **短答案评测局限**：虽引入引用召回，仍以短答案核验为主，尚未解决开放式长报告的综合评判问题。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **固定开源 Judge 替代闭源漂移 Judge（`rule-based-quality` / `calibration`）**：评测流水线绝不能长期强绑定易静默更新/下线的闭源 API Judge；应像 BrowseComp-Plus 那样做闭源 vs 固定权重开源 Judge（GPT-4.1 vs Qwen3-32B）的一致性对标（误差 < 1%），并将确定性开源权重锁为官方评分器。
- **双轨解耦 + 闭卷基线审计（`solvability` / `rule-based-quality`）**：对检索/工具类 Benchmark，Judge 审计必须要求：(1) 报告无工具闭卷基线以排查参数记忆与泄露污染；(2) 将“外部环境/检索器质量”与“Agent 决策能力”解耦；(3) 除最终答案外引入过程证据召回与引用忠实度（Cited Ratio），防止 Agent 蒙对答案却无真实证据支撑。
- **Oracle 上界校验作为题目可解性硬门槛（`solvability`）**：将所有标注正例文档直接输入非推理基线模型（如 GPT-4.1）测得 93.49% 并对剩余 6.51% 人工全量复核——这是验证“静态环境内证据是否真正自洽完备、无断链”的黄金验收协议。
- **强制 Span 标注与原题排雷清单（`solvability`）**：审核员不能仅勾选“有效”，必须标出支撑每个子条件的精确原文 Span；明确排查“实体同名混淆”“隐性依赖实时动态 API（如地图）”“多有效答案未收全”三类高发脏题。

### 对 Builder KB 的可迁移资产
- **已知答案反向证据构建 + 子查询困难负例合成（`env-runtime` / `ground-truth`）**：从已有难题构建可控离线沙箱语料时，可采用“强搜索模型持答案反向拆 Clue 挖正例 URL + 人工 Span 验收补搜 + LLM 去代词子查询拆解抓 SerpAPI 困难负例”的配方，用 ~100K 语料即可复现千万级语料的区分度与排序结论。
- **双层真值标注（`evidence_docs` vs `gold_docs`）与语义答案归属（`ground-truth`）**：区分“推理链支撑文档”与“语义含最终答案文档”，且明确拒绝机械子串匹配（如计数/格式改写仍算 gold），同时支持端到端 Agent 与纯检索模块评测。
- **环境参数截断覆盖度审计与多工具阶梯配置（`env-runtime` / `difficulty-scaling`）**：设定工具返回长度（如 top-5 × 512 tokens）时需先统计答案覆盖率曲线（86.5%），并留出扩展工具接口（`get-document` / browsing tools）及轨迹公开机制降低社区复现成本（单次前沿模型跑批达 $400–$2,044）。
- **字段混淆发布防预训练污染（`probe-filtering`）**：公开静态数据集时对查询与文档正文做轻量加密/混淆，配套一键解密评测脚本，防范网页爬虫直接吞入下游模型预训练语料。

### 对 Auto-Research 闭环的启示
- **环境解耦是 Agent 自动化优化的前提**：BrowseComp-Plus 为 `HarnessOpt-Bench`、检索器-Agent 联合优化（RL / 联邦检索编排）提供了确定性、低成本的本地反馈闭环（避免每次迭代花费巨额 Web Search API 与引入不可复现的环境噪声），印证了 Auto-Research 闭环必须先“冻结并本地化环境”才能可靠驱动棘轮进化。

## 6. 原始资料与溯源
- 原始调研汇总条目：[12-知识检索-Benchmark.md](../../Benchmark-Collection/12-知识检索-Benchmark.md)（序号 1，BrowseComp-Plus）
- 正式论文（ACL 2026 Long Papers）：<https://aclanthology.org/2026.acl-long.1023/>（预印本：`arXiv:2508.06600`）
- 官方代码与评测规范：<https://github.com/texttron/BrowseComp-Plus>（含 `docs/llm_as_judge.md`）
- 项目主页与数据集：<https://texttron.github.io/BrowseComp-Plus/> · <https://huggingface.co/datasets/Tevatron/browsecomp-plus>
