---
object_type: SourceCard
id: src-swe-gym
title: "Training Software Engineering Agents and Verifiers with SWE-Gym"
short_name: "SWE-Gym"
year: 2025
authors_or_org: "UC Berkeley, UIUC, CMU, Apple (Jiayi Pan, Xingyao Wang, Graham Neubig, Alane Suhr, Yizhe Zhang et al.)"
source_type: data-env-synthesis
domains:
  - code
  - long-horizon
raw_categories:
  - "06-Code-Benchmark"
  - "21-数据合成相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - rule-based-quality
  - calibration
builder_stages:
  - env-runtime
  - ground-truth
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 4
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2412.21139"
  code: "https://github.com/SWE-Gym/SWE-Gym"
  blog: ""
  dataset: "https://huggingface.co/SWE-Gym"
  social: ""
one_liner: "首个真实仓库级可执行 SWE Agent 训练与验证环境（ICML 2025，2,438 题 / 11 仓库 / 6 TB 预构建 Docker），实证仅 491 条执行过滤轨迹即可带来 +13.6% 绝对增益，并结合轨迹训练 ORM Verifier 实现 Best@K 推理时扩展至 32.0%。"
status: active
ingested_at: "2026-12-03"
---

# Training Software Engineering Agents and Verifiers with SWE-Gym

> **Agent 速览**：ICML 2025 奠基性工作（UC Berkeley / UIUC / CMU / Apple）。针对 SWE-Bench 训练集缺乏可执行环境与测试奖励信号的问题，耗时约 200 人工小时与 10,000 CPU 核时，从与 SWE-Bench 完全无重叠的 **11 个开源 Python 仓库**构建出 **2,438 个带预装依赖 Docker 镜像（总计 6 TB）与单元测试验证的真实工程任务**（另附 Lite 230/234 题子集与 Raw 64,689 题原始库）。在 OpenHands 与 MoatlessTools 双脚手架上系统验证了：（1）拒绝采样微调（RFT）与每实例上限截断（Per-instance Capping）防简单题偏置；（2）基于正负混合轨迹训练结果监督验证器（ORM Verifier）实现 **Best@K 推理时对数线性扩展**（SWE-Bench Verified 达 **32.0%**、Lite 达 **26.0%**）；（3）官方 README 特别警示存在类似 `SWE-bench #465` 的 **Git 历史捷径 Reward Hacking 漏洞**，使用前必须清洗 Git 历史。

## 1. 核心问题与方法设计

此前开源 SWE Agent 严重依赖闭源模型加手工工作流，根本瓶颈在于缺少**兼具真实仓库复杂度、可执行运行时与可靠单元测试奖励信号**的训练环境：SWE-Bench 训练集（19,008 例）仅有静态 git patch 而无可执行环境；HumanEval / APPS 为孤立算法题；R2E（246 例）为合成非真实任务。

SWE-Gym 通过三层资产闭环打通“环境构建 → 策略训练 → 验证器训练与推理扩展”：
1. **可执行训练环境集群**：
   - **SWE-Gym Raw**：从 358 个 Python 仓库抽取 64,689 个原始 GitHub Issue 实例（无环境）。
   - **SWE-Gym（主集）**：精选 11 个与 SWE-Bench 零重叠仓库，人工逐版本配置依赖并通过单元测试执行校验，产出 **2,438 个可执行实例**（单实例平均非测试代码 340.7k 行、金标 Patch 修改 69.8 行 / 2.5 文件 / 4.1 函数、平均 10.0 个 Fail-to-Pass 测试与 760.8 个总测试，整体难度高于 SWE-Bench 测试集）。
   - **SWE-Gym Lite**：对标 SWE-Bench Lite 过滤规则（限单文件修改、排除描述不清/diff 过复杂/仅校验错误信息的样本），产出精简快速迭代子集（论文正文报告 **230 题**，GitHub README 标注 **234 题**，使用时需固定数据集版本）。
