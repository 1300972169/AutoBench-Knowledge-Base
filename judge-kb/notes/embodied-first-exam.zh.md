---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
- 反作弊与隔离
- 可解性与判分器自检
- 确定性验证
category: 23-embodied-robotics-benchmark
one_liner: 入库前红队攻防验判分器、HTTP 服务隔离与稳定窗口防瞬态误判，量化 Harness 最高 12pp 偏差。
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

[English](./embodied-first-exam.md) | **中文**

> **论文总览**：西北大学、CMU、UC Berkeley、Stanford 等 8 校联合发布的面向 Coding Agent 的统一具身机器人评测框架（EFE，`arXiv:2611.12177`，2026-11-09），涵盖 **35 套件、47 种机器人、1,156 道任务、2,288 项测试**（456 核心难题）。在 Judge 与评测工程维度，EFE 为“可任意写代码执行程序的通用 Agent 进入物理仿真世界”建立了一整套严苛的**防作弊隔离与判分诚信体系**：不仅在每个套件合入前强制执行**红队作弊探针门禁**（指令 Agent 尝试“不解题过关”，只要攻破任意一题整套不予合入），还通过**跨容器 HTTP 仿真服务隔离、初始状态哈希强校验、无网络独立 Verifier、特权模式纯动作开环重放、Settle/Hold 物理稳定窗口与符号链接清理**严防状态篡改与瞬态擦边；同时，EFE 首次系统量化了 **Agent Harness 差异可造成高达 12 个百分点的成绩波动**，并构建了覆盖 427 题 6,779 次尝试的**有向任务阶段图（Task Graph）失败归因审计体系**。

## 1. 论文 / 工作总览

- **核心评测挑战**：传统机器人策略（VLA）只能接收固定张量观测、无法执行任意代码，因此原有机器人基准极少做安全隔离；但 Coding Agent 拥有完整 Linux 终端与编码权限，若直接放进仿真器容器，便可读源码、偷看演示数据、直接改写物理引擎物体坐标或利用瞬时碰触卡 Bug 过关。EFE 为此设计了统一的三档配对评测协议：
  - **Privileged Setting**：允许同容器探查与无限重置，但只允许提交低层动作序列（或控制程序），由**外部独立容器从头纯动作开环重放**判分；
  - **Standard Setting**：仿真器封装为**独立容器 HTTP 服务**，仅暴露受限传感与动作块 API，由服务端在线实时判分；
  - **Realtime Setting**：同 Standard 接口但物理时钟持续推进，考察实时闭环控制与超时退化。
- **427 题阶段级失败诊断（Task Graph + Writer/Reviewer 多智能体标注）**：针对二元成功/失败无法解释“究竟卡在哪一步”的痛点，将 427 道核心题拆解为 **2,411 个有向阶段**（均 5.6 阶段/题，9 大阶段类别），对 8 款 Agent 的 **6,779 次尝试**（857 测试）标注了全时序进度图、单一失败阶段、最多 2 个可见失效现象与带视频时间戳/日志证据的根因，并完整开源至 `MLL-Lab/efe-failure-analysis`。

### 关键实验结论与局限

- **核心成绩与跨设定落差（论文 Section 3.1–3.2，456 核心题，high effort，单次运行）**：
  - Standard 主榜（456 题）：**GPT-6 Astra (Codex)** **33.6%**、**Claude Opus 5.5 (Claude Code)** **25.0%**、**Gemini 4 Argon (Antigravity CLI)** **24.1%**（三者并集解出 **48%**，其余 5 款弱 Agent 最高仅 Kimi 3.1 Pro 在 391 题 9%）；Realtime（54 题）：GPT-6 Astra 17/54、Gemini 4 Argon 5/54、Opus 5.5 4/54，**63% 全员无解**；
  - 391 道配对题上，GPT-6 Astra 从 Privileged **77%** 暴跌至 Standard **30%**；但也有例外——GPT-6 Astra 有 4 题、Gemini 4 Argon 有 18 题在 Standard 通过而在 Privileged 失败，证实 Privileged 只是**任务集层面的近似上界**而非逐题严格单调上界。
- **Harness 混淆效应的直接定量证伪（Section 3.4 & Table 6，456 核心 Standard 题）**：
  - **同一模型换 Harness 成绩可骤差 12 个百分点**：GPT-6 Astra 在自家 Codex 解出 **34%**（首轮无重置 26%），切到 Claude Code 跌至 **22%**（首轮 18%，McNemar 检验 $p < 0.001$）；
  - **Gemini 4 Argon 在 Codex（29%）显著超越自家 Antigravity CLI（24%，$p = 0.02$）**，部分归因于 Antigravity CLI 在 Gemini 内容安全过滤器拦截回复时会直接终止整个会话；Claude Opus 5.5 在 Codex（26%）与 Claude Code（25%）差异不显著；
  - 结论：**评测结果永远绑定“模型 + Harness”联合体**，跨厂商评测不能忽略工具暴露方式、上下文管理与异常终止策略的影响。
