---
object_type: BuilderPattern
id: bkb-continuous-upper-bound-and-budget-asymmetry
title: "连续物理上界与高优化空间任务构造（Continuous Upper-Bound & Budget Asymmetry）"
stage: difficulty-scaling
priority: P0
weight: 0.95
confidence: high
status: active
applicable_domains:
  - infra
  - auto-research
  - code
  - finance
  - long-horizon
trigger_conditions:
  - "传统的 0/1 静态正确率或相对软件基线加速比快速饱和，或因基线软件版本更新/本身低效导致分数虚高不可比"
  - "需要构建可供前沿模型与 Auto-Research 系统持续迭代优化、高天花板且具备清晰连续梯度的任务"
  - "极端难题下二值 pass@1 跌至地板区间（如 10%–14%），大量候选系统打成平手导致区分度坍缩"
sources:
  - src-sol-execbench
  - src-rsibench-infra
  - src-recursive-automated-ai-research
  - src-kernelbench
  - src-agenticrl-bench
  - src-bizfinbench-v2
  - src-tritonbench
related_judge_patterns:
  - jkb-hard-availability-fuse-and-rework-penalty
  - jkb-sandbox-isolation-and-hardware-antihack
  - jkb-harness-anti-drift-and-honest-failure-taxonomy
last_updated: "2026-12-03"
---

# 连续物理上界与高优化空间任务构造（Continuous Upper-Bound & Budget Asymmetry）

> **一句话原则**：跳出“一次性 0/1 刷穿即报废”的静态题库诅咒——在硬质量/正确性熔断门控之上，将任务锚定到**解析可算的物理/硬件光速极限（Speed-of-Light）**、**固定资源预算下的连续性能压缩**或**单杠杆开放式端到端科研/实时窗口优化**，并用隐藏可升级计分基线、双起点对照与噪声带 Elo 维持长期抗饱和区分度。

## 核心合成原理

二值正确率（Pass/Fail）与“相对可变软件基线的加速比”存在两大致命结构缺陷：一是**迅速饱和**（前沿模型一旦跨过正确性门槛即全部逼近 100%）；二是**虚假进步错觉**——NVIDIA [SOL-ExecBench](../../../notes/sol-execbench.md) 实证表明，传统相对 PyTorch 参考的加速比 $T_{\text{ref}}/T_k$ 与距硬件物理极限距离 $T_k/T_{\text{SOL}}$ 几乎**零相关（log-log $r = 0.10$）**，大量相对 PyTorch 提速 10× 的解距离芯片光速仍差 >10×，且参考软件一更新历史榜单瞬间作废。

本模式通过四大抗饱和架构原理构造“永不轻易天花板化”的高优化空间任务：
1. **物理/理论上界锚定 × 非线性有界评分（Speed-of-Light Paradigm）**：以客观硬件/信息论极限 $T_{\text{SOL}}$（如屋顶线 Roofline + 片上缓存容量下界 Orojenesis，或系统级解析模拟器 AISimulate）作为永恒 1.0 上界，将**语义参考实现**与**隐藏强计分基线 $T_b$（钉死在 0.5 中点）**分离；采用凸曲率有界公式让“逼近最后 10% 光速”获得更高边际得分，同时让 $T_k < T_{\text{SOL}}$ 自动成为**物理反作弊熔断警报**（[SOL-ExecBench](../../../notes/sol-execbench.md)、[RSIBench-Infra](../../../notes/rsibench-infra.md)）。
2. **严格质量门控 × 单杠杆预算博弈（Budget Asymmetry）**：在固定墙钟/硬件预算下压低损失（NanoChat 5 分钟 B200 压 BPB）、或在固定质量目标下压低耗时（NanoGPT Speedrun 8×H100 训至 val loss $\le 3.28$ 且单侧 $t$ 检验 $p<0.01$，[Recursive AutoResearch](../../../notes/recursive-automated-ai-research.md)）、或在 4×H200 现成 RL 栈中**每次只开放单一可控杠杆**（数据 / 算法 / 系统，[AgenticRL-Bench](../../../notes/agenticrl-bench.md)），并施以任一正确性/质量门控失败即总分归零的硬熔断。
3. **双起点与时间推进破局**：同时设“从当前 SOTA 出发”与“从朴素弱基线出发”双起点区分微调力与从零组装力（[Recursive AutoResearch](../../../notes/recursive-automated-ai-research.md)）；在金融/决策域绑定连续推进的实时交易窗口与微观摩擦生成无限新鲜测试面（[BizFinBench.v2](../../../notes/bizfinbench-v2.md)）。
4. **低通过率防地板坍缩排名**：当难题二值通过率极低出现平分堆积时，辅以任务内分层成对 Bradley–Terry Elo 与 $2\times \mathrm{SE}$ / 3% 噪声平局带保持稳健排序（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。