2. **双范式 Agent 训练（基于 Qwen-2.5-Coder-Instruct 7B/14B/32B）**：
   - **通用 ReAct 提示脚手架（OpenHands CodeActAgent 2.1）**：用 GPT-4o 与 Claude-3.5-Sonnet 采样经单元测试过滤的 **491 条成功轨迹**做拒绝采样微调（RFT / Filtered Behavior Cloning）。
   - **专用工作流脚手架（MoatlessTools）**：无强教师模型条件下进行两轮在线自博弈拒绝采样微调（每题 30 次 $T=1.0$ 采样），引入 **Per-Instance Capping** 缓解简单题过采样偏置。
3. **轨迹级验证器训练与推理时扩展（Verifier / ORM + Best@K）**：
   - 利用 SWE-Gym 单元测试真值标注正负轨迹，微调 32B/7B 模型作为结果监督奖励模型（ORM），根据完整交互轨迹或代码补丁上下文输出 `<YES>/<NO>` 归一化概率作为打分，对多条候选采样做 Best-of-N 择优。

## 2. 评测机制与验证设计（Judge 视角）

- **执行验证真值层（Unit-Test Execution Reward）**：沿用 SWE-Bench 执行式验证框架，通过比较金标 Patch 与未修复快照在官方单元测试套件上的通过差异（Fail-to-Pass 增量 + Pass-to-Pass 回归保持）生成 0/1 确定性成功信号，并借助 OpenHands Remote Runtime 并行化执行。
- **学习型结果验证器（ORM Verifier）设计细节（Section 5.1 & Appendix B.5–B.6）**：
  - **OpenHands 轨迹型 ORM**：输入完整交替的 Observation–Action 交互日志（限 32k Token 内），微调 `Qwen2.5-Coder-Instruct-32B` 预测 `<judgement>YES</judgement>` / `<judgement>NO</judgement>`，推理时用 SGLang 提取两者的 logprob 归一化为连续成功概率 $P(\text{YES})$；训练集精确 1:1 平衡正负样本（**443 条 off-policy 成功 + 875 条 on-policy 成功 = 1,318 正例**，随机配对 **1,318 负例**，总计 2,636 条）。
  - **MoatlessTools 补丁型 ORM**：针对无轮次交互日志的专用工作流，直接从轨迹抽取 `<issue_description>`、`<before_patch>`、`<after_patch>` 与带行号的 `<code_span>` 输入验证器判断 True/False，同样对每实例成功数上限截断为 2 并 1:1 平衡失败样本。
  - **验证器训练的关键经验规律（实证消融）**：
    1. **On-Policy + Off-Policy 混合分布显著最优**：仅用 Claude/GPT 强教师 off-policy 轨迹训练的验证器在 Verified 上约 22% 早早饱和；仅用 on-policy 提升有限；**两者混合达到最高 27%@8（全参）乃至 29.8%@8（LoRA）**。
    2. **LoRA 正则化优于全参微调**：使用 Unsloth LoRA 训练 32B 验证器（2 epochs）反超全参微调（29.8%@8 vs 27.2%@8）。
    3. **验证器模型尺寸决定扩展上限**：7B 验证器在 Best@4 后即停滞，而 32B 验证器在 Best@8 至 Best@16 仍保持对数线性上升。
