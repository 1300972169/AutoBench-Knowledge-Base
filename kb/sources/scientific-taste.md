---
object_type: SourceCard
id: src-scientific-taste
title: "AI Can Learn Scientific Taste"
short_name: "Scientific Taste (RLCF)"
year: 2026
authors_or_org: "Shanghai Innovation Institute, OpenMOSS Team & Fudan University (Jingqi Tong, Mingzhe Li, Hangcheng Li, Xinchi Chen, Jun Zhao, Xipeng Qiu et al.)"
source_type: auto-research
domains:
  - auto-research
  - general
raw_categories:
  - "20-AutoResearch-相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - calibration
builder_stages:
  - task-framing
relevance_scores:
  judge: 5
  builder: 3
  autoresearch: 5
verification_paradigm: preference-evolution
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2603.14473"
  code: "https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste"
  blog: "https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/"
  dataset: "https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste"
  social: ""
one_liner: "提出基于社区反馈的强化学习范式 RLCF，用 72 万对同领域同期论文引用偏序训练 Scientific Judge（30B 达 82.7% 超越 GPT-5.4 Thinking 并跨时间/跨学科/跨指标泛化），再以锦标赛对比式 GRPO 训练 Scientific Thinker 提升开放式研究立意。"
status: active
ingested_at: "2026-12-03"
---

# AI Can Learn Scientific Taste

> **Agent 速览**：Auto-Research **“品味（Taste）可学习性”**的奠基实证工作。将难以定义绝对分值的开放域研究价值（Scientific Taste）形式化为 **判断力（`JudgeCap`）+ 立意力（`ThinkerCap`）**，通过 **RLCF（Reinforcement Learning from Community Feedback）** 利用大规模自然涌现的社区长期反馈（同领域同期引用偏序）训练生成式裁判 **Scientific Judge**，再用 **Comparison-Based GRPO（组内循环赛胜率奖励）** 对齐开放式生成器 **Scientific Thinker**。对 AutoBench 如何把“人类/社区偏序品味”蒸馏成可泛化 Judge 与选题方向排序器具有直接方法论价值。

## 1. 元信息与原始来源

