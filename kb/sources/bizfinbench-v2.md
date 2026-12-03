---
object_type: SourceCard
id: src-bizfinbench-v2
title: "BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation"
short_name: "BizFinBench.v2"
year: 2026
authors_or_org: "HiThink Research (同花顺) & Shanghai University of Finance and Economics"
source_type: benchmark
domains:
  - finance
raw_categories:
  - "01-财务-Benchmark"
kb_target:
  - judge
  - builder
judge_dimensions:
  - question
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
relevance_scores:
  judge: 4
  builder: 4
  autoresearch: 2
verification_paradigm: deterministic-code
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2601.06401"
  code: "https://github.com/HiThink-Research/BizFinBench.v2"
  blog: "https://hithink-research.github.io/BizFinBench.v2/"
  dataset: "https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2"
  social: ""
one_liner: "同花顺与上财构建的中美股市双语真实用户金融评测集（28,860 题，8 离线 + 2 在线任务），全规则可验证判分并引入含滑点/手续费的实时模拟交易系统，GPT-5 零样本仅 61.5%（人类专家 84.8%）。"
status: active
ingested_at: "2026-12-03"
---

# BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation

> **Agent 速览**：ICML 2026 录用工作。针对现有金融基准脱离真实业务、仅测静态离线题的两大痛点，基于中美股票真实平台用户查询构建 4 大场景、8 离线 + 2 在线共 **28,860 题**的双轨评测；离线任务与股价预测采用**纯规则确定性判分（无 Judge Model）**，资产配置采用含动态滑点/价差/手续费的实时市场模拟盘。核心发现：零样本最强模型 GPT-5 仅 61.5%（远低于金融专家 84.8% 的业务线），领域微调金融大模型反而落后同尺寸通用模型，且 CoT 在真实长上下文业务中普遍引发退化（如 Claude-Sonnet-4 从 39.5% 跌至 13.7%）。

## 1. 核心问题与方法设计

现有金融基准（如 FinEval、CFLUE、FinQA、FinBen、FinanceReasoning）存在双重失真：（1）依赖人工改写或合成数据，缺乏真实业务中的噪声扰动、长上下文与复杂逻辑；（2）全为静态离线问答，无法评测实时行情决策与在线风控能力。

BizFinBench.v2 提出**“核心业务能力（离线）+ 在线表现（实时市场）”双轨评估框架**，覆盖中国 A 股与美国股市两类真实用户（个人新手/短线/高净值投资者及银行/券商机构），将高频查询聚类抽象为 **4 大业务场景、10 项任务**：

| 业务场景 | 任务名称 | 缩写 | 模式 | 题量 | 平均输入 Token | 市场/任务特征 |
| :--- | :--- | :---: | :---: | ---: | ---: | :--- |
| **Business Information Provenance (BIP)** | Anomaly Information Tracing | AIT | 离线 | 3,963 | 8,679 | 从多源异构资讯定位股价异动根因（正/逆向检索） |
| | Financial Multi-turn Perception | FMP | 离线 | 4,497 | 10,361 | 连续多轮交互中的历史记忆与语义对齐匹配 |
| | Financial Data Description | FDD | 离线 | 3,803 | 3,577 | 核查数据描述列表与原始数据表的真伪/错误项 |
| **Financial Logic Reasoning (FLR)** | Financial Quantitative Computation | FQC | 离线 | 2,000 | 1,984 | 含无关干扰公式/数据（部分无解），高精度多步计算 |
| | Event Logic Reasoning | ELR | 离线 | 3,944 | 437 | 4–8 个宏观/微观金融事件的时序与因果链排序 |
| | Counterfactual Inference | CI | 离线 | 604 | 2,267 | 基于政策/行业反事实假设进行专家级逻辑推演与计算 |
| **Stakeholder Feature Perception (SFP)** | User Sentiment Analysis | SA | 离线 | 4,000 | 3,326 | 结合用户画像/持仓/交易与大盘新闻量化用户情绪分 |
| | Financial Report Analysis | FRA | 离线 | 2,000 | 19,681 | 对比 2–5 家完整财报（技术/基本面/新闻）做行业排名（仅中文市场） |
| **Real-time Market Discernment (RMD)** | Stock Price Prediction | SPP | 在线（截断评测） | 4,049 | 5,510 | 100 只中美热门股（2025.11.05–12.24），用前 1 月多维数据预测当日收盘价 |
| | Portfolio Asset Allocation | PAA | 在线模拟交易 | 无限（按频次） | — | 2025.11.19–2026.03.30 交易日每小时决策一次，初始资金 $10,000 |

## 2. 评测机制与验证设计（Judge 视角）

