---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
- 沙箱与 Runtime
- 难度与抗饱和
category: 23-embodied-robotics-benchmark
one_liner: 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身统一框架，以三档物理约束评测编码智能体控制边界。
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

[English](./embodied-first-exam.md) | **中文**

> **论文总览**：西北大学、CMU、UC Berkeley、Stanford 等 8 校联合推出的面向 Coding Agent 的统一具身机器人评测框架（EFE，`arXiv:2611.12177`，2026-11-09），涵盖 **35 个仿真套件**（**9 个全新自建** + **26 个既有基准适配**）、**47 种机器人本体**（9 大构型）、**1,156 道任务**与 **2,288 项测试**（精选 **456 题 / 901 测试**作为核心难题集）。EFE 基于 **Harbor 容器框架**打破既有机器人基准绑死视觉运动策略（VLA）输入输出的局限，允许未修改的通用 Coding Agent 自主选择三种控制范式（**直接控制 / 写代码控制 / 训练策略控制**），并在同一初始场景与成功准则下成对设置 **Privileged（特权上界）**、**Standard（真实传感器无重置）** 与 **Realtime（实时推进不等待）** 三种物理约束环境。核心发现极具冲击力：最强系统 GPT-6 Astra (Codex) 在 391 道配对核心题上 Privileged 达 **77%**，但切到 Standard 骤降至 **30%**（全 456 题 **33.6%**），Realtime 更有 **63%** 全员无解；受控消融证明**允许重置与状态保存（28%→53%）比提供精确物体状态（28%→45%）更能弥合落差**，尤其在精密对准阶段。

## 1. 论文 / 工作总览

- **核心问题**：随着通用 Coding Agent 开始以“直接输出动作 / 编写规划与控制代码 / 在仿真中训练策略”三种方式操控机器人，现有视觉运动策略基准（绑定固定观测-动作接口）与纯数字编程基准（无真实物理传感器、不可逆动作与实时时间流约束）均无法刻画其进入物理世界前的真实能力边界。
- **三大设计支柱**：
  1. **超越抓放（Pick-and-Place）的多元任务覆盖**：除适配 26 个既有机器人基准（745 题，其中 618 题集中于单臂/双臂/移动操作）外，新建 **9 个高难度套件（411 题）**，分为三组：
     - *富接触与柔性体/多部件精密操作*：`RoboARC`（106 题：解绳结、穿绳、拆环、绕线不碰电流环、IKEA 家具拼装）、`DexHandExam`（30 题：灵巧手翻书、拧瓶盖、插 USB，纯接触与重力驱动）、`RoboPaint`（43 题：笔刷绘画与书法）；
     - *动态物体与对抗时序控制*：`RoboDynamicExam`（25 题：接抛球、冰球击打）、`Embodied Olympics - Fun`（79 题：人形机器人竞技项目如带球绕桩/连续头球）、`Embodied Olympics - Match`（14 题：乒乓球/羽毛球/足球/桌上足球/击剑完整对战）；
     - *视觉目标、物理安全与 Sim-to-Sim 动力学辨识*：`iSpatialGym`（12 题：仅给目标头戴相机图像）、`Embodied Safety Exam`（72 题：配对危险与良性指令，按物理仿真结果判安全拒答/执行）、`RoboEngineer`（30 题：名义仿真调参后部署至隐藏异构动力学仿真器并依反馈迭代）。
  2. **三档配对物理约束协议（<task–setting> 成对测试）**：同一任务共享冻结初始场景、成功判定规则与墙钟时间上限，仅改变可观测性、重置权与时间流：
     - **Privileged Setting**：Agent 与仿真器同容器，可读全量物体精确状态且无限重置，提交低层动作轨迹（或控制程序），由独立容器重放判分——充当能力近似上界并可用于搜索 Oracle 训练数据；
     - **Standard Setting**：仿真器作为独立容器 HTTP 服务运行，Agent 仅能通过客户端获取本体感知与标定 RGB-D 图像并下发动作块，请求间隔仿真暂停，默认禁止重置（仅 9 个套件授予 3–50 次有限重置预算）；
     - **Realtime Setting**：与 Standard 同接口，但自首次推进物理起仿真按固定倍速 $1/S$（默认 $S=1$）实时持续推进，不等待模型思考，迫使 Agent 写后台闭环控制程序（目前覆盖 54 道动态核心题）。
  3. **统一无改 Harness 基础设施与控制范式自由**：单命令驱动不同模型+Harness（Codex / Claude Code / Antigravity CLI / DeepSeek Harness），Agent 自主决定用 **Direct control**、**Code to control**（开环/闭环/参数搜索）还是 **Train a policy**。

### 关键实验结论与局限

