---
object_type: ReadingNote
id: src-autoautoresearch
title: "(auto)²-research: SoTA on Karpathy's NanoChat Benchmark"
short_name: "AutoAutoResearch (rekursiv.ai)"
year: 2026
authors_or_org: "rekursiv.ai (Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon)"
source_type: auto-research
domains:
  - auto-research
  - infra
  - code
raw_categories:
  - "20-AutoResearch-相关工作"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - rule-based-quality
  - calibration
builder_stages:
  - env-runtime
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 4
  autoresearch: 5
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: ""
  code: "https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat"
  blog: "https://rekursiv.ai/blog/autoautoresearch/"
  dataset: ""
  social: ""
one_liner: "rekursiv.ai 开源多智能体元研究系统（Trackinizer 认识论图库 + Priml/Configgle 可继承实验底座 + sagent 自变异代理）：3 天运行 6,164 场实验并自我改写研究流程与交接规范，将 NanoChat 5 分钟 B200 训练推至 0.887791 10-seed BPB SoTA。"
status: active
ingested_at: "2026-12-03"
---

# (auto)²-research: SoTA on Karpathy's NanoChat Benchmark

> **Agent 速览**：Auto-Research **元编排（Meta-Harness）与多智能体研究记忆图谱**的标杆工程实证。核心思想不是只让 Agent 做实验，而是让 Agent 群体**一边做研究、一边改进“怎么做研究”的指令、交接与验收流程**。其开源四件套（`Trackinizer`、`Priml`、`Configgle`、`sagent`）以及“保留负结果、分离证据准备与独立验收、隔离继承收益与新增贡献、拒绝将局部提速等同于全链路收益”的方法论，直接为 AutoBench 的 `kb/` 知识图谱维护、多 Agent 协作与 复盘更新模块 棘轮演进提供模板。

## 1. 元信息与原始来源

