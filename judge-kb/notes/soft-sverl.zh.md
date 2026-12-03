---
title: 'Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards'
short_name: Soft-SVeRL (Cohere Labs)
year: 2026
authors: Cohere Labs & Cohere (Saurabh Dash, Pierre Clavier, John Dang, Matthias Galle, Marzieh Fadaee, Ahmet Üstün, Beyza Ermis)
tags:
- Rubric 设计
- Judge 校准与对齐
category: 19-auto-benchmark
one_liner: 理论刻画原子 Checklist 的偏差-方差权衡，揭示同源自裁判必然触发 Always-Yes 坍塌。
links:
  paper: https://arxiv.org/abs/2605.28561
  blog: https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27
  social: https://x.com/Cohere_Labs/status/2125269188172464243
---

# Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards

[English](./soft-sverl.md) | **中文**

> **论文总览**：Cohere Labs（Dash 等，2026 年 5 月）在部分可验证（partially verifiable）开放指令任务上，从理论与实证两方面界定了「原子 Checklist 逐条裁判」相对「单次整体裁判（Holistic Judge）」的适用边界，并剖析了共享参数自裁判坍塌的根本机理。核心结论有三：① **Theorem 1** 严格刻画了逐条拆解的偏差–方差权衡：条件独立下拆解将奖励方差压低至 $1/K$，但仅当部分给分松弛偏差 $\alpha'\Delta^*$ 足够小且逐条拒错特异性 $q'$ 未明显恶化时，Checklist 才降低梯度 MSE，**盲目拉长清单项数 $K$ 救不了糟糕拆解或宽松裁判**；② 实证显示拆解使 20B 裁判灵敏度从 0.477 飙升至 0.873 且特异性不降，在噪声较大的中等裁判上胜过 Holistic **+3.4 pp**（84.20% vs 80.80%）；③ 揭示策略与裁判共享参数必然因**相关先验 + 梯度耦合**触发 **Always-Yes Collapse**（IFEval 从 73.89% 崩塌至 **55.1%**），并给出「多票投票 + Gold/Replay 协同校准 + 失败子集 Partition 惩罚」的三重抑制方案。

## 1. 论文 / 工作总览

- **核心评测问题**：在难以编写完备规则脚本的多约束开放任务中，LLM 裁判面临两难——用整体二元裁判（Holistic Pass/Fail）时方差高且真阳率偏低（20B 整体裁判灵敏度仅 0.477），改用原子 Checklist 部分给分虽能降噪，却会引入“未全满足却拿高分”的目标松弛偏差；此外，若尝试让策略模型兼任裁判开展自验证，极易迅速滑向“全判 Yes”的虚高奖励泡沫。
- **研究主线**：论文先在理论上推导 Checklist 与 Holistic 估计器的梯度 MSE 对比条件（Proposition 1 & Theorem 1），再于 56,339 条指令跟随训练任务（Command R7B）和确定性测试集 IFEval（541 题、25 类规则）上实测裁判灵敏度/特异性、Checklist 质量与裁判能力的交互效应，最后系统诊断并稳定共享参数的自验证过程。

### 关键实验结果与局限

- **Checklist vs Holistic 裁判特性实测（Table 2 & Section 6.3，500 steps）**：
  - **灵敏度与特异性跃迁（Table 2）**：将整题判分拆解为原子逐条判分后，两档裁判的真阳率（灵敏度）均大幅抬升，且真阴率（拒错特异性）保持不降——
    - `GPT-OSS-20B`：$p = 0.477 \to p' = 0.873$（+0.396），$q = 0.662 \to q' = 0.717$（+0.055）；
    - `GPT-OSS-120B`：$p = 0.552 \to p' = 0.860$（+0.308），$q = 0.709 \to q' = 0.712$（+0.003）；
    - 实测中 **81.5%** 的样本满足 Theorem 1 给出的偏差充分条件。
  - **不同裁判强度下的收益分化**：面对噪声较大的 **20B 裁判**，Checklist 显著领先 Holistic **+3.4 pp**（IFEval **84.20%** vs 80.80%，基线 73.89%）；升级至 **120B 强裁判**后，IFEval 差距收窄（85.00% vs 85.58%，对照 120B SFT 81.93%、规则 Oracle 上界 88.92%），但 Checklist 在域外数学迁移上仍具优势（MATH500 **90.20%** vs 88.00%，AIME 2024 40.00%）。
- **解耦裁判能力与清单质量（Section 6.1，step 200）**：
  - **好清单救不了弱裁判**：固定 DeepSeek-R1 生成的优质清单，仅用 7B 初始策略冻结充当裁判时 IFEval 为 **73.83%**（较初始 73.89% 零提升）；将裁判换为 20B 与 120B 后，分数分别升至 **82.41%** 与 **84.00%**；
  - **强裁判也受制于差清单**：固定 20B / 120B 裁判，将清单从 7B 自生升级到 DeepSeek-R1 再到真实元数据约束，IFEval 依次从 **75.07% → 82.41% → 85.90%**（20B）与 **80.97% → 84.00% → 86.58%**（120B，对照规则 Oracle 87.20%）。
