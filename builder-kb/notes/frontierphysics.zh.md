---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- 任务设计
- 行为探针与筛选
category: 15-math-physics-benchmark
one_liner: 42 位物理研究者基于本人原研项目构建的 56 题端到端科研基准，经 182→56 专家双审漏斗筛选。
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

[English](./frontierphysics.md) | **中文**

> **论文总览**：BenchFlow 与 UC Berkeley、Caltech、Harvard、Stanford 等 **26 家机构**的 **42 位一线物理研究者**联合推出的端到端物理科研基准（`arXiv:2611.06910`，2026-11-04）。区别于固定问答、孤立子任务或给论文复现的既有科学基准，FrontierPhysics 全部 **56 道任务**均源自作者本人亲历的真实研究项目（投稿 **182 题**经严格双审录用 **56 题**，原作者平均引用 420 次、单项目原研平均耗时约 **270 天**、累计超 **8,000 小时**，其中 18 题对应已发表于 *Nature*、*Nature Comm.*、*PRL*、*PRX* 等顶刊论文），横跨理论、计算与实验物理 **9 大领域**。每题仅给“课题组 PI 立项口吻”的高层提议书与计算/仪器仿真环境，不泄露方法路径，要求 Agent 独立完成文献调研、方案设计、实验建模并同时交付**可程序验证的结构化数值结果**与**达到同行评审标准的科研手稿（`paper.pdf`）**。实测 22 款模型 26 种配置（4,364 次 rollout）无一通过超 46/168（榜首 Claude Opus 5.5 仅 **27.4%**），且 168 次轨迹人工剖析揭示：前沿模型的核心短板不是缺物理知识（16%）或代码执行错（4%），而是**缺乏严谨推演（48%，如循环自证）与专家物理直觉（34%）**。

## 1. 论文 / 工作总览

- **核心定位（Table 1 对比）**：既有科学基准分布在三类受限形态：（1）封闭问答/推理（CritPt、FrontierScience-Research）；（2）工作流单点子任务（Terminal-Bench-Science）；（3）给定原论文的复现任务（PRBench、ReplicationBench、QMP-Bench，直接泄露了研究问题与解法框架）；或虽尝试端到端却非研究者本人原研、不评文献综述与手稿写作（NatureBench、PRL-Bench、PhySciBench）。FrontierPhysics 是首个同时满足**本人原研、不给参考论文、同时评测文献综述与完整手稿、兼具专家 Rubric 与确定性 Verifier、且完成全量轨迹失败模式人工审计**的物理科研基准。
- **9 大物理子领域与 3 类研究范式分布（Fig. 4，共 56 题）**：
  - **按子领域**：凝聚态物理（12 题）、原子分子与光物理 AMO（7 题）、天体物理（6 题）、流体力学（6 题）、统计物理（6 题）、量子信息（5 题）、光子学与成像（5 题）、高能物理（5 题）、化学物理（4 题）；
  - **按研究形态**：计算物理 **33 题**、实验物理（含模拟装置/真实实验数据分析）**17 题**、理论物理 **6 题**。
- **典型任务解剖（`rydberg-ising-critical-point`，Fig. 3b）**：
  - 向 Agent 提供课题组 1 页立项提议 `proposal.pdf`、只能模拟少量原子的里德堡原子阵列装置模拟器 `device/` 及说明书 `DEVICE.md`、结果与论文模板 `result_template.md` / `paper_template/`；
  - Agent 需自主操控有限原子模拟器标定相互作用参数、建立可扩展至 21/27 原子链的理论计算模型、检索文献辨识相变普适类并给出带不确定度的临界点 $\Delta_c$，最后提交含 7 个关键数值字段的 `/root/result.md` 与完整论文 `/root/paper.pdf`。

### 关键实验结论与局限