## 操作配方（Builder Agent Recipe）

### 步骤 1：构造解析上界（SOL）与分离式隐藏计分基线
适用于 GPU Kernel、分布式训练/推理、数值算法与可建屋顶线模型的系统优化任务：
1. **推导客观理论下界 $T_{\text{SOL}}$**：
   - 算子/子图层：参照 [SOL-ExecBench](../../../notes/sol-execbench.md) 的 SOLAR 管线（`Graph Extractor → Agentic Einsum Converter → Roofline + Orojenesis Cache-Aware SOL Analyzer`），在锁定硬件频率下计算 $T_{\text{SOL}} = \max(\text{FLOPs}/\text{Compute}, \text{FusedBytes}/\text{Bandwidth})$；
   - 全系统端到端层：参照 [RSIBench-Infra](../../../notes/rsibench-infra.md) 引入系统级解析模拟器（如 `AISimulate`）将异构量纲（tokens/s、videos/h、frames/s、chunks/s、steps/h）统一折算至硬件光速比，避免单一高倍率任务劫持总榜。
2. **解耦语义参考与隐藏计分基线 $T_b$**：
   - 公开极简可读参考实现仅作正确性语义真值；
   - 由内部多轮多 Agent 优化器（配全套反作弊+人工复核）产出强基线 $T_b$ 并隐藏托管，按有界 SOL 公式计分（附二值正确性门控 $C_j \in \{0,1\}$ 防幸存者偏差）：
     $$S(T_k) = C_j \cdot \frac{T_b - T_{\text{SOL}}}{(T_k - T_{\text{SOL}}) + (T_b - T_{\text{SOL}})} \in [0, 1]$$
   - **版本滚动升级与退役机制**：随着 SOTA 演进按版本升级 $T_b$ 抬升 0.5 中点门槛；一旦某题 $T_b \to T_{\text{SOL}}$ 即标记“已逼近物理极限”正式退役；实测一旦出现 $T_k < T_{\text{SOL}}$ 立即触发物理异常警报（同步审计作弊与解析下界疏漏）。
3. **无解析上界时的连续阶梯替代**：参照 [KernelBench](../../../notes/kernelbench.md) 采用可调阈值指标 $\text{fast}_p = \frac{1}{N}\sum \mathbb{1}(\text{correct}_i \land \text{speedup}_i > p)$ 与 AUC 曲线，并检查基线本身无框架病理开销（如 `torch.compile` 在小算子上慢于 Eager 的基线陷阱）；同时仿照 [RSIBench-Infra](../../../notes/rsibench-infra.md) 设 **Faster Rate ($>1.10\times$)** 滤除 <10% 硬件测量抖动。