- **同源自裁判坍塌与反坍塌消融（Section 4.1 & 6.2）**：
  - **朴素自验证（400 steps）**：测量奖励持续虚高，真实 IFEval 从 **73.89% 崩塌至 55.1%（-18.8 pp）**；
  - **稳定化组件消融（100 steps，基线 73.89%，$\tau_+=0.75, \tau_-=0.375$）**：

| 自验证稳定配置 | IFEval (%) | 关键诊断 |
| :--- | :---: | :--- |
| Gold + $J=3$ 票 + $\lambda_p=0.5$ | 74.77 | 阻断坍塌，但重惩罚压伤真阳性 |
| 下调惩罚权重至 $\lambda_p=0.1$ | 75.56 | 减轻对正确样本的误压制（+0.79 pp） |
| 加入非对称保守 On-Policy Replay | 76.27 | 拉回在策略分布校准（+0.71 pp） |
| 提高逐条投票数 $J=3 \to J=8$ | **77.02** | 进一步压低单条判分与伪标签噪声（+0.75 pp） |

- **局限与边界**：
  1. **评测域与基座单一**：仅在 7B 单基座和可映射为规则约束的 IFEval 指令域验证，对高度主观的长文本、多轮协作或强整体审美任务（如 [EvalOpt](./evalopt.zh.md) 处理的幻灯片与网页设计）存在原子可分解性上限；
  2. **等权部分给分导致的目标漂移**：线性平均默认每条标准等权，易让漏掉核心约束的样本拿到虚高部分分（如漏作者仍得 0.8）；
  3. **自验证收敛幅度与外部锚定依赖**：Soft-SVeRL 仅验证至 100 steps（77.02% 仍远低于外部 20B/120B 裁判 500 steps 的 84–85%），且仍依赖外部 `Gold` 标注集锚定与强外部模型离线造清单。

## 2. 评测与验证机制

- **Checklist 验证的偏差–方差权衡定理（Proposition 1 & Theorem 1）**：
  - 设回答 $y$ 在 $K$ 条原子检查项上的真实满足向量为 $\mathbf{Y}^*(x,y) \in \{0,1\}^K$，严格全对目标 $S^* = \prod_{k=1}^K Y_k^*$，部分给分均值 $\bar{S}^* = \frac{1}{K}\sum_{k=1}^K Y_k^*$，定义**松弛间隙（Relaxation Gap）** $\Delta^* := \bar{S}^* - S^* \ge 0$。令整体裁判真阳/真阴率为 $(p, q)$（$\alpha = p+q-1$），逐条裁判为 $(p', q')$（$\alpha' = p'+q'-1$）。
  - **方差衰减（Proposition 1）**：在给定 $(x,y)$ 下各条判定 $J_1, \dots, J_K$ 条件独立时，平均清单奖励的条件方差上界为 $\mathrm{Var}(\bar{J}\mid x,y) \le \frac{1}{4K}$（整体裁判为 $O(1)$），梯度估计方差按 $1/K$ 衰减；若逐条判定存在正相关系统误差，该收益会被削弱。
  - **梯度 MSE 优于整体裁判的充分条件（Theorem 1）**：逐条梯度估计器 $g_{\mathrm{chk}}$ 较整体估计器 $g_{\mathrm{single}}$ 更接近理想严格目标梯度 $g^*$，当满足：
    1. 在真正全对样本（$S^* = 1$）上：$p' \ge p$（逐条灵敏度不低于整体裁判）；
    2. 在未全对样本（$S^* = 0$）上：

       $$\bigl(1 - q' + \alpha' \Delta^*(x,y)\bigr)^2 + \frac{1}{4K} \le 1 - q$$

  - **理论推论**：左侧偏差项 $(1-q' + \alpha'\Delta^*)^2$ 不随 $K$ 增大而消退；若拆解冗余放大了 $\Delta^*$，或逐条拒错特异性 $q'$ 下降，**单纯增加 Checklist 项数 $K$ 无法保证清单验证优于整体裁判**。
- **逐条多次投票与部分给分折扣聚合**：
  - 对候选解 $y$ 与单条检查项 $c_k$ 采样 $J$ 次二元裁决 $d_{kj} \in \{0,1\}$，计算经验赞成率 $\hat{p}_k(x,y) = \frac{1}{J}\sum_{j=1}^J d_{kj}$ 与阈值判定 $\rho_\phi(x,y,c_k) = \mathbf{1}[\hat{p}_k \ge \tau]$；
  - 标准 Soft-RLVR 计分为满足比例 $s_i = \frac{1}{K}\sum_{k=1}^K \rho_\phi(x,y,c_k)$；为压缩松弛间隙对严格全对目标的干扰，Soft-SVeRL 对未全对样本引入折扣因子 $\beta$：$R_i = \mathbf{1}[s_i=1] + \beta s_i \mathbf{1}[s_i<1]$。
