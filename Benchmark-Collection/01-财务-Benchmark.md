# 1. 财务 Benchmark

- **数量要求**：2 – 5 篇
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

| 序号 | Benchmark 名称 | 论文链接 | Tech blog 的链接 | X 上介绍工作的链接 | Hugging Face 链接 | benchmark 的 GitHub 仓库链接 | 认领人 | 备注 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | BizFinBench.v2 | [论文](https://arxiv.org/abs/2601.06401) | [项目主页](https://hithink-research.github.io/BizFinBench.v2/) | — | [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2) | [代码](https://github.com/HiThink-Research/BizFinBench.v2) | Late1y Zhang | 同花顺HiThink Research与上海财经大学团队，2026年发布。28,860条中英问答，覆盖信息溯源、多轮理解、财务计算、事件逻辑、财报分析等，另有在线资产配置。采用规则指标，提供本地及API评测入口，可为AutoBench的业务分类和可验证评分提供参考。数据标记CC BY-NC 4.0并附研究用途说明；多业务覆盖不等于每题贯穿完整工作流。 |
| 2 | FinMathBench | — | — | — | — | [代码与公式资源](https://github.com/ant-research/FinMathBench) | Late1y Zhang | ant-research发布的金融数学benchmark相关生成工具。提供公式库、参数随机化、单/多公式组合、约束及可计算性验证，输出问题与答案。适合AutoBench借鉴公式驱动生成和参考答案构建。已核实Java生成器、公式Excel和样例入口；不将其等同于已验证的全量论文数据及完整评测框架。 |
| 3 | BankerToolBench | [论文](https://arxiv.org/abs/2604.11304) | — | — | [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench) | [代码](https://github.com/Handshake-AI-Research/bankertoolbench) | Late1y Zhang | Handshake AI与502位投行从业者合作构建；不代表参与者所在银行官方发布。当前v1.1有100项端到端投行任务，交付Excel模型、演示文稿和报告。公开工具数据、Harbor适配与专家rubric，适合参考完整业务任务和交付物验证；评分仍依赖模型裁判，非纯规则。论文结果为v1.0，应固定版本；需Docker、模型API及较大磁盘空间。 |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
