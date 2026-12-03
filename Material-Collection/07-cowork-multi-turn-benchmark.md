# 7. Cowork & Multi-Turn Interaction Benchmarks

See [Material-Collection/README.md](./README.md) ([中文](./README.zh.md)) for inclusion criteria and submission guidelines.

## Entries

| # | Benchmark / Work | Paper | Tech Blog | X / Social | Hugging Face | GitHub | Contributor | Notes |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents | https://arxiv.org/abs/2610.24960 | https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1 | - | - | https://github.com/HKUST-KnowComp/CoworkEnv | 周雷竣 | 群内前期分享汇总 |
| 2 | EvoCowork: A Benchmark for Real-World Office Tasks | https://arxiv.org/abs/2610.14828 | - | - | - | https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark | 周雷竣 | 群内前期分享汇总（240 项 PPT/Word/Excel/跨文档任务，含原子 Rubric 与确定性 Judge） |
| 3 | FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work | https://arxiv.org/abs/2611.41685 | - | - | - | https://github.com/nf202/FrontierCowork | 周雷竣 | 群内前期分享汇总（涵盖 Office/沟通/科研/工程/商业/媒体设计 6 大领域共 120 项 Harbor 专业协同任务） |
| 4 | OmegaUse-OfficeVal | [论文](https://arxiv.org/abs/2607.27155) | [项目页与榜单](https://omegause-officeval.github.io/) | | [数据集](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal) | [评测代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) | ckd777 | 百度发布的长流程办公评测，包含 100 项经脱敏的真实办公需求，人工完成每项任务平均耗时 2.32 小时。评分程序按细则检查最终交付文件，同时报告按人工工时和任务估价加权的质量得分。 |
| 5 | SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations | https://arxiv.org/abs/2611.20218 | https://tokenwave-ai.github.io/swe-cowork-page | - | https://huggingface.co/datasets/Tokenwave-AI/swe-cowork | https://github.com/TokenWave-AI/swe-cowork-bench | 周雷竣 | TokenWave AI 推出的组织级协同软件工程基准（101 真实仓库、11 语言、12 领域，每题配 26 位规则受控数字同事与看板/文档/聊天/MR/CI 历史，私有 F2P/P2P 测契约并设 Oracle-Spec 成对对照；头部模型 F2P ~63% 但整题通过率不足 8%，31% 自报完成需求实测失败）。 |