- **同源自裁判 Always-Yes Collapse 机理与三重反坍塌机制**：
  - 当裁判与策略共享参数（$\phi = \theta$）时，朴素联合优化会因两条正反馈迅速崩塌为全票 Yes（$\hat{p}_k \approx 1$）：
    1. **相关先验（Correlated Priors）**：策略最常生成的输出恰好落入同源裁判最易过度自信误判为正确的区域，导致静态验证集上看似校准良好的裁判在策略当前分布上失效；
    2. **梯度耦合（Gradient Coupling）**：共享目标无法区分“真实改好回答”与“调松自身裁判标准”，优化器会走捷径抬高 Yes 概率。
  - 三项协同目标 $\mathcal{J}(\theta) = \mathcal{J}_{\mathrm{gen}}(\theta) + \lambda_v \mathcal{J}_{\mathrm{ver}}(\theta) - \lambda_p \mathcal{J}_{\mathrm{part}}(\theta)$ 从三方面封堵坍塌：
    1. **$J$ 次重复投票**：降低逐条方差，同时将 $\hat{p}_{ik}$ 用作在策略伪标签置信度；
    2. **Gold + 非对称保守 Replay 裁判校准（$\mathcal{J}_{\mathrm{ver}}$）**：用不可变外部 `Gold Buffer` 锚定客观口径，同时仅收录当前策略上高置信样本（$\hat{p}_{ik} \ge \tau_+ = 0.75$ 标正、$\hat{p}_{ik} \le \tau_- = 0.375$ 标负）进 `Replay Buffer`，丢弃中间灰区防止假阳自喂；
    3. **失败子集 Partition-Style Yes-Rate 惩罚（$-\lambda_p \mathcal{J}_{\mathrm{part}}$）**：源自 KL 正则最优策略对数配分函数梯度的有偏近似（Appendix A.5），精准筛选「未严格全对、但出现至少一票 Yes 的混合投票项」$\mathcal{S}(x) = \{(i,k) : \hat{p}_{ik} > 0 \land s_i < 1\}$ 压低其 Yes 率——刻意排除全对样本与全票 No 样本以免误伤真阳性，且完全复用计分期采样，零额外前向推理开销。

## 3. 对评价数据集（Judge）的可借鉴经验

- **以 Theorem 1 与四类拆解病灶约束原子 Rubric 设计**：逐条 Checklist 在裁判中等强度/高噪声时收益最大（+3.4 pp），但绝非条目越多越好；审查 Rubric 时须对照 Appendix A.3.4 的四类失败模式逐条排雷——① 欠拆解（多约束捆绑致归因失效）、② 过拆解（稀释硬约束并拉大 $\Delta^*$）、③ 伪标准（夹带题面未声明的主观偏好）、④ 漏约束（留出核心盲区）。
- **对严格交付场景施加部分给分折扣或硬门控**：若任务核心目标是全约束满足而非局部凑分，不要采用简单等权线性平均，应像 Soft-SVeRL 那样对未全对样本施加折扣因子 $\beta$（$R = \mathbf{1}[s=1] + \beta s \mathbf{1}[s<1]$），或把关键硬约束单列为失败即归零的前置门控。
- **坚持裁判与被测模型隔离，警惕分布内自偏好校准幻觉**：相关先验与梯度耦合表明，同源裁判即使在静态校准集上指标尚可，面对自身或同族输出仍会系统性放水；评测体系应将裁判与被测模型参数解耦，并在校准通过后冻结裁判版本。
- **裁判在策略增量微调必须配“外部 Gold 锚 + 非对称高置信筛选 + 受控反通胀”**：确需随分布演化校准裁判时，务必保留不可变外部金标准样本防漂移，用高 $\tau_+$ / 低 $\tau_-$ 非对称筛选自采样本，并对反通胀惩罚权重保持克制（如 $\lambda_p=0.1$ 优于 $0.5$，防压伤真阳性）。

### 对闭环与校准的延伸启示

- **调优停滞时先判定 Rubric-Bound 还是 Verifier-Bound**：迭代改进评测系统前，先做“固定清单换强裁判 vs 固定裁判换高质量清单”交叉诊断——若是清单漏约束或含伪标准，盲目升级裁判模型或增加投票数 $J$ 收效甚微；若是裁判本身灵敏度/特异性不达标（如弱模型冻结判分零增益），精修清单也无法补救。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 6）
- 论文：[arXiv:2605.28561 — Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards](https://arxiv.org/abs/2605.28561)
- 官方博客：[Cohere Research — Soft-SVeRL (2026-05-27)](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27)
- 官方发布动态：[X (@Cohere_Labs)](https://x.com/Cohere_Labs/status/2125269188172464243)
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2605.28561v1` HTML，含全部定理证明与附录 Prompt，并核对 Cohere 官方博客）。