- **原始收录位置**：[`Material-Collection/20-AutoResearch-相关工作.md`](../Material-Collection/20-AutoResearch-相关工作.md)（序号 2）
- **作者与机构**：Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon（[rekursiv.ai](https://rekursiv.ai)）
- **发布时间**：2026 年 9 月 14 日
- **核心链接**：[技术博客](https://rekursiv.ai/blog/autoautoresearch/) · [NanoChat 配方代码 (`priml`)](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [`trackinizer`](https://github.com/rekursiv-ai/trackinizer) · [`priml`](https://github.com/rekursiv-ai/priml) · [`configgle`](https://github.com/rekursiv-ai/configgle) · [`sagent`](https://github.com/rekursiv-ai/sagent)（全栈 Apache-2.0）
- **证据核验范围（`verified-primary`）**：已直接精读 `rekursiv.ai/blog/autoautoresearch/` 全文、`rekursiv-ai/priml/baselines/nanochat/README.md` 完整实验表与验证脚本说明，以及 `trackinizer`、`priml`、`configgle`、`sagent` 四个官方仓库 README。

## 2. 核心问题、形式化定义与系统架构

### 2.1 核心洞见：“天才实习生（Intern Savants）”的组织难题
作者将当前 AI Agent 比喻为“拥有天才级知识但不知何事重要的实习生”。单 Agent 线性试错极易陷入重复劳动、遗忘失败教训、交接断裂与元流程低效；因此提出 **(auto)²-research（auto-autoresearch）**：通过 2 小时为一波次（wave）的元框架（meta-harness），每一波次不仅产出更优的训练配方，还产出**修订后的下一波次研究流程、角色分工与 Prompt 规范**。

### 2.2 开源四层基础设施栈
1. **`Trackinizer`（认识论知识图谱数据库）**：基于 Postgres/PGlite + FastAPI 的集中式研究图库，核心仅三张表（`inquiries`, `edges`, `change_log`）。强类型节点涵盖 **`Issue`、`Artifact`、`Experiment`、`Belief`、`Code change`**，将假设、实现、原始日志回执、支持/反驳证据与后续研究连成可溯源图谱（3 天战役累积 **15,099 个节点**）。
2. **`Priml`（可组合 ML A/B 测试底座）**：模块化封装模型、优化器、损失函数、指标、数据管线与训练循环，所有实验均基于共同代码基座演进，避免 Agent 互相重写训练脚本导致不可复现。
3. **`Configgle`（类型安全的层次化配置继承）**：以纯 Python dataclass 工厂（`Fig`）表达实验配方，子实验直接调用父实验函数（如 `cfg = exp000()`）并覆写局部组件/超参，实现**可运行的交接（runnable handoff）**而非仅可读的文字总结。
4. **`sagent`（自变异多模型编码代理）**：支持异步后台任务、会话期热切换模型/自编辑会话、双向递归派生子代理。

### 2.3 研究团队角色分工与波次交接协议
部分波次将工作显式拆分为三个角色（亦与 solo 模式对照）：
- **Lead Scientist（主研）**：基于图谱历史决定下一步实验，写明**研究意图（Research Intent）**——包含父配方、拟议改动、预期、对照与失败后的下一步策略。
- **Integrator（集成工程师）**：维护共享代码包与 GPU 任务提交。
- **Evidence Worker（证据专员）**：校验实现（因果查找、零初始化、优化器归属等）并把源码版本、配置、作业回执（job receipts）、原始日志引用、分 seed 分数与耗时整合成可供审阅的证据面板。
- **Coordinator（独立协调者）**：**独立复核**三 seed 配对结果并授予“Qualified”资格，明确区分“初步结果（preliminary）”与“独立验收结果（qualified）”，**且绝不倒填验收时间戳**；随后将通过验收的配方、失败史与配置打包为下一波 6 个并行战役的共同起点（每次均从头随机初始化权重，不迁移训练权重）。

## 3. 评测、核验与防作弊机制（→ Judge KB 启示）

1. **三层硬核一致性校验（Parity & Runtime Tracing）**：
   - `priml` 提供三条对齐 Karpathy 基准 commit（`b11d6f28...`）的确定性核验脚本：`karpathy_data_parity`（逐 packed token 比对数据加载器）、`karpathy_parity`（并行步进并用 `torch.equal` 逐参数、逐梯度比对）、`karpathy_race`（完整预算对照）。
   - **运行时追踪（Runtime Tracing）抓“空转实验”**：元迭代修订指令要求沿工厂→覆写→消费算子全程追踪参数，成功抓出**重复优化器归属**、**请求迭代次数与实际系数不匹配**，以及推翻一次错误否决。
   - **检查生成代码而非猜想（Generated-Code Audit）**：案例中某 Worker 见内核名含 `pow` 提议把平方改写为乘法加速，主研核查 Inductor 生成代码后证实编译器已自动将 `pow(2)` 降级为 `mul`，立即撤回无效测速提案。
2. **数据防泄漏硬检查**：当实验将训练分片从 7 片扩至 14 片时，直接扩大范围会误把验证分片 `shard 7` 混入训练；专员显式加入训练/验证分片互斥校验，并锁定所有 tokenizer 拟合严格不读取验证文本；换用 Unigram16k 后额外构建**字节对齐参考评测（byte-matched reference eval）**，并诚实注明历史上更改 tokenizer 同时改变了评测字节覆盖率，不可作纯 tokenizer 算法的隔离对比。
3. **区分“局部提速”与“全链路真收益”**：
   - **独立算子测速可能误导**：FP8 孤立测试显示 **1.12–2.05×** 吞吐增益，但因未计入量化开销并未提升全训练循环；CUDA Graph 捕获减少了宿主开销但完整步长反而变慢；掩码优化器在微基准耗时 0.58–0.62 ms 劣于父版 ~0.24 ms 被提前止损。
   - **速度改动往往伴随数值语义变化**：融合算子、稀疏更新改变了浮点运算顺序与优化器动量演化，团队明确要求**不把 BPB 下降误报为数值等价**。
   - **拒绝可加性假设**：多组独立通过 3-seed 验收的改动合并后收益常低于线性相加（如 RoPE 频率 + 非零学习率尾段），必须以**同父代匹配 3-seed 面板**端到端重测组合。
4. **“保留负结果但不把单次实现失败泛化为方向死刑”**：
   - 典型案例（Trigram 时间线）：窄投影 Trigram 首测单 seed 落败（0.9751 vs 父代 0.9686）；证据专员完整保留代码与负结果，明确记录“仅否决该投影实现，而非否定三元组记忆方向”。主研结合此前窄投影 Bigram 失败史，在正则化父代上改用全宽 Trigram，3/3 匹配 seed 全面提升（0.96343 → 0.95987），90 分钟内成为 6 个新战役的共同起点。

## 4. 任务/环境合成、演进与筛选机制（→ Builder KB 启示）

1. **低成本代理硬件搜索 + 高成本目标硬件迁移（Proxy-to-Target Scaling）**：
   - 最终评测需单卡 NVIDIA B200（300 秒预算），团队先在 **H200 集群** 上用 2.5 天做大规模搜索（发现 H200 525 秒预算可精准代理 B200 300 秒预算，见 `exp022` H200 525s 0.887457 vs `exp024` B200 300s 0.887791），最后半天迁移至 B200 验证，大幅压缩探索算力成本。
2. **“元战役（Meta-Campaign）”自我改写指令的实证经验与警示**：
   - **权限显式化**：一研究员误以为只能改配置不能新增组件，纠正后数分钟内提交 hashed-bigram 令 BPB 从 0.98543 降至 0.97990（后至 0.97110）。
   - **截止时间决策化**：将硬停机规则（105 分钟停）改为“评估剩余时间是否够完成 staging+训练+评测+记录”，多产出 4 组完整有效实验。
   - **原子发布与回执优先恢复**：指定发布者执行解析检查+原子发布+读回校验，将中位发布延迟从 **187 秒降至 142 秒**；引入“回执优先（receipt-first）”排查避免重复提交。
   - **反直觉教训（流程优化 ≠ 分数必然更高）**：上述改进分别提升了有效作业吞吐、拦截了误判或降低了发布延迟，但**在各自对照战役中并未自动产出最高终点分数**；团队规模上，提交 65 作业的 Trigram 团队赢过提交 112 作业的 solo，而另一波次 solo 又击败了大团队，2 人小队反超更大高成本团队——证明**单纯刷实验次数、盲目扩编或局部流程提速均不等于发现突破性配方**。
3. **强预警：继承优势遮蔽真实研究能力**：在一次检索策略对照队列中，**能否更早拿到已验收的继承配方（inherited-recipe availability）解释了 97.79%–100% 的相对基线改进面积**——若不显式剥离继承进展与新增贡献，对 Agent/策略的横向对比会严重失真。

## 5. 关键实验结果与实证发现

### 5.1 Karpathy NanoChat 基准横向对比（单卡 B200，300 秒计费训练，10-seed 均值 BPB ↓）

| 系统 / 团队 | Mean Validation BPB ↓ | 说明 |
| :--- | :---: | :--- |
| Recursive | 0.91087 | 参考汇报值 |
| Aster | 0.90980 | 参考汇报值 |
| Hiloop | 0.90160 | 参考汇报值 |
| Hyra (Tencent Hunyuan) | 0.90154 | 参考汇报值 |
| **rekursiv.ai (`exp024`)** | **0.887791** | **10 seeds (42–51) 均值，3 天共 6,164 场实验、15,099 图节点** |

### 5.2 核心配方演进关键节点（`priml/baselines/nanochat` 实测）
- **最大单点杠杆是数据而非内核**：B200 步数更多却变差，排查出小语料过拟合重复；保持架构与批大小不变，仅将训练分片从 7 片翻倍至 14 片（显式排除验证分片 7），BPB 即从 **0.96140 骤降至 0.92088**；最终配方采用 16,384 词表 Unigram16k、donor-original 语料（移动 490 篇文档）、训练打包缓冲从 1,000 缩至 256。
- **容量配置重于盲目扩容**：在 5 分钟预算下“训练中途增深（depth growth）”因过渡期耗时及轨迹偏移全部输给满深度对照；把 FFN 通道向末层全局注意力倾斜 + 256-token 局部窗口 + 96 序列批大小（196,608 tokens/步）+ 宽度/批大小自适应学习率缩放显著奏效。
- **学习型 N-gram 记忆与稀疏优化器内核**：Bigram（0.98840 → 0.96913）+ 全宽 Trigram（0.96343 → 0.95987）+ 百万桶独立正则化分组（0.96913 → 0.96707）+ 稀疏 RMSProp 单 warp 内核 + 每行单 FP32 二阶矩 + 活跃行位图清零 + 惰性改急切动量衰减（0.89219 → 0.89059）。
- **定制损失与执行内核**：利用 logit softcap 上界省去逐 token max 归约 + Saved-LSE 反向重算概率（0.89053 → 0.88979）+ CUDA Graph 与融合 QK-Norm/RoPE（0.89952 → 0.89840）+ 单次舍入 FP32 损失梯度。
- **反证与瓶颈审计**：48 次启动的战役中，一次服务中断曾导致 **35 个已完成面板滞留未验收**；单个候选最后一次运行结束后最长等待 **49.7 分钟**才完成验收；GPU 分配率区间高达 **8.80%–68.14%**（中位单作业周转 6.00–6.37 分钟）；每 30 分钟强制刷新上下文的 16 名研究员中仍有 **15 名触发压缩**，说明高频硬重启未必优于持久化代理。

## 6. 局限性、适用边界与 Auto-Research 闭环启示

### 6.1 局限性与边界
- **强依赖可快速评测的单标量指标**：NanoChat 5 分钟单卡训练提供极短反馈周期与客观连续指标（BPB），对于评测耗时数小时或缺乏单一客观指标的任务，波次搜索与 3-seed 面板成本将成倍上升。
- **仍需人类在环治理（Keep Humans in the Loop）**：研究优先级（如决定优先测“加数据”而非继续扩宽模型）、队伍编排与协调者服务中断恢复仍依赖人工介入；文中诚实指出由于存在人工干预与历史摘要暴露，不能仅凭少量队列得出“某模型或某队形绝对更优”的普适结论。
- **验证集与外部迁移风险**：部分数据过滤策略在 H200 配方上有效、迁移至 B200 配方反而有害（filtering reversal），提示代理硬件/子分布上的筛选规则不能无条件固化。

### 6.2 对 AutoBench 双知识库与 Auto-Research 飞轮的直接启示
1. **研究记忆必须结构化为“可溯源认识论图谱”**：`Trackinizer` 的 `Issue / Artifact / Experiment / Belief / Code change` 节点与正/反证据边，为 AutoBench 的 `experiences/`（按时间后缀记录） 与 `演化与校准笔记` 提供了升级蓝图——失败实验绝不可丢弃，且必须区分“否决具体实现”与“否决高层方向”。
2. **证据制备与独立验收分离**：`Evidence Worker`（打包日志/回执/分 seed 面板）与 `Coordinator`（独立验收，不倒填时间戳）的职责解耦，直接对应 AutoBench 中 `Builder` 自检与冻结 `Judge` 独立验收的边界，且警示必须监控“验收队列阻塞”（避免 35 面板积压类瓶颈）。
3. **剥离继承基线与净增量贡献**：在评估 AutoBench 复盘更新 Agent 每轮迭代对 `Builder KB` 的真实增益时，必须像 `rekursiv.ai` 一样将“继承已有优质配方/规则的收益”与“本轮新发现的净增量”拆账，避免错把早拿到上游资产当成算法策略优胜。