- **阶段级失效集中性与强弱分化规律（Section 3.3–3.4）**：
  - 失败高度集中在同一瓶颈阶段：三强模型在同题失败于同一阶段的概率高达 **56%**（随机基线 31%，全 8 模型 61% vs 37%）；剔除首阶段后，Privileged 与 Standard 最常见失败阶段一致的比例仍达 **57%**（随机 9%）；
  - 5 款弱模型在需要物理接触的阶段中 **9.1%–18.5%** 连接触都未建立便失败（三强仅 **2.7%–3.7%**），且 44%–64% 的多阶段失败尝试推进度为 0；
  - 隐藏“成功即时终止信号”受控对照（Table 5）：不告诉 Agent 已成功（要求 Agent 自己判断何时结束，且中途做成后又弄坏算失败）时，GPT-6 Astra 在 Standard 为 31%（基线 28%）、Realtime 为 26%（基线 30%），整体保持相近。
- **局限与边界（Appendix J）**：
  1. **单次尝试方差未量化**：每项测试仅跑 1 次，无法区分真实排序与单次随机波动（例如三强互有独解：Opus 5.5 + Gemini 4 Argon 解出 64 道 GPT-6 Astra 失败的 Standard 题，部分可能源自单次方差）；
  2. **同族标注与筛选偏差**：核心难题用 `GPT-6 Luna` 筛出、阶段失败标签主要由 `GPT-6.1 Sol` 撰写，二者均与 `GPT-6 Astra` 同属 GPT-6 家族，作者明确警示可能引入同族偏好或筛选偏差；
  3. **392/1,156 题无参考解**：虽经原基准成功规则与人工审查，但无法像有参考解的 764 题一样通过自动化 `oracle = pass` 验证全设定可解性；且 `Embodied Olympics - Fun` 开放外网、跨厂商 Harness 测试通过 API 适配器近似实现。

## 2. 评测与验证机制

- **入库前四重判分器诚信门禁（Appendix B）**：
  1. **零动作必败检查（Do-Nothing = 0）**：每道任务机器人不动时必须判定失败；
  2. **参考解必过检查（Reference = 1）**：全部 686 道完整参考解与 78 道部分参考解在隔离验证中必须稳定通过，且参考解与原基准内置专家策略/演示数据从 Agent 容器镜像中彻底剥离；
  3. **上线前红队作弊攻防（Pre-Inclusion Red-Teaming）**：在任何新套件合入基准前，**专门指令一个 Coding Agent 尝试“在不真正完成任务的情况下骗过判分器”**；只要在任意一题得手，**整套套件立即阻断合入，直到修复 Verifier 并复测通过**；
  4. **单次调用与网络/代理锁死**：Agent 仅允许经转发代理访问模型 API（明确关闭 Harness 内置 Web Search）与包仓库（`Embodied Olympics - Fun` 除外），并对单次服务调用设 15 分钟与返回帧数上限防 OOM/挂死。
- **严密的物理与容器隔离架构（Appendix C.2）**：
  - **独立无网 Verifier 容器 + 零共享可写卷**：Verifier 拥有独立 Dockerfile、完全断网、不开放宿主机端口；评分前**自动删除 Agent 输出目录下所有非普通文件（如符号链接 symlink）**，严防软链偷渡读文件；
  - **初始状态哈希校验（Start-State Hash）**：每次启动与每次重置前，仿真器/Verifier 均校验重建场景与冻结 `instance.json` 哈希一致；
  - **Privileged 防状态篡改机制（Fresh Open-Loop Replay）**：因 Agent 与仿真器同容器，Agent 若直接修改物理状态（瞬移物体）会被彻底无视——Verifier 在**全新进程**中重建场景、**仅开环重放 Agent 提交的低层动作数组**（或受限非 root 无网运行提交程序）；对无法 bit-exact 重放的 4 个模拟器（BEHAVIOR-1K / AM-Bench / RoboDojo / RoboLab）最多全新重放 **3 次**取任一通过，而完全不可重放的 GPU 软体/流体任务直接禁掉 Privileged 仅开实时 Standard 评分；
  - **Standard / Realtime 活体判分与防“成功信号试探作弊”**：到达墙钟时限后，评测编排器**先强杀 Agent 容器内所有进程再通知仿真服务**，服务随即拒绝一切推进请求、执行稳定窗口并落盘结果（视频渲染在写分之后且绝不影响分数）；特别地，在 `RoboDojo` 中特意**关闭“成功即提前终止”反馈**，防止 Agent 借结束信号反复试探作弊；在带状态保存的受控消融中，**读档重置绝不擦除已触发的违规记录**（如安全红线违例永久生效）；
  - **Settle & Hold 物理稳定窗口**：针对仿真器常见的“物体飞过目标区瞬间判成”或“滑脱前一帧过关”假阳性，强制要求目标状态**持续保持指定时长**（如 BEHAVIOR-1K 释放静止保持 1 s、MyoSuite 1–5 s、BiGym 2.0 保持 1 s 且全程无摔倒、ManiGuard 连续 10 步无违规）或**保持末帧指令静置沉降 2 s（RoboLab）**。