- **全规则可验证判分（No Judge Model）**：论文与官方仓库 `benchmark_code/BizFinBench.v2/eval_*.py` 均明确拒绝动态 LLM-as-a-Judge，确保 100% 可复现与高吞吐（并已集成至同花顺 `GAGE` 评测框架）。
- **结构化抽取与容差匹配机制**（实证自官方源码 `eval_*.py`）：
  - **索引/列表/排序类任务（AIT / FMP / FDD / ELR / FRA）**：先用正则剥离推理模型的 `</think>` 思维链标签，再通过 `JsonPaser.extract_json_from_text` 解析指定 JSON 键名（兼容中英文键名如 `相关新闻序号` / `相关内容序号` / `Relevant Content Numbers` / `排序结果` / `answer`），或从末尾匹配最后一个 `\boxed{...}`（如 FRA 排名），去除空格/逗号后做精确集合或序列比对。
  - **数值区间容差任务（SA / SPP）**：按真实业务容差要求模型输出预测值/预测区间，检验区间是否覆盖真值——**SA 业务容差 10%**，**SPP 业务容差 1%**；代码端从输出末尾 8,000 字符倒序匹配最后一个 `answer_boxed{...}`（兼容单/双花括号）并清洗千分位与货币符号。
  - **高精度计算（FQC）**：需识别给定公式/数据中的干扰项乃至判定“无法回答”，对有效数值做正则提取与数值校验。
- **在线交易绩效验证（PAA）**：脱离静态准确率的单点评分，直接以金融实战指标评价——**总收益率（TR）**、**盈亏比（Profit Factor, PF）**、**夏普比率（Sharpe Ratio, SR）**、**最大回撤（Max Drawdown, MD）**与**期末总资产（TA）**，并引入 **SPY** 与 6 种传统量化策略（`MA5-MA20`、`EW_week/month/quarter`、`M_Top5/Top10`）作为对照基线。
- **人类专家基准线（Practical Business Requirement）**：邀请 2 名未参与建库的金融专家同题盲测，确立 **84.8%** 综合准确率为业务可用底线（FQC/CI 达 100%，SA 为 57.9%，SPP 为 32.3%）。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **真实平台数据三级质量漏斗（离线任务）**：
  1. **平台多维聚类与脱敏**：从真实中美金融业务平台海量用户查询聚类分桶，自动脱敏 PII 与企业敏感信息，执行金融合规初筛。
  2. **一线业务专家逐条精筛**：10 名具备 5 年以上一线经验的业务人员逐条剔除无效问答、重复样本与异常表达，同时**刻意保留真实业务扰动**（错别字、错误输入、无关上下文干扰）。
  3. **资深专家三组交叉验证**：6 名拥有 10 年以上经验的金融研究院专家分三组交叉复核答案正确性与业务一致性。
- **可控难度梯度与负向设题设计**：
  - **正/逆向双题型**：AIT、FMP、FDD 均设置“定位正确相关项”与“识别错误/无关项”两类镜像题型。
  - **干扰与不可解注入**：FQC 在上下文中混入无关公式与无关财报数字，且部分题目设定为**无解（unanswerable）**，迫使模型检验条件完备性而非盲目套公式。
  - **组合规模阶梯**：ELR 按事件数设 4/5/6/7/8 阶难度，FRA 按待比较完整财报数设 2/3/4/5 家（平均输入高达 19,681 Token）。
- **高保真在线交易仿真环境（PAA）**：
  - 接入真实行情接口与系统提示，强制模型在交易日每小时做出“买入/卖出/观望”完整决策闭环；
  - 在交易撮合层显式建模市场微观结构摩擦（Appendix E）：波动率（Volatility）、流动性（Liquidity）、动态买卖价差（Bid-Ask Spread）、动态滑点（Dynamic Slippage）、成交率（Fill Rate）、买卖执行价与佣金手续费（Transaction Fee），避免回测/模拟盘“零成本理想成交”导致的收益虚高。

## 4. 关键实验结论与局限 / 边界

- **21 个模型零样本评测（Table 2，含 6 闭源 + 11 开源通用 + 4 金融垂类）**：
  - **闭源领先但远未达业务门槛**：`GPT-5` 居首仅 **61.5%**，`Gemini-3` **61.3%**，`Doubao-Seed-1.6` **59.4%**，均距金融专家 **84.8%** 存在超 23 个百分点鸿沟；开源通用最强为 `Qwen3-235B-A22B-Thinking-2507`（**53.3%**），次之为 `DeepSeek-R1`（41.5%）与 `Qwen3-32B`（41.3%）。
  - **垂类金融模型反被通用模型反超**：最强金融模型 `Dianjin-R1 (32B)` 仅 **35.7%**，低于同参数量 `Qwen3-32B` 5.6 个百分点（`FinX1-70B` 27.9%、`Fino1-14B` 21.8%、`Fin-R1-7B` 11.5%），根因在于其训练数据过度集中于开源静态题与窄口客服 QA，缺乏高波动、长上下文业务泛化力。
  - **高难瓶颈任务**：SA（最高 DeepSeek-R1 23.9%，专家 57.9%）与 SPP（最高 Qwen3-235B 36.9%，专家 32.3%）得分极低。