- **8 款 Coding Agent 在 456 道核心难题上的主结果（论文 Section 3.1 & Appendix D，每测 1 次，high effort）**：
  - **三大领跑者大幅断层**：在 456 道 Standard 核心题上，**GPT-6 Astra (Codex)** 解出 **33.6%**、**Claude Opus 5.5 (Claude Code)** **25.0%**、**Gemini 4 Argon (Antigravity CLI)** **24.1%**（三者合并解出 **48%**，其余 5 款弱 Agent 最高仅 Kimi 3.1 Pro 在 391 题上 9%，且 93%–100% 解出题已被前三覆盖）；在 54 道 Realtime 题上，GPT-6 Astra 解 23 Standard / 17 Realtime、Gemini 4 Argon 15 / 5、Opus 5.5 10 / 4，**63% 的 Realtime 题全员无解**（同 54 题 Standard 为 50%）；
  - 注：官网持续更新榜单（截至 2026-11-24，扩展至 481 核心题）新增 **GPT-6.2 Astra**（54%）与 **Claude Fable 5.2**（47%）；
  - **成本特征**：Standard 设定下 GPT-6 Astra 均耗 **\$27.1/次**（约为 Opus 5.5 或 Gemini 4 Argon 的 4 倍）；且所有 Agent 的**失败尝试中位成本均高于成功尝试**。
- **Privileged → Standard 断崖下跌的受控归因（Section 3.2，GPT-6 Astra 于 391 题）**：
  - 基线 Standard **28%** → 加精确物体状态查询 **45%** → 加无限重置与状态存读（save/load state）**53%**（其中 66% 的成功源自从保存点重来，省去重跑前半程）→ 两者同时加 **68%**（对比 Privileged **77%**）；
  - **精密阶段 vs 粗略阶段**：进入 Standard 后，需紧配合/目标位姿/动目标接触的**精密阶段失效率暴涨 +24 至 +46 pp**（如装配 34%→80%），粗略阶段仅涨 +1 至 +20 pp；针对精密阶段失败，加状态查询仅挽救 **21%**（几乎等同无成功信号重跑基线 19%），而加重置可挽救 **36%**（31/33 次成功依赖重置/读档）。
- **控制范式随资源与环境自动切换（Section 3.5，1,489 次采样分析）**：
  - 仿真暂停等待的 Standard 设定中，**61%** 尝试采用“看一帧发一段”的**直接控制**；有全状态的 Privileged 中 **82%** 写控制程序；时间不停的 Realtime 中 **97%** 写程序（82% 后台闭环）；
  - **硬件资源直接决定范式胜负**：在双足足球赛（Embodied Olympics - Match）中，给 GPU + RL 库与训练示例时 10/12 次 Standard 与 7/8 次 Realtime 尝试训练了 RL 策略，且**所有胜局全部来自训练出的策略**（GPT-6 Astra 凭 RL 策略 10–8 取胜）；无 GPU 的 CPU 版所有模型手写步态，全部落败（0 胜，GPT-6 Astra 3–13 落败）。
- **真机初步验证（Appendix I）**：将同一套 Standard 风格的传感器/离散指令接口接到真实机械臂玩电流急急棒（8 次连续尝试），GPT-6 Astra 后 4 轮平均进度达 93.8%（第 7、8 轮 100% 通关），Opus 5.5 达 62.5%，排序与仿真 Standard 一致。
- **局限与边界（Appendix J）**：
  1. 每测试仅跑 **1 次**，未拆分模型能力与单次运行方差；
  2. 核心集用 `GPT-6 Luna` 预筛剔除简单题，可能对同族 `GPT-6 Astra` 引入系统性负向抽样偏差；
  3. 1,156 题中仍有 **392 题无参考解**（仅靠原基准成功规则与人工审查），无法严格证明每题在所有设定下皆可解；
  4. `Embodied Olympics - Fun` 开放了外网，且改编自公开基准的 26 个套件存在预训练记忆潜在影响；主体结果仍在仿真器中。

## 2. 任务、环境与数据构造机制

- **Harbor 标准化多容器封装（Appendix A & C）**：
  - 每道任务严格按 Harbor 目录结构封装：`instruction.md`（声明目标、坐标系、单位、动作布局、客户端用法、重置预算及不可推断惯例）、`task.toml`（时间上限 30 min–4 h、CPU 2–16 核、内存 4–39 GiB、GPU 显存与磁盘限额、元数据）、`environment/`（Agent 工作区 `Dockerfile` + 多容器 `docker-compose.yaml` + **冻结场景 `instance.json` 及哈希校验**）、`tests/`（独立无网 Verifier 容器）与 `solution/solve.sh`（686 题完整参考解 + 78 题部分参考解）；所有基础镜像锁死固定 Tag/Digest，保障跨机完全一致。
