# 19. Auto Benchmark 相关工作（可重复认领）

- **数量要求**：每人 2 – 5 篇
- **截止时间**：12月3日
- **提交方式**：通过提交 PR 的方式合到本仓库来进行提交
- **Benchmark 的质量和论文要求**（满足其一即可）：
  - 高引用、高影响力
  - 知名团队、大厂发布的 benchmark
  - LLM tech report 里常用的评测 benchmark
- **提交内容**（以下至少有一项）：
  1. 论文链接
  2. Tech blog 的链接
  3. X 上介绍工作的链接
  4. Hugging Face 链接
  5. benchmark 的 GitHub 仓库链接

## 提交列表

| 序号 | 论文 / 工作名称 | 论文链接 | Tech blog 的链接 | X 上介绍工作的链接 | Hugging Face 链接 | benchmark 的 GitHub 仓库链接 | 认领人 | 备注 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | AutoBenchmark: benchmark creation & the role of humans (Meta RAM) | - | https://facebookresearch.github.io/RAM/blogs/autobench/ | - | - | https://github.com/facebookresearch/RAM | 周雷竣 | 群内前期分享汇总 |
| 2 | metabench: A Sparse Benchmark of Reasoning and Knowledge in LLMs | https://arxiv.org/abs/2407.12844 | - | - | https://huggingface.co/datasets/metabench/metabench | https://github.com/kipgparker/metabench | 周雷竣 | 群内前期分享汇总 |
| 3 | gbench (Google DeepMind) | - | - | - | - | https://github.com/google-deepmind/gbench | 周雷竣 | 群内前期分享汇总 |
| 4 | EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments | - | https://envaudit.shreshthrajan.com | https://x.com/shreshthrajan/status/2125319665081532500 | - | - | 周雷竣 | 群内前期分享汇总 |
| 5 | 大bench时代生存指南：如何从 Agent 使用轨迹造出 Terminal-Bench 级别题目 | - | - | https://x.com/JamesZhu1102/status/2126350662892138733 | - | - | 周雷竣 | 群内前期分享汇总 |
| 6 | Soft-SVeRL: Self-Verified RL with Soft Rewards (Checklist Rewards) | https://arxiv.org/abs/2605.28561 | https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27 | https://x.com/Cohere_Labs/status/2125269188172464243 | - | - | 周雷竣 | 群内前期分享汇总 |
| 7 | BenchHarness: Benchmark Everything Everywhere All at Once | https://arxiv.org/abs/2606.06462 | - | - | - | https://github.com/Shiyun-x/Benchmark-Agent | 周雷竣 | 群内前期分享汇总 |
| 8 | EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt) | https://arxiv.org/abs/2612.02431 | https://microsoft.github.io/EvalOpt/ | - | - | https://github.com/microsoft/EvalOpt | 周雷竣 | EnvOpt 同系列姊妹篇（基于人类偏好与分歧采样自动进化 Evaluator） |
| 9 | TraceDance: An Automated System for Building Agent Behavior Benchmarks from Real-World Agent Deployment Traces | https://arxiv.org/abs/2609.33295 | - | - | https://huggingface.co/papers/2609.33295 | https://github.com/ZhishanQ/TraceDance | 王殿云 | ICLR 2027 在审高分（均分 3.00）；从 25.2 万条真实线上部署轨迹自动挖掘智能体失败模式，在关键决策点单步切片构建 107 个可执行行为基准。 |
| 10 | SPADE: Self-Play in Adaptive Synthetic Executable Environments | https://arxiv.org/abs/2608.19197 | - | - | - | - | 王殿云 | arXiv 2026.08；通过“特权提示后悔值（Regret）”自博弈自动编写 OpenAI Gym 可执行状态机环境与校验器，形成可解且高难的 RSI 数据飞轮。 |
| 11 | SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents | https://openreview.net/forum?id=JtQbtZVoHo | - | - | - | - | 王殿云 | ICLR 2027 在审高分（均分 3.00）；利用开源仓库代码属性图（CPG）定位待测编程智能体薄弱子图，靶向合成带单元测试验证的任务集。 |
| 12 | VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents | https://arxiv.org/abs/2610.28679 | https://verifierbench.github.io/ | - | https://huggingface.co/datasets/Catherine1213/VerifierBench | - | 王殿云 | arXiv 2026.10；评测“自动生成可执行判分器”可靠性的元基准（覆盖 6 大基准 222 题，揭示 19 个模型自写验证器平衡准确率仅 10.6%–62.1% 的假阴性瓶颈）。 |