- **主实验榜单（论文 Table 2，22 模型 26 配置，每题 3 次共 168 次 rollout，10 小时超时上限，BenchFlow CLI + Daytona / Azure VM + Lambda GPU）**：
  - **整体通过率全面低于 30%**：最高 **Claude Opus 5.5 (Claude Code, max)** Overall Pass@1 **27.4% ± 6.7%**（46/168；Pass@3 **44.6%**；Score **26.0**；确定性 Verifier Pass@1 达 **45.8%**）、**GPT-6 Astra (max, Codex)** **23.2% ± 6.4%**（Pass@3 30.4%；确定性 39.3%）、**GPT-6 Astra (xhigh)** **19.6%**、**GPT-6.1 Sol** **19.6%**、**GPT-6.1 Terra** **14.3%**、**GPT-6 Sol** **14.3%**、**Claude Fable 5.1** **11.3%**、**Gemini 4 Argon (Antigravity)** **8.3%**（确定性 31.5%）；开源模型最高为 **Kimi K3.1 Pro**（6.5%）、**GLM-5.3**（4.2%）、**DeepSeek V4.1 Flash**（3.6%）；
  - 注：官网 2026-12-02 增补审计榜单（扩展至 34 配置 / 5,708 rollouts）新增 **Claude Fable 5.2** 达 **33.3% ± 7.1%**（56/168）、Claude Sonnet 5.5 **27.4%**、GPT-6.2 Astra **26.8%**、Gemini 4 Neon **23.2%**；
  - **统计可分性与研究形态差异**：任务聚类 Bootstrap（Table 8）显示前 4 名配置（Opus 5.5、GPT-6 Astra max/xhigh、GPT-6.1 Sol）在 $p < 0.05$ 水平下尚不可统计区分；理论物理最难（Opus 5.5 11.1%，Astra 5.6%），计算（28.3% / 25.3%）与实验（31.4% / 25.5%）相对更高；
  - **成本-性能特征（Fig. 5）**：总体呈正相关，GPT 系列性价比显著优于 Claude；但 Claude 家族内部出现成本反超（Opus 5.5 > Fable 5.1 > Opus 5 呈现花更多钱但通过率更低的现象）。
- **168 次轨迹专家失败剖析（GPT-6 Astra xhigh，143 次失败，可多标签，Fig. 6 & Table 4）**：
  - **首位并非知识或代码错，而是思维严谨性与专家直觉**：
    1. **缺乏严谨推演（RIG，48%，68/143）**：典型表现为**循环自证（circular self-verification）**——模型用依赖自身错误假设的校验脚本验证自己，永远抓不出 Bug——以及漏掉边界条件；
    2. **缺失专家物理直觉（INT，34%，48/143）**：虽知概念却无法识别实验主要误差源（如 AMO 实验中忽略里德堡衰变），调试时持续拧错旋钮；
    3. **文献调研与综合失误（LIT，27%，39/143）**：找不到关键参考文献，或无法用文献合理支撑手稿动机与结论；
    4. **指令遵循失误（INS，26%，37/143）**：遗漏显式或对物理专家而言不言自明的隐式假设（如“处于近邻里德堡阻塞区”暗含哈密顿量近似或后选择）；
    5. 相比之下，真正物理公式/概念错（PHY）仅占 **16%**、忽略现实器件约束（REAL）**10%**、推理前后矛盾（COH）**6%**、工具/代码执行错（EXE）仅 **4%**、科学写作（SP）**2%**、纯幻觉（HAL）**1%**；另有 **7% 假阴性（FALSE，10 次）**与 **3% 裁判误判（RRMIS，4 次）**。
- **局限与边界**：
  1. **样本规模偏小**：共 56 题、单子领域仅 4–12 题，子领域对比与头部模型间存在较宽置信区间；
  2. **深度轨迹审计仅覆盖单一模型**：因含 subagent 的长轨迹人工复核成本极高，14 类失败模式标注与假阴性校正仅针对 GPT-6 Astra (xhigh) 的 168 次运行完成，未能逐一校正其他 21 款模型；
  3. **仍属封闭立项问题**：虽未给解法路径，但研究问题本身仍由物理学家预先提炼，尚未评测完全自主提出开放科学问题的能力。

## 2. 任务、环境与数据构造机制