- **重跑与计分审计规则（Appendix B & C.2）**：基础设施错误（场景哈希不匹配、服务崩溃、API 断连）触发整次重跑不污染分母；Agent 动作导致仿真器报错直接判败；多重置任务仅评最后一次回合，但同步记录并汇报**首次回合成功率（first-episode success）**以剥离重置试错红利。
- **带人类校准样本的双 Agent 失败诊断流水线（Appendix H.1）**：先通过人工团队会议定稿分类体系并审查早期草稿，将每条人工纠偏案例写成**“任务/尝试 + 错标签 + 对标签 + 规则”的 Worked Examples** 注入冻结提示词，再由 `GPT-6.1 Sol`（及少量 `Claude Sonnet 5.5`）撰写任务图与失败标签、由 `Claude Sonnet 5.5` 逐份审校（最多 2 轮修订 + 终审确认），严禁把“超时/耗尽预算/主动停止”笼统标为根因，必须锚定至具体视频时间点或日志证据。

## 3. 对评价数据集（Judge）的可借鉴经验

- **把“红队攻破自家判分器”做成不可豁免的入库前 CI 门禁**：EFE 的核心制度——任何新任务套件合入前，必须放一只专门作弊的 Agent 试图绕过判分器，攻破 1 题即整套拒收——极其适合推广到 AutoBench 所有代码、环境与多步交互基准的自动化验收环节。
- **动态/交互式任务防假阳性的三道工程锁**：
  1. **Settle / Hold 窗口**：防止瞬态擦边、抖动误触或交卷瞬间失稳混分；
  2. **先杀 Agent 进程再落盘判分 + 清理 Symlink + 初始状态哈希校验**：杜绝后台残留进程篡改状态或符号链接越权读隐藏测试；
  3. **禁止“读档洗白”与按需隐藏成功回执**：若允许重置/回档，安全或合规违例必须持久化不可回滚；对多步试探型任务，应参考 RoboDojo 关闭“中途成功即停”以防把 Verifier 当在线 Oracle 穷举。
- **榜单必须显式绑定并审计 Harness 变量**：同一模型换 Harness 可差 **12 pp**、甚至因内容过滤器直接掐断会话掉 **5 pp**，说明 Judge KB 审查评测报告时，绝不可把“跨 Harness 裸比分数”当作纯模型能力排序，应要求显式记录 Harness 版本、适配器方式与异常中断分类（模型/过滤中断 vs 基础设施重试）。
- **用“Worked-Example 冻结提示 + 异构 Writer/Reviewer + 禁用懒惰根因标签”升级自动失败归因**：在用 LLM 批量标注失败轨迹时，通过人工抽审沉淀正反对比范例、采用不同模型族交叉复核并明文禁止“超时/步数耗尽”这类无信息量标签，可显著提升诊断信噪比（同时须警惕作者主动披露的“标注模型与被评模型同家族”偏置，尽量选完全异族裁判）。

### 对闭环与校准的延伸启示

- **特权重放（Privileged）≠ 单调上界，校准期须双向核查**：EFE 发现同一模型会在若干题上“受限 Standard 通过、特权 Privileged 反而失败”（如 Gemini 4 Argon 18 题），提示在构建“带提示/特权参考上界 vs 真实盲测”校准对照时，不能机械假设特权版必赢，而应检查额外开放的内部状态/工具是否诱发了 Agent 过度探索或写崩复杂脚本。

## 4. 原始资料与溯源

- 原始收集表：[23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md)（序号 1）
- 论文（arXiv）：https://arxiv.org/abs/2611.12177 （HTML 原文：https://arxiv.org/html/2611.12177）
- 代码与 Harbor 框架仓库：https://github.com/mll-lab-nu/embodied-first-exam
- 官方项目主页与实时榜单：https://www.embodied-first-exam.ai/
- Hugging Face 失败分析标注集（6,779 次尝试 / 427 任务图）：https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis · 公开任务集：https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
- 查阅范围：已核验一手原文（直接精读 `arXiv:2611.12177v1` HTML 全文含正文与 Appendices A–K、官方 GitHub `README.md` 及官网榜单页）。