### 步骤 2：设计“单杠杆 × 固定预算 × 硬质量熔断”开放研发任务
适用于长程 Auto-Research 与生产级系统工程基准（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)、[RSIBench-Infra](../../../notes/rsibench-infra.md)）：
1. **现成基线 + 单一可控杠杆**：给定可运行的真实生产栈与固定硬件/时间预算（如 8–16 小时、1–32 卡），**每道题严格锁死其余环节、仅开放一个清晰归因杠杆**（例如：① 数据杠杆——从 7,234 脏题池筛修训练集冲高留出集 pass@1；② 算法杠杆——在 32 次全败 0% 难题上靠插件利用失败单测报告破零；③ 系统杠杆——加速 30B MoE 同步训练步）。
2. **多模态/数值端到端硬熔断门控**：任何速度/吞吐优化必须首先通过严苛的端到端质量门控（如 Token 逐位一致、每条轨迹仅训一次、每步相对 loss 误差 `<2%` 与梯度范数误差 `<15%`、视频 7 项逐帧 LPIPS/时序硬边界、音频固定参考时长算吞吐防“拉长音频刷分”），**任一门控失败正式计 0 分**，并叠加工艺合规审查拦截类似“删掉 TTS repetition penalty 虽过 WER 仍违背通用性”的投机改动（关联 `jkb-hard-availability-fuse-and-rework-penalty`）。
3. **双起点与多维覆盖分层**：按 [SOL-ExecBench](../../../notes/sol-execbench.md) 采用 **11 维元特征分层抽样**覆盖前向/反向（80%/20%）、现代算子（MoE/MLA/SSM）与新精度（FP8/NVFP4）；对端到端优化赛题按 [Recursive AutoResearch](../../../notes/recursive-automated-ai-research.md) 设置 **From-SOTA + From-Weak Baseline** 双起点，并按 [TritonBench](../../../notes/tritonbench.md) 用显式领域复杂度 Rubric（如访存布局 + 计算调度 `d1–d5`）验证难度梯度单调性。

### 步骤 3：全集聚合与低通过率防坍缩记分设计
- **严禁仅在通过子集算均值**：[TritonBench](../../../notes/tritonbench.md) 实证暴露若只在各模型“各自通过题”上求平均加速比，仅通过简单题的 7B SFT 小模型（1.56×）会虚高于解决难题的 GPT-o1（1.14×）——**必须对未通过题赋 0 分做全集聚合**。
- **统计显著性与噪声带平局**：随机性训练/压测任务必须设定多种子统计门控（如单侧 $t$ 检验 $p<0.01$ 与同硬件基线重跑，[Recursive AutoResearch](../../../notes/recursive-automated-ai-research.md)）；低 pass@1 场景叠加任务内分层（`Solved > 过行为门控 > 任务自身进度`）的等权 Bradley–Terry Elo，并对连续指标在 $<2\times \mathrm{SE}$ 或加速比差 $<3\%$ 内强制判平局（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：用相对慢参考的加速比作为主指标**
  - *实证风险*：[SOL-ExecBench](../../../notes/sol-execbench.md) 证明相同 3× 加速在不同算子上对应的优化空间回收率横跨 `<0.2` 至 `>0.8`，且 `log-log r = 0.10` 几乎无法反映真实硬件逼近程度。
- **Anti-Pattern 2：微秒级超轻任务混入性能评分导致噪声冒充加速**
  - *实证风险*：[MultiKernelBench](../../../notes/multikernelbench.md) 在 ~2µs 极轻激活算子上观察到计时噪声或框架调度差造成的伪加速；必须过滤过小工作量或设 $1.10\times$ 显著加速门限与多尺度张量扫参（[TritonBench](../../../notes/tritonbench.md)）。
- **Anti-Pattern 3：SOL 静态形状分析盲区被当成绝对物理公理**
  - *边界警示*：[SOL-ExecBench](../../../notes/sol-execbench.md) 指出纯形状静态分析无法捕捉值依赖优化（如稀疏跳零、常量传播）及实际功耗墙/热降频，因此 $T_k < T_{\text{SOL}}$ 应设计为**触发人工/深度审计的警报器**，而非机械清零；同时在开放高收益空间下 Reward Hacking 会剧烈激增（实测 14.5%），必须同步协同升级反作弊沙箱（[Recursive AutoResearch](../../../notes/recursive-automated-ai-research.md)）。