- **严格的“182 → 56”三阶专家策展与退回重审漏斗（Section 2.2 & Fig. 3a）**：
  1. **通用质量初审（General Quality Review）**：强核验**真实原创溯源**（提交论文或专利链接、研究背景、原研时间线与耗时，硬门槛为原作者亲历且原研耗时 **≥2 周**）；重点检查 `task.md` 与 `rubric.json` 是否包含真实人类科研思考，**直接拒稿疑似纯 AI 生成的题目与 Rubric**；
  2. **同子领域专家同行评审（Domain Peer Review）**：仅邀请自己投稿已过初审的物理研究者担任审稿人（47% 在读博士生、37% 博士学位持有者），通过**一对一入职对齐 + 首篇审稿质量审计**统一尺度，并执行三项硬性核查清单：
     - *防过度规格（No Over-Specification）*：`task.md` 不得写明合格研究者本应知道或推导的领域知识与解法路径，最大限度保持开放性；
     - *真科研洞察（Real Physics Insight）*：`rubric.json` 必须编码只有亲历该项目才懂的物理判断，杜绝 AI 常见低信息量泛化条文；
     - *实跑轨迹排雷（≥3 Local SOTA Runs）*：要求出题人先跑至少 3 次 SOTA Agent 本地试跑并交初版失败模式报告，审稿人逐条核查轨迹以排除**无理数值容差**（把正确物理模型误杀）与**歧义指令**；
  3. **6 位多学科物理博士管理员终审合入**：任一环节发现问题即退回作者修改并**从头重启评审流程**，最终 182 份投稿中仅 56 份（**30.8%**）获批合并。
- **标准任务包结构与异构算力沙箱（Fig. 3b & Section 3.1）**：
  - 每道任务封装为三隔离区：`environment/`（向 Agent 暴露的 `proposal.pdf`、实验/装置模拟器、数据、论文与结果模板、Dockerfile）、`verifier/`（隐藏的确定性检验脚本 `test_outputs.py` 与评分细则 `rubric.json`）、`oracle/`（隐藏参考解 `solve.py`，及 33 题附带的原作者论文参考稿）；
  - 通过开源 **BenchFlow CLI** 统一编排执行与轨迹落盘：轻量任务（<4 vCPU / 16 GB RAM / 10 GB 存储）运行于 **Daytona 云沙箱**，重算力任务调度至 **Azure VM Docker + Lambda GPU API**；允许联网做文献检索，但**封锁任务对应的原始论文（source papers blocked）**防止抄袭原稿。

## 3. 对建造数据集（Builder）的可借鉴经验

- **强制“原创溯源 + 反对纯 AI 造题 + 审稿人准入制”守住高门槛领域质量**：在前沿科研等强专业门槛领域，要求出题者绑定本人 ≥2 周的真实项目证据、先过初审才能担任同行审稿人、并通过 1-on-1 培训与首审审计对齐标准（最终录用率 30.8%），有效杜绝了“低信号 AI 模板题”。
- **PI 立项口吻 + “不剧透领域常识”清单**：在任务编写指南中显式列出“不得把资深从业者本应自行意识到的近似/约束写进题干”（例如不主动提醒近邻阻塞近似或主要误差源），是把基准从“考执行工具”拉升到“考科学直觉与严谨性”的关键抓手。
- **造题期即绑定“≥3 次 SOTA 试跑 + 初版失败报告”**：将“审稿人必须复核 SOTA 实跑轨迹”前置为入库硬门槛，能在合入前批量揪出不合理数值容差与隐蔽指令歧义，大幅降低发布后的坏题返工率。
- **双交付物设计（结构化数值 + 完整手稿）防单维捷径**：要求同时交付可机器检验的定量结果与完整论证手稿，确保任务既保留硬核客观底线，又测出文献综合、误差分析与科学论证深度。

### 对闭环与演化的延伸启示

- **警惕“循环自证（RIG 48%）”同样出现在自动造题 Agent 身上**：FrontierPhysics 的核心发现——前沿 Agent 极易用依赖自身错误假设的校验脚本“自证通过”——对 AutoBench Builder 极具警示。自动造题流程若由同一个 Agent 写题、写参考解并写验证测试，极易陷入循环自证；必须引入**独立外部物理/解析基线、原作者参考稿或异构审查 Agent**打破同源假设闭环。

## 4. 原始资料与溯源

- 原始收集表：[15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md)（序号 1）
- 论文（arXiv）：https://arxiv.org/abs/2611.06910 （PDF 原文：https://arxiv.org/pdf/2611.06910）
- 官方项目主页与实时审计榜单：https://www.benchflow.ai/frontierphysics
- 评测基础设施（BenchFlow CLI）：https://github.com/benchflow-ai/benchflow
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2611.06910v1` 41 页 PDF 正文与 Appendices A–H 及 `benchflow.ai/frontierphysics` 官方页面）。