- **原始收录位置**：[`Benchmark-Collection/20-AutoResearch-相关工作.md`](../../Benchmark-Collection/20-AutoResearch-相关工作.md)（序号 1）
- **作者与机构**：Jingqi Tong, Mingzhe Li, Hangcheng Li, Yongzhuo Yang, Yurong Mou, Xinchi Chen, Jun Zhao, Ning Ding, Xuanjing Huang, Yu-Gang Jiang, Xipeng Qiu 等（上海创智学院、OpenMOSS Team、复旦大学、清华大学、中南大学）
- **核心链接**：[arXiv 2603.14473](https://arxiv.org/abs/2603.14473)（v1 2026-03-15，v3 2026-08-19） · [GitHub 仓库](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste)（Apache-2.0） · [Hugging Face 合集](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste) · [项目页](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [在线 Demo](https://paperank.open-moss.com/)
- **证据核验范围（`verified-primary`）**：已直接精读 arXiv `2603.14473v3` 全文（含正文与 Appendix A–F）及官方 GitHub README。

## 2. 核心问题、形式化定义与系统架构

### 2.1 科学品味（Scientific Taste）的层次化形式定义
现有 AI Scientist 多聚焦于文献检索与实验执行（“怎么做”），但在开放空间中缺乏分辨高影响力方向与“表面新颖但平庸想法”的专家直觉（“做什么值得做”）。论文将科学品味严格形式化为三个层级：
1. **潜在长期影响力（Potential Impact）**：论文 $p$ 发表后第 $t$ 年新增引用为非负随机变量 $c_t(p)$，累计期望影响力 $I(p) = \lim_{N \to \infty} \sum_{t=1}^N \mathbb{E}[c_t(p)]$。即使单个级数发散，只要差值级数 $\Delta_N = I_N(p_a) - I_N(p_b)$ 在 $\mathbb{R} \cup \{+\infty\}$ 中存在极限，偏序 $p_a \succ p_b$ 依然良定义（Appendix D 给出严格证明）。
2. **判断能力（`JudgeCap`）**：在同领域、同期配对分布 $\mathcal{D}$ 上，模型 $\theta$ 正确判断高影响力论文对的期望准确率 $\mathbb{E}_{(p_a,p_b)\sim\mathcal{D}}[\mathbb{1}[\text{Judge}_\theta(p_a,p_b) = y(p_a,p_b)]]$。
3. **立意能力（`ThinkerCap`）**：给定种子论文 $s \in \mathcal{S}$，模型 $\phi$ 提出后续研究构想的期望影响力 $\mathbb{E}_{s \sim \mathcal{S}}[I(\text{Thinker}_\phi(s))]$。

### 2.2 RLCF 三阶段训练框架
针对 **RLVR** 仅适用于有客观标准答案的任务、**RLHF** 依赖昂贵个体标注且难反映长期社区共识的局限，提出 **RLCF（Reinforcement Learning from Community Feedback）**：
1. **阶段 1：构造去偏社区偏好数据（SciJudgeBench）**：从截至 2024 年的 210 万篇 arXiv 论文（全库 290 万篇中获取引用 230 万篇）按**同一子学科 + 相近发表时间窗口**配对，仅保留绝对引用差 $c_{\text{hi}} - c_{\text{lo}} \ge 8$ 且相对引用差 $(c_{\text{hi}} - c_{\text{lo}})/c_{\text{hi}} \ge 30\%$ 的样本对，得到 **720,341 对**（1,440,682 条配对级记录，覆盖 CS 75,530 对、Math 32,182 对、Physics 598,426 对、Others [含 Econ/EESS/Q-Bio/Q-Fin/Stat] 14,203 对）。每条仅输入两篇论文的标题、摘要与发表日期。
2. **阶段 2：偏好建模（Scientific Judge）**：使用 **GRPO**（MS-SWIFT 框架，$G=8$，`lr=8e-7`, `batch=128`, `epoch=1`, $\beta=0.03$, $\epsilon=0.20, \epsilon_{\text{high}}=0.25$）训练生成式裁判模型。模型在 `<think>...</think>` 中自主构建评判维度（问题重要性、通用性、时效动量等）并推理，在 `<answer>A/B</answer>` 输出选择；答对奖励 1，答错奖励 0。
3. **阶段 3：开放域偏好对齐（Scientific Thinker & Comparison-Based GRPO）**：开放式构想缺乏绝对标尺，但成对比较天然可靠。对每篇种子论文采样 $G=8$ 个候选研究构想 $\{o_1, \dots, o_G\}$，由冻结的 Scientific Judge（如 `SciJudge-Qwen3-4B`）执行**组内全循环赛（Round-Robin Tournament，共 $\binom{G}{2}$ 次成对比较）**，以每个构想的组内胜率作为标量奖励：
   $$r_i = \frac{1}{G-1} \sum_{j \ne i} s(o_i, o_j), \quad s(o_i, o_j) \in \{0, 1\}$$
   随后代入标准 GRPO 目标更新策略（`lr=5e-7`, `batch=128`, $\beta=0.001$, `max_completion=8192`），在 4,000 篇 2025 年 1–7 月高引论文上训练。

## 3. 评测、核验与防作弊机制（→ Judge KB 启示）

论文在构造去偏评测协议与防范 Judge 捷径作弊方面提供了高价值范式：

1. **严格双序一致率（Position-Swap Consistency）防位置偏置**：
   - 评测每一对论文时强制交换顺序（A↔B）测两次，**仅当两次顺序预测均与真值一致时才计 1 分**。该协议使评测开销翻倍，但直接打穿了小模型的位置偏置捷径（如未训练的 Qwen2.5-1.5B-Instruct 在此协议下主测仅 5.3%）。
2. **四维反混杂与防泄漏测试矩阵**：
   - **论文级严格不交 + 更高信噪比阈值**：主测试集（1,000 对，从 8,830 对源池用最小费用流按年份×学科×A/B 精确 500/500 平衡抽样）要求引用差 $\ge 32$ 且相对差 $\ge 50\%$，且论文级与训练集完全不交。
   - **发布时间后界防记忆检验（Release-Time Robustness，Appendix B.6）**：在 2025 年时间 OOD 集（904 对，1,808 篇独立论文，按同月+同前两级子类匹配）中，专门切出严格晚于 Qwen3-2507 发布日（2025-07-30 / 08-06）的 **2025 年 9–12 月子集（194 对）**，排除预训练记忆解释。
   - **作者/机构控制集（541 对）**：基于 CSRankings 教授列表，配对**同一教授 + 同季度 + 同前两级子类**的两篇论文（引用差 $\ge 12$，相对差 $\ge 50\%$），排除“只靠认作者/名校名气”的捷径。
   - **语义主题控制集（245 对）**：用 `Qwen3-Embedding-8B` 计算标题+摘要余弦相似度，筛选**同领域+同子类+同年+余弦相似度 $\ge 0.70$**（中位数 0.749）且引用差 $\ge 32$ 的高度同题论文对，排除“只靠押热门赛道关键词”的捷径。
3. **跨社区指标验证（Metric OOD）**：
   - **ICLR 同行评审集（611 对，2017–2026）**：剔除审稿人信心最低 50% 与分歧方差最高 50% 的噪声投稿，在每年 Top 10% 与 Bottom 10% 之间配对（中位分差 6.1/10）。
   - **Altmetric 关注度集（599 对）**：同子类同年、关注分差 $\ge 96$ 且相对差 $\ge 50\%$。
4. **验证评估裁判本身的可信度**：评估 Scientific Thinker 时使用三强模型（GPT-5.2-high、GLM-5、Gemini 3 Pro，`temp=0`，50% 随机换序）多数投票，且先在 SciJudgeBench 上校验该多数投票集成的基准准确率达 **84.4%**。

## 4. 任务/环境合成、演进与筛选机制（→ Builder KB 启示）

虽然本文并非沙盒环境合成工作，但其 **Preference-Guided Open-Ended Ideation** 对 AutoBench `Builder KB` 的 `01-task-and-spec-framing` 阶段具有直接迁移价值：
1. **用偏序锦标赛替代绝对打分筛选开放式造题提案**：当 Builder 从原始业务数据/种子文档提出多个候选 Benchmark 任务构想时，直接让 LLM 打 1–10 绝对分方差极大且易趋同；采用 **Comparison-Based GRPO / 组内循环赛胜率** 配合校准后的 Judge，可持续强化 Builder 提出“低接入摩擦、高通用复用价值、直击核心瓶颈”的高质量问题。
2. **基于时间/领域/主题分层控制构建“品味训练集”**：若未来 AutoBench 积累足够多的历史 Benchmark 与人类使用/引用/星标/业务采纳反馈，可按本文“同领域+同周期+显著差距阈值”方式构建 `BenchTaste` 偏序集，训练专用 Benchmark 价值裁判。
3. **定性案例揭示的品味进化方向（Appendix E）**：训练后的 `SciThinker-30B` 相比基座模型，更倾向提出**通用性强、接入成本低、无需重做预训练的训练期算法创新**（如在 RLVR 中加不确定性引导探索奖励 UG-VR，胜过基座提出的修改预训练数据分布方案）。

## 5. 关键实验结果与实证发现

### 5.1 Scientific Judge 主测与缩放规律（SciJudgeBench，双序一致准确率 %）

| 模型 | CS | Math | Physics | Others | **Overall (In-Domain)** | **2025 Temporal OOD (904对)** | **ICLR (611对)** | **Altmetric (599对)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Qwen3-4B-Instruct | 58.1 | 71.1 | 51.8 | 55.8 | 58.1 | 64.7 | 65.3 | 70.5 |
| **SciJudge-Qwen3-4B** | 78.6 | 82.8 | 74.1 | 75.5 | **77.3 (+19.2)** | **80.9 (+16.2)** | **79.4 (+14.1)** | **82.6 (+12.2)** |
| Qwen3-30B-A3B-Instruct | 73.4 | 79.9 | 64.4 | 63.9 | 69.7 | 71.7 | 76.8 | 78.1 |
| **SciJudge-Qwen3-30B** | 83.5 | **89.7** | **81.2** | 77.4 | **82.7 (+13.0)** | **83.1 (+11.4)** | **88.5 (+11.8)** | **86.3 (+8.2)** |
| Qwen2.5-1.5B → 32B (SciJudge) | — | — | — | — | 61.9 → 72.8 → 76.6 → 79.9 → **81.5** | 66.3 → ... → **73.9** | 73.7 → ... → **84.8** | 63.1 → ... → **83.0** |
| Llama3.1-8B → SciJudge | 58.9 | 62.8 | 54.7 | 57.2 | 46.3 → **57.9 (+11.6)** | 45.5 → **58.7 (+13.3)** | 46.6 → **68.9 (+22.3)** | 49.1 → **64.9 (+15.9)** |
| **GPT-5.4 Thinking** | **87.5** | 84.8 | 77.4 | **78.4** | 81.6 | — | — | — |
| MiniMax-M3 / GLM-5.1 / DS-v3.2 Thinking | 86.7 / 84.3 / 73.0 | 83.8 / 80.9 / 76.0 | 72.9 / 68.8 / 63.2 | 72.6 / 75.0 / 65.4 | 78.5 / 76.4 / 68.7 | — | — | — |

- **数据与参数双缩放**：性能随训练数据量近似**对数线性（log-linear）提升**；Qwen2.5 家族从 1.5B 到 32B 单调递增（61.9% → 81.5%）；**`SciJudge-Qwen3-30B` 以 82.7% 均值超越 GPT-5.4 Thinking（81.6%）**。
- **跨学科与跨平台泛化**：仅在 **CS 单学科** 训练的变体，在未见 Math/Physics/Others 上依然全面提分（Qwen3-4B 总分 58.1% → 68.9%，Qwen3-30B 总分 69.7% → 76.4%）；在训练集完全未覆盖的 **bioRxiv 生物学预印本（160 对）** 上，Qwen3-4B (+3.1 pp → 56.3%)、Qwen3-30B (+5.6 pp → 70.6%)、Qwen2.5-32B (+21.3 pp → 68.1%) 同样稳定泛化。
- **严格防泄漏与反混杂验证**：在严格晚于 Qwen3-2507 发布日的 2025 年 9–12 月子集（194 对）上，Qwen3-4B（68.6% → 80.4%）与 Qwen3-30B（69.6% → 81.4%）均获得 **+11.9 pp** 增益；在同作者/同机构控制集（541 对）与高相似主题控制集（245 对）上增益保持 **+8.3 ~ +11.8 pp**。
- **通用能力无损（Appendix B.7）**：在 MMLU-Pro、GPQA、MATH、GSM8K、SimpleQA 上，Qwen3-4B 变动仅 −0.5 ~ +0.6 pp，Qwen3-30B 均值变动 −0.22 pp。

### 5.2 Scientific Thinker 立意对齐结果（三强模型多数投票胜率 %）
- **击败基座策略**：用 `SciJudge-Qwen3-4B` 作奖励模型，30B/4B 模型相对各自基座的域内胜率达 **81.5% / 76.5%**，时间 OOD（2025 年 8–12 月 200 篇种子论文）达 **83.0% / 76.0%**；显著高于用未训练基座 `Qwen3-4B-Instruct` 作奖励模型的结果（30B 域内 73.0%、OOD 70.5%）。
- **对标前沿闭源模型（Table 7）**：`SciThinker-30B` 对 GPT-5.2、GLM-5、Gemini 3 Pro 的域内胜率分别为 **61.0% / 58.5% / 43.0%（均值 54.2%，较基座 30.3% 提升 +23.9 pp）**，时间 OOD 胜率分别为 **59.0% / 61.0% / 42.5%（均值 54.2%，较基座 27.8% 提升 +26.4 pp）**。

## 6. 局限性、适用边界与 Auto-Research 闭环启示

### 6.1 局限性（论文明确披露）
1. **引用代理信号的固有偏差**：引用不等同于真理或可行性；存在“睡美人”延迟引爆论文，且作者/机构/主题控制无法彻底消除全部社区跟风或热点偏置。
2. **仅基于标题与摘要**：未纳入全文方法细节、实验设计与相关工作，因此尚不能评估实验可执行性、数学严谨性或隐蔽漏洞。
3. **Thinker 尚未经真实实验验证**：当前 Thinker 胜率仍由强 LLM 集成评判（虽该集成在 SciJudgeBench 上有 84.4% 准确率），缺乏对生成构想真实落地运行实验的闭环检验（即存在 *ideation-execution gap*）。

### 6.2 对 AutoBench 与 Auto-Research 的启示
1. **Judge 校准的“偏序 + 双序一致 + 反混杂”三件套**：AutoBench 阶段 1 用少量人工偏序校准 `Judge KB` 时，应标配 **A/B 位置互换一致率** 作为核心度量，并构建“同题不同质 / 同格式不同真值”的对照集，防止 Judge 只学表面格式或题材偏好。
2. **弱裁判训强生成器（Weak-to-Strong Guidance）的可行性**：用仅 **4B 参数的 `SciJudge-Qwen3-4B`** 就能通过组内循环赛 GRPO 将 **30B 推理模型** 对前沿模型的胜率从 30.3% 推到 54.2%——这提示 AutoBench 的冻结 Judge 不必一味堆超大模型，轻量但经偏序精校的专项 Judge 即可高性价比驱动 Builder 迭代。
3. **补齐“品味 × 执行”闭环**：本文解决了“什么是好方向/好问题（Taste）”，而 `AutoAutoResearch`、`Recursive` 与 `EnvOpt` 解决了“真实沙盒执行与防 Reward Hacking”——两者耦合正是下一代 Auto-Research / AutoBench 的完整形态。