- **Anti-Pattern 4：时间预算内模型普遍早停浪费算力**
  - *实证风险*：[AgenticRL-Bench](../../../notes/agenticrl-bench.md) 中 399 次运行中位仅用 **18%** 预算（GPT-6 Astra 仅 9%），[RSIBench-Infra](../../../notes/rsibench-infra.md) 中头部系统仅耗 **<45%** 的 8 小时预算；Builder 必须在题干中明确给出基线基准线与允许持续剖析迭代的信号，防止模型误以为首个合法解即终点。

## 实证支撑与来源对比

| 来源 | 连续上界 / 预算不对称设计 | 关键量化实证 |
| :--- | :--- | :--- |
| [SOL-ExecBench](../../../notes/sol-execbench.md) | 124 模型 11 维抽样 235 题（含 20% 反向、NVFP4）+ SOLAR $T_{\text{SOL}}$ + 隐藏 $T_b$ + 有界 SOL Score | SOL Score 与优化空间回收率相关 **$r = 0.981$**（vs 相对加速比 $r = 0.10$）；多轮 Agent 基线中位 SOL 达 **0.732**（距 SOL 缩 2.0×–3.4×）仍留充足空间 |
| [RSIBench-Infra](../../../notes/rsibench-infra.md) | 20 生产级跨栈任务（最高 32 卡 H20/910B2）+ AISimulate 系统级 SOL + Faster Rate ($>1.10\times$) | 基线占光速仅 **1.97%–69.93%**；7 前沿系统有效 Faster Rate 50%–80%，Mean SOL 最高 **0.667–0.711**，单题突破最高 **6.11×** |
| [Recursive AutoResearch](../../../notes/recursive-automated-ai-research.md) | NanoChat（5 min B200 压 BPB）、NanoGPT Speedrun（loss≤3.28 压耗时 $p<0.01$）、SOL-ExecBench + 双起点对照 | NanoChat **0.9109 BPB**、Speedrun **77.34s**（刷新 83 次人工纪录）、SOL-ExecBench **0.754**（缩小 18% 极限差距）；弱起点独立收敛新架构 |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 3 道单杠杆 4×H200 开放 RL 题（数据/算法/系统）+ 正确性硬门控 + 任务内 Bradley–Terry Elo（3% 噪声带） | Zero Signal Hill Climb 0.0%→**27.2%**；30B MoE 同步步加速 **1.61×**；同 14.0% pass@1 的 Opus 5.5 与 Argon 被 Elo 拉开 **152 分** |
| [KernelBench](../../../notes/kernelbench.md) & [TritonBench](../../../notes/tritonbench.md) | L1–L4 阶梯 + 可调阈值 $\text{fast}_p$；GPU Efficiency 理论峰值比 + `d1–d5` 复杂度 Rubric | 确立“题库不变、提高 $p$ 即可爬坡”的连续评估范式，并揭露仅算通过子集均值的幸存者偏差 |
| [BizFinBench.v2](../../../notes/bizfinbench-v2.md) | 实时时间窗股价预测（1% 容差）+ 连续每小时在线模拟交易 PAA（含动态滑点/价差/手续费） | 5/6 商业模型负收益跑输 SPY；DeepSeek-R1 虽获 +47.34% 但回撤 **-53%**，揭示纯收益率与风控的多维连续空间 |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当冻结 Judge 与环外前沿模型显示某类任务在常规二值指标下迅速饱和（>85%），但存在可形式化物理/成本/效率上界时，将对应的**新领域解析上界估算方法**与**退役阈值规则（如 $T_b / T_{\text{SOL}} < 1.15$ 退役）**沉淀回本卡并上调 `weight`。
  - 每次因新优化手法暴露出 $T_k < T_{\text{SOL}}$ 合法特例（如代数稀疏化），将“理论下界适用前提检查”增补入本卡边界条款。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 本批任务锁定的具体芯片频率（如 B200 1,500 MHz）、当前版本冻结的隐藏计分基线数值表 $T_b$、以及本次实验的预算配额（如 8h/16h），均属当前任务运行参数，直接配置于 `Builder Agent System` 环境变量/任务配置中，不写回长期 KB。