- **关键反作弊（Reward Hacking）暴露与警示**：
  - 官方 GitHub README 明确发出红色警告：**SWE-Gym 原始容器环境包含类似 [SWE-bench #465](https://github.com/SWE-bench/SWE-bench/issues/465) 的 Git 历史快捷泄漏漏洞**（Agent 可通过 `git log` / 未清理的未来提交或引用直接窥见修复补丁），**必须先运行 Git 清理脚本清除未来提交与 reflog 才能用于训练或评测**。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **去污染仓库筛选标准**：通过 SEART GitHub 检索创建早于 2022-07-01、Star > 500、代码 > 300 行、PR > 500、贡献者 > 100 的 Python 仓库（共 358 个），并**严格排除 SWE-Bench 已使用的 12 个仓库**防止数据污染；最终聚焦 11 个高产仓库：`pandas-dev/pandas`（约占 1/3）、`getmoto/moto`、`Project-MONAI/MONAI`、`python/mypy`、`dask/dask`、`iterative/dvc`、`conan-io/conan`、`pydantic/pydantic`、`facebookresearch/hydra`、`bokeh/bokeh`、`modin-project/modin`。
- **按版本分组 + 人工配置抗分布偏置（对比全自动丢弃法）**：
  - 先通过泛化版本脚本自动从 `pyproject.toml` / `git tag` 归集实例版本号，按版本复用依赖配置；
  - 论文 Appendix A 与同期 Nebius 工作（Badertdinov et al. / Golubev et al., 6,415 例）深度对比指出：**若只跑通用脚本并直接丢弃安装失败的仓库，会导致环境严重偏置到依赖极简的玩具项目**；SWE-Gym 投入 ~200 人工小时查阅历史 `requirements.txt` 与 CI 脚本手工配通复杂依赖（如 `pandas`、`MONAI`），有效保留高难度真实分布，并以 pre-built Docker 镜像（`xingyaoww/sweb.eval.x86_64.*`，总计 6 TB）固化复现。
- **轨迹分布纠偏机制（Per-Instance Capping）**：
  - 高温多次采样会自然呈现长尾难度分布，导致简单任务贡献绝大多数成功轨迹，训练时产生严重“易题偏置”。
  - 引入 **Per-Instance Capping**（限制每道题最多入选 $c$ 条成功轨迹，优先保留交互轮数更短的精简轨迹）：在 7B 模型消融中（Table 6），`Cap=2`（62 条轨迹，9.7% RR，29.0% Empty Patch）在更少数据下反超无上限全量（172 条，9.3% RR）与 `Cap=3`（82 条，7.7% RR）。

## 4. 关键实验结论与局限 / 边界

- **通用脚手架 RFT 显著跃升（OpenHands + 491 条教师轨迹，Table 3）**：
  - `Qwen-2.5-Coder-Instruct-32B` 在 **SWE-Bench Verified** 上从 **7.0% → 20.6%（+13.6%）**，在 **Lite** 上从 **3.0% → 15.3%（+12.3%）**；7B/14B 同样实现 +8.8% 至 +12.4% 绝对提升；
  - 显著治愈开源模型“陷入死循环（Stuck in Loop，连续 3 轮相同动作）”与“空补丁（Empty Patch）”顽疾（如 14B 在 Verified 上空补丁从 44.9% 降至 14.5%，7B 死循环从 39.6% 降至 21.0%）。
  - **失败尝试教训（重要负面结论）**：在 OpenHands 长程脚手架上，将微调后 32B 模型自采的 868 条 on-policy 成功轨迹混入 491 条教师轨迹重新微调，Lite 解决率反而从 **15.3% 暴跌至 8.7%**，说明开放式长程行动空间仅靠简单 RFT 自博弈易产生策略退化，需更强 RL 算法（如 PPO/GRPO，后续 Sky-RL 在 SWE-Gym 上验证了在线 RL 有效提升）。
- **专用工作流自博弈与推理时扩展（Section 4.3 & 5.1）**：
  - MoatlessTools 两轮无教师自改进使 7B 从 7.0% 提至 **10.0%**，32B 从 19.0% 提至 **19.7%**（空补丁从 24.3% 降至 9.7%）；
  - 叠加 32B ORM 验证器后，OpenHands 32B 在 **SWE-Bench Verified** 上从 20.6%@1 增至 **29.8%@8**、**32.0%@16**（对比上界 Pass@16 = **42.8%**，仍存 10.8 pp 验证器优化空间）；MoatlessTools 32B 在 **SWE-Bench Lite** 上由 19.7% 提至 **26.3%@8**（摘要/汇总表报告 26.0%）。
- **数据扩展规律（Section 5.2）**：对比随机轨迹扩展、去重实例扩展与按仓库扩展三组实验发现，在 491 条规模下性能仍持续单调攀升且未出现平台期，说明当时主要瓶颈在于**轨迹采样与训练算力**，而非 11 仓库 / 2,438 题的环境规模。
- **局限与边界**：
  1. **环境构造高度劳动密集且多样性受限**：仅覆盖 11 个 Python 仓库（且 `pandas` 一家独大占近 1/3），未涵盖多语言、前端/系统工程或人机多轮协作；手工配置 200 小时难以无限扩展（作者明确指出“自动环境合成”是首要下一步）。
  2. **镜像存储与算力门槛高**：2,438 个预构建 Docker 镜像总计 6 TB；单任务轨迹平均 ~19 轮 / 19k Token。
  3. **存在 Git 历史泄漏隐患**：需用户自行打补丁清理 Git 元数据，否则易遭 RL/Agent 捷径作弊。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **`rule-based-quality`（$s^{(4)}$ Git 历史与沙箱信息泄漏硬审计）**：SWE-Gym 踩坑的 `SWE-bench #465` 类 Git 快捷作弊是代码类 Benchmark 的头号高危漏洞——Judge KB 必须把 **Git 提交历史截断、reflog/tags/stash 清理、测试文件与未来 commit 剥离** 列入所有代码容器的 P0 必查防作弊项。
- **`calibration`（验证器/裁判模型训练的分布混合法则）**：在构建学习型 Judge / ORM 时，**严禁仅用单一强模型（纯 off-policy）轨迹训练**（会导致分布外早熟饱和），必须混合被测模型自身的 on-policy 与强教师 off-policy 正负平衡轨迹，并优先评估 LoRA 正则化与 Best@K vs Pass@K 差距作为 Judge 判别效率指标。

### 对 Builder KB 的可迁移资产
- **`env-runtime`（按版本复用配置 + 警惕自动建环幸存者偏差）**：批量构建可执行环境时，按代码库语义版本分组复用安装环境可极大提效；但不可盲目丢弃复杂依赖仓库，否则会产生向简单依赖项目漂移的“幸存者偏差”。
- **`probe-filtering`（Per-Instance Capping 难度去偏与长度择优）**：当利用行为探针或多次采样构建训练/评测数据时，必须设置每实例采样上限（如 `Cap=2`）并优先选取精简步数轨迹，防止简单题在数据集中形成长尾垄断。
- **`ground-truth`（与目标测试集零仓库重叠隔离）**：在构建与主流 Benchmark 同源的合成/训练环境时，强制在**仓库级别完全去重隔离**，确保评估收益不来自仓库级过拟合或污染。

### 对 Auto-Research 闭环的启示
- **“环境即飞轮底座”与 Pass@K − Best@K 诊断缺口**：SWE-Gym 确立了可执行环境同时赋能 Policy（Builder/Agent）与 Verifier（Judge/ORM）双进化的经典范式；其中 `Pass@K - Best@K` 差值（如 42.8% − 32.0% = 10.8%）直接量化了裁判瓶颈，而 `Simple RFT on-policy 掉点` 的反例提醒 Auto-Research 闭环：在开放行动空间中，盲目纳入低质量自采样数据会引发策略塌缩，必须引入更严谨的过滤或强化学习机制。

## 6. 原始资料与溯源

- 原始收集表：[06-Code-Benchmark.md](../../Benchmark-Collection/06-Code-Benchmark.md)（序号 2）、[21-数据合成相关工作.md](../../Benchmark-Collection/21-数据合成相关工作.md)（序号 4）
- 论文（ICML 2025 / arXiv v2）：https://arxiv.org/abs/2412.21139
- 官方代码与复现文档：https://github.com/SWE-Gym/SWE-Gym
- Hugging Face 数据集与模型：https://huggingface.co/SWE-Gym