- **CoT 反而导致普遍退化（Table 3）**：多数模型在 CoT 设置下掉点明显（`GPT-5` 61.5%→54.6%、`Gemini-3` 61.3%→56.5%、`Claude-Sonnet-4` 39.5%→13.7%），唯独 `DeepSeek-R1` 逆势大涨（41.5%→50.4%）。专家基于每模型 500 条错误样本归纳出 **5 类业务失效模式**：金融语义偏差（FSD）、长程业务逻辑断裂、多维综合分析偏差（MIAD）、高精度计算失真（HCD）、金融时序逻辑紊乱；CoT 延长推理链后导致主错误类型从 MIAD/HCD 漂移为 FSD 与内容捏造。
- **在线 PAA 模拟交易（Table 4，2025.11.19–2026.03.30）**：`DeepSeek-R1` 获 **+47.34%** 总收益（PF 1.80, SR 1.25），但最大回撤高达 **-53%**，暴露收益与风控失衡；其余 5 个商业模型（`Claude-Sonnet-4` -2.11%、`Qwen3-Max` -3.79%、`Gemini-3` -6.61%、`Grok-4` -10.15%、`GPT-5` -13.80%）全部跑输 SPY 与全部 6 种传统量化基线（如 `M_Top5` +101.71%、`EW_quarter` +32.98% / MD -9.20%）。（注：GitHub README 早期新闻稿记录的 DeepSeek-R1 `13.46% / -8% MD` 为 v1 较短窗口数据，应以 arXiv v2 Table 4 长周期为准。）
- **局限与边界**：
  1. **多业务覆盖 ≠ 端到端完整工作流**：除 PAA 外，离线 8 项任务仍为单步问答或单次结构化输出，未测试跨工具调用与多文件交付物产出。
  2. **离线质检标准未公开**：论文明确声明因金融业务隐私保护，离线三级评审的具体 rubric 与量化门槛不可公开，仅开源在线配置与提示词。
  3. **规则抽取对格式脆弱**：部分模型（如附录 D.1 中的 Grok-4）推理计算正确却因输出格式遵循出错被规则判零；数据许可为 CC BY-NC 4.0（限研究用途），FRA 仅覆盖中文市场。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **`question`（$s^{(1)}$ 真实性校验）**：提供“从真实业务日志聚类→保真保留拼写/噪声扰动→对齐专家实测及格线（84.8%）”的业务真实性标尺，可用于识别脱离生产场景、易被垂类微调刷分的“玩具题”。
- **`rule-based-quality`（$s^{(4)}$ 确定性判分与容差设计）**：
  - 展示大规模基准“去 LLM-Judge 化”的工程模式：通过明确输出协议（JSON 键名 / `\boxed{}` / `answer_boxed{}`）+ 业务定义容差区间（1% / 10%）实现 100% 确定性判分。
  - 同时提供**反向审计警示**：正则/JSON 抽取必须处理思维链标签（`</think>`）、倒序末位抽取与中英双语键名映射，否则会把“格式违背”误判为“能力失效”（需区分格式解析失败与推理错误）。
- **错误归因维度参考**：其专家归纳的 5 类错误（FSD/长程断裂/MIAD/HCD/时序紊乱）及 CoT 退化现象，提示 Judge KB 审查题目时须核查长上下文干扰是否诱发歧义或格式漂移。

### 对 Builder KB 的可迁移资产
- **`task-framing`（需求聚类与双轨建模）**：在金融/实时决策类场景，采用“静态离线核验能力 + 动态在线市场交互”双轨架构，并按实体数量（如 4–8 事件、2–5 份财报）参数化难度阶梯。
- **`ground-truth`（干扰与不可解设题法）**：在计算/溯源类题目中刻意注入**无关公式、无关噪声数据及部分无解样本**，有效防止模型通过盲目套模板或猜数字拿分，提升区分度。
- **`env-runtime`（微观结构摩擦仿真）**：构造交易/经济决策类环境时，必须内置价差、动态滑点、成交率与手续费模型，避免理想化零摩擦沙箱导致策略评测失真。

### 对 Auto-Research 闭环的启示
- **在线无上限评测抗污染范式**：通过绑定实时时间窗（如 SPP 截断日期、PAA 持续实盘推进）生成理论上界无限的新鲜测试样本，为 AutoBench 解决静态基准过拟合与数据污染提供了天然的时间推进机制。

## 6. 原始资料与溯源

- 原始收集表：[01-财务-Benchmark.md](../../Benchmark-Collection/01-财务-Benchmark.md)（序号 1）
- 论文（ICML 2026 / arXiv v2）：https://arxiv.org/abs/2601.06401
- 代码与规则评测脚本：https://github.com/HiThink-Research/BizFinBench.v2
- 项目主页：https://hithink-research.github.io/BizFinBench.v2/
- Hugging Face 数据集：https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2