- **跨 5 大物理引擎的“Simulator-as-a-Service”HTTP 解耦架构（Appendix C.1 & C.3）**：
  - 统一接入 **MuJoCo**（主引擎，含 robosuite/dm_control/MyoSuite）、**NVIDIA Isaac Sim / Isaac Lab / OmniGibson（PhysX）**、**SAPIEN 3 / ManiSkill 3**、**Genesis** 以及带实飞数据拟合空气动力学/风场模型的 **MuJoCo + Learned Dynamics**，覆盖刚体、GPU 软体布料/绳索、液体粒子与肌骨驱动；
  - 在 Standard / Realtime 中将仿真器抽离为独立容器 HTTP 服务，只暴露 4 类受控接口（机器人规格、观测/推进、动作块执行并返回视频、可选正逆运动学与有限重置），**彻底隐藏物体位姿、分割图、场景文件、随机种子与成功规则**，并把图像以二进制返给 Agent 代码本地处理而非硬塞进 LLM 上下文。
- **物理真实性硬规约与非确定性分流（Appendix C.3）**：
  - 自建套件严禁使用“磁吸刚性附着（rigid grasp cheats）”或瞬移速度，强制采用实测厂商电机力矩-速度曲线与转子惯量（必要放宽上限 ≤1.5–2× 并明示），如 DexHandExam 全靠接触摩擦与重力，RoboARC 家具拼装仅靠手指摩擦力；
  - 构造阶段实测动作轨迹重放确定性：若某任务因 GPU 软体/流体物理无法在重放中稳定复现（如 RoboDojo 布料与液体），**自动将其限制为仅提供实时评分的 Standard Setting**，避免假性 Privileged 噪声。
- **既有基准迁移防泄漏清洗**：适配 26 个公开机器人基准时，冻结初始场景、在必要时收紧成功判定并**彻底删除原基准内置专家策略与演示数据**，防止 Coding Agent 直接读容器内演示代码抄答案。

## 3. 对建造数据集（Builder）的可借鉴经验

- **“同场景多约束配对（Privileged / Standard / Realtime）”作为能力解耦与数据生成双用底座**：
  - 同一套场景同时提供“特权全知可重置版”与“受限真实传感无重置版”，既能用 Privileged 给出清晰的能力上界、又能把 Privileged 变成高效搜索 Oracle 轨迹的数据合成引擎，而配对落差（77%→30%）直接把“规划推理瓶颈”与“部分可观测/不可逆容错瓶颈”解耦开来。
- **把资源配置（GPU/重置/时限）当作一等任务变量建模**：
  - 足球任务实证证明，是否配置 GPU 与训练库直接决定 Agent 能否从手写脚本跃迁到自主训练 RL 策略并实现 0→胜的质变；Builder 在设计工具/算力型基准时，必须显式校准并锁定每题的 CPU/RAM/GPU/重置与单次 API 超时配额。
- **核心难题筛池要警惕“单模型家族筛选偏置”**：
  - 作者坦承仅用 `GPT-6 Luna` 筛掉简单题可能让核心难题集偏不利于 GPT-6 家族；AutoBench 用弱模型预筛困难子集时，应使用**跨家族多模型投票**（至少 2–3 个不同厂商模型均解出才剔除）来规避家族偏差。
- **非确定性物理任务按架构分流**：对 GPU 物理引擎等难以做到 bit-exact 离线重放的任务，不应强求轨迹重放评分，而应从环境构造阶段即切入“在线隔离仿真服务实时判分”模式，同时为可重放任务保留哈希校验。

### 对闭环与演化的延伸启示

- **以“任务阶段图（Task Graph）”驱动定向难例合成**：EFE 将 427 道任务拆解为 2,411 个有向阶段（平均 5.6 阶段/题），发现不同前沿模型在同题上高度集中卡死在**同一瓶颈阶段**（56% vs 随机 31%），且材料变化（66% 失败）与本体平衡移动（45% 失败）及精密对准阶段最致命。AutoBench 后续造题可直接复用这种阶段图诊断，精准针对高频卡点阶段生成变体训练与评测场景。

## 4. 原始资料与溯源

- 原始收集表：[23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md)（序号 1）
- 论文（arXiv）：https://arxiv.org/abs/2611.12177 （HTML 原文：https://arxiv.org/html/2611.12177）
- 代码与 Harbor 框架仓库：https://github.com/mll-lab-nu/embodied-first-exam
- 官方项目主页与实时榜单：https://www.embodied-first-exam.ai/
- Hugging Face 数据集（公开任务集 & 失败分析集）：https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public · https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis
- 查阅范围：已核验一手原文（直接精读 `arXiv:2611.12177v1` HTML 全文含正文与 Appendices A–K、官方 GitHub `README.md` 及官网榜单页）。
