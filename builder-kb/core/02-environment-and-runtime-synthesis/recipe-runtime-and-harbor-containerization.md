---
object_type: BuilderPattern
id: bkb-recipe-runtime-and-harbor-containerization
title: "Recipe + Runtime 解耦与 Harbor/OCI 标准化容器封装（Recipe+Runtime & Harbor Containerization）"
stage: env-runtime
priority: P0
weight: 0.94
confidence: high
status: active
applicable_domains:
  - general
  - code
  - cowork
  - office
  - finance
  - infra
  - long-horizon
trigger_conditions:
  - "需要将合成任务打包为跨 Harness、跨模型、断网可复现的标准可执行评测环境"
  - "存在高频迭代的任务/环境配方，或跨多仓库/编译二进制/多卡系统的复杂交付物无法用普通 git diff 表达"
  - "需要消除基础架构等待噪声、隐藏客户端超时或高并发沙箱资源争抢对评测公平性的干扰"
sources:
  - src-recipe-runtime-env-synthesis
  - src-envopt
  - src-rsibench-infra
  - src-bankertoolbench
  - src-frontiercowork
  - src-evocowork
  - src-specengineeringbench
  - src-agenticrl-bench
  - src-swe-gym
  - src-multikernelbench
  - src-gbench
  - src-autoautoresearch
  - src-bizfinbench-v2
related_judge_patterns:
  - jkb-sandbox-isolation-and-hardware-antihack
  - jkb-harness-anti-drift-and-honest-failure-taxonomy
  - jkb-whitebox-contract-and-mutation-audit
last_updated: "2026-12-03"
---

# Recipe + Runtime 解耦与 Harbor/OCI 标准化容器封装（Recipe+Runtime & Harbor Containerization）

> **一句话原则**：将“轻量化、可声明、可继承演化”的 **Recipe 层（任务配方与环境规格）** 与“重基建、强隔离、不可被造题代码篡改”的 **Runtime 层（Harbor/OCI 容器、断网中继、硬截断与三作业隔离）** 彻底解耦；在发题前必须剖析并清除非技能基建等待与隐藏超时瓶颈。

## 核心合成原理

纵观 2025–2026 年主流 Agentic 基准工程实践（[BankerToolBench](../../../notes/bankertoolbench.md)、[FrontierCowork](../../../notes/frontiercowork.md)、[EvoCowork](../../../notes/evocowork.md)、[SpecEngineeringBench](../../../notes/specengineeringbench.md)、[AgenticRL-Bench](../../../notes/agenticrl-bench.md)、[RSIBench-Infra](../../../notes/rsibench-infra.md)、[EnvOpt](../../../notes/envopt.md) 与社区架构收敛命题 [Recipe + Runtime 环境合成](../../../notes/recipe-runtime-env-synthesis.md)），Agent 环境构造已高度收敛为**两层正交架构**：
1. **Recipe 作为可演化表面（Writable Surface）**：Builder Agent 只需产出符合统一 Schema 的声明式/工厂化配方（如 Harbor 目录包、EnvOpt `World/Scene/Spec`、`Configgle` 可继承 Python dataclass 工厂），使任务变异、难度调参、版本 diff 与 Git Ratchet 变得低成本且可审计。
2. **Runtime 作为固定物理定律（Immutable Physics）**：安全隔离（Docker + seccomp + `nftables` 出网阻断）、凭据不入容器（Unix Socket / 本地 Relay）、确定性截断（`cutoff_zero_v1`）、进度心跳超时与独立 Verifier 容器全部下沉至统一 Runtime 底座，绝不允许单个造题脚本自行拼凑脆弱沙箱。
3. **跨栈交付升级为 OCI 镜像层与插件化后端**：当任务允许修改多仓库源码、编译算子库或系统依赖时，普通 `git patch` 彻底失效，必须升级为内容寻址的 **OCI Filesystem Layer + 三作业物理隔离**（[RSIBench-Infra](../../../notes/rsibench-infra.md)）；对异构硬件/执行引擎，则用 5 方法插件抽象层彻底解耦（[MultiKernelBench](../../../notes/multikernelbench.md)）。

## 操作配方（Builder Agent Recipe）

### 步骤 1：标准化 Harbor 任务包契约（Recipe 交付规范）
将每道可执行任务统一封装为 Harbor 兼容目录结构（参考 [FrontierCowork](../../../notes/frontiercowork.md)、[EvoCowork](../../../notes/evocowork.md)、[SpecEngineeringBench](../../../notes/specengineeringbench.md)）：
```text
<task_id>/
├── task.toml                  # 资源配额（CPU/RAM/GPU/超时）、元数据、难度/域标签
├── instruction.md             # 仅 Agent 可见的公开任务指令
├── environment/               # Dockerfile（锁定基础镜像 Digest）、本地 MCP/服务配置
├── data/input_files/          # 只读输入素材（含内容哈希）
├── steps/<stage>/             # （可选）多阶段动态变更包，按阶段延迟挂载
├── solution/solve.sh          # 隔离存放的金标准参考解（验证可解性用，永不挂载至 Agent）
├── tests/test.sh              # 隔离存放的确定性/混合 Verifier（运行于独立 Verifier 容器）
└── metadata/provenance.json   # 上游来源 Commit、许可、哈希、泄漏连通组 ID
```
- **资源分档配额**：按任务负载显式配置配额（如 [FrontierCowork](../../../notes/frontiercowork.md) 从纯文本通信的 `1 CPU / 1 GB` 阶梯扩展至视频/3D 渲染的 `4 CPU / 16 GB`；[AutoBenchmark](../../../notes/autobenchmark-meta-ram.md) 统一 `4 CPU / 16 GiB`），并锁定所有 Docker 镜像 Digest 与上游包 Commit SHA。
- **跨栈系统任务采用 OCI 层交付**：参照 [RSIBench-Infra](../../../notes/rsibench-infra.md)，当修改跨越多目录与二进制产物时，规定提交产物为单一 `submit_oci.tar.gz` + `launch.sh`，在 Runtime 拆为 **Agent Job（改码自测）→ Clean Serve/Train Job（干净基镜像在所有 rank 统一加载同一 OCI 层）→ Independent Benchmark Job（永不加载候选 OCI 层，仅通过对外 API/可信 CPU 客户端打分）** 三作业物理隔离。

### 步骤 2：构建强隔离、无密钥泄漏的离线 Runtime 底座
1. **断网 + 凭据物理隔离**：
   - 采用 `nftables`（[SpecEngineeringBench](../../../notes/specengineeringbench.md)）或 Docker `--network=none` + seccomp（[EnvOpt](../../../notes/envopt.md)）封死 Agent 容器外网，屏蔽云厂商元数据地址，非 root 运行且剥离 Linux capabilities。
   - 所有模型 API Key 仅驻留宿主机转发代理（如 EnvOpt `127.0.0.1:8812` 或 [gBench](../../../notes/gbench.md) Unix Socket Relay）；若任务需外部/MCP 工具凭据，参照 [gBench](../../../notes/gbench.md) 把凭据封装在**无 Shell、无代码执行权限的独立 Credentialed-Servers 容器**中。
2. **高保真本地离线服务与微观摩擦仿真**：
   - 金融/企业数据：封装历史日期冻结的本地离线 MCP 服务器（如 [BankerToolBench](../../../notes/bankertoolbench.md) 的离线 SEC EDGAR 15–20 GB、Market Data 与 Brand Assets），保留财报滞后与非标口径等真实脏特征。
   - 经济/交易决策：参照 [BizFinBench.v2](../../../notes/bizfinbench-v2.md) PAA，显式建模波动率、流动性、动态价差、动态滑点、成交率与佣金手续费，避免理想零摩擦回测失真。
   - 异构硬件/多后端：参照 [MultiKernelBench](../../../notes/multikernelbench.md)，抽象 `Backend` 5 接口（`get_device / get_hardware_name / compile / correctness_execution / time_execution` + `@register_backend`），新平台接入可压至 <20 行胶水代码。

### 步骤 3：版本分组建环与“Full + Lite / Proxy-to-Target”成本分层
1. **按版本复用依赖并防幸存者偏差**：批量容器化真实开源代码仓库时，参照 [SWE-Gym](../../../notes/swe-gym.md) 先按语义版本（`pyproject.toml`/`git tag`）分组复用安装脚本；**严禁采用“安装失败即直接丢弃仓库”的纯自动化做法**（会严重偏向依赖极简的玩具项目），对核心高价值复杂依赖库（如 `pandas`/`MONAI`）应通过历史 CI 配置/人工兜底配通并预构建固化镜像。
2. **低成本代理验证与 Lite Set 同步发布**：
   - 重型集群基准同步切片发布保留跨引擎/跨模态覆盖的 **Lite Set**（如 [RSIBench-Infra](../../../notes/rsibench-infra.md) 在 32 卡全套 20 题之外提供 5 题单卡 H20 Lite Set）；
   - 长程演进搜索可参照 [AutoAutoResearch](../../../notes/autoautoresearch.md) 建立校准好的低成本代理硬件（如 H200 525s 精准代理 B200 300s：`0.887457` vs `0.887791`），但须防子分布/硬件迁移时的“过滤策略反转（filtering reversal）”。

### 步骤 4：发题前基建性能剖析与防隐式超时加固
1. **消除非技能等待噪声**：参照 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 发题前试跑剖析耗时占比——曾发现 `Terminus-2` 每次命令后按模型要求休眠导致 743s 单步中有 **601s 在干等**（加速比上限被压死到 1.19×），改换无休眠 Harness 后降至 223s，叠加步间热重载代码/学习率令 16 小时内有效训练步从 **23 步飙升至 93 步**。
2. **进度驱动心跳超时 + 拆隐藏客户端天花板**：参照 [gBench](../../../notes/gbench.md) `EndpointRelay`，严禁对超长上下文/重渲染任务设粗糙固定短超时，也务必排查底层 SDK 隐藏超时（如 `litellm 1.87` 暗藏 600s 客户端超时曾静默丢弃 12+ 次合法长解码）；改用流式 `data:` 事件与引擎活性指标（含 `vllm:kv_cache_usage_perc` 解决 254K-token Prefill 期间 Token 计数静止 12.5s 的误报）判定卡死，并记录 `client_close_ages` 直方图自动报警隐藏断连。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：把 Verifier 或参考解放在 Agent 同一容器文件系统中**
  - *实证风险*：即便设权限，给 Agent root 权限跑训练/安装时仍极易读取 `/tests` 或篡改日志；必须采用 [SpecEngineeringBench](../../../notes/specengineeringbench.md) 独立 Verifier 容器或 [RSIBench-Infra](../../../notes/rsibench-infra.md) 三作业物理隔离。
- **Anti-Pattern 2：将 Agent Harness 成本/崩溃噪音与模型能力混为一谈**
  - *实证风险*：[BankerToolBench](../../../notes/bankertoolbench.md) 实测 OpenHands 与 OpenCode 质量分差 ≤2 分但单题耗时与成本相差超 **2×**（1771s/$2.32 vs 977s/$1.10）；[EvoCowork](../../../notes/evocowork.md) 中同一模型 GLM 5.3 从 Claude Code（42.25）换至 OpenHands 暴跌至 22.21（交付缺失率飙至 56.3%）。Builder 必须显式在 `scaffold_id` 锁定并披露标准 Harness。
- **Anti-Pattern 3：静默跨平台降级或丢弃失败容器**
  - *实证风险*：[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 有 6 题依赖 Windows Office COM，在 Linux 下需显式跳过披露；任何容器/渲染/API 基建故障必须按 [gBench](../../../notes/gbench.md) 返回 `exit 2`（基建错误优先级高于模型失败 `exit 1`），绝不静默折算为 0 分。
- **Anti-Pattern 4：全自动建环直接丢弃复杂依赖仓库**
  - *实证风险*：[SWE-Gym](../../../notes/swe-gym.md) 实证指出纯脚本丢弃法会产生向简单依赖项目偏移的幸存者偏差。
- **证据透明度边界**：[Recipe + Runtime 环境合成](../../../notes/recipe-runtime-env-synthesis.md) 为 `partial-access`（原小红书短链返回 HTTP 404），本卡仅采纳其已核验的架构收敛标题语境，所有具体实现规范均 100% 立足于 [EnvOpt](../../../notes/envopt.md)、[RSIBench-Infra](../../../notes/rsibench-infra.md)、[gBench](../../../notes/gbench.md) 与 [AutoAutoResearch](../../../notes/autoautoresearch.md) 等一手实证仓库。

## 实证支撑与来源对比

| 来源 | Recipe / Runtime 封装方案 | 关键工程防线与实证 |
| :--- | :--- | :--- |
| [RSIBench-Infra](../../../notes/rsibench-infra.md) | Harbor $T=(I,E,V)$ + OCI 层 `submit_oci.tar.gz` + 三作业物理隔离 + 5 题 Lite Set | 覆盖最高 32×H20 / 32×910B2 异构集群 20 题；跨栈优化收益达 **1.8×–6.1×**，彻底封堵 Verifier 污染 |
| [BankerToolBench](../../../notes/bankertoolbench.md) | Harbor + 断网 Docker + 3 本地离线历史冻结 MCP（SEC EDGAR 15–20GB 等） | 支持单任务高达 539 次 LLM 调用（97% 工具/代码）；验证 Harness 间质量差 ≤2 分但成本差 >2× |
| [gBench](../../../notes/gbench.md) | `EndpointRelay` 进度心跳 + Unix Socket 无密钥容器 + 无工具凭据容器 | 抓出 `litellm 1.87` 600s 隐式超时截断 12+ 次合法长解码；`vllm:kv_cache_usage_perc` 修复 254K Prefill 误报 |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | Harbor 0.23.0 + 发题前等待占比剖析 + 步间热重载改造 | 消除 Terminus-2 601s/743s 干等；Opus 5.5 16 小时内启动次数 14→3、有效训练步 **23→93** |
| [EnvOpt](../../../notes/envopt.md) | 声明式 World/Scene/Spec + Docker/seccomp Runtime + `127.0.0.1:8812` 中继 + `cutoff_zero_v1` | API Key 永不进容器，确定性截断与指纹重置由 Runtime 统一接管 |
| [FrontierCowork](../../../notes/frontiercowork.md) & [EvoCowork](../../../notes/evocowork.md) | Harbor 标准目录 + Digest 锁镜像 + `provenance.json` + `freeze_benchmark_release` | 实现 120 / 240 题跨领域办公协同全离线可复现与内容不可变锁 |
| [SWE-Gym](../../../notes/swe-gym.md) & [MultiKernelBench](../../../notes/multikernelbench.md) | 版本分组配置 + 2,438 预构建 Docker（6 TB）；`@register_backend` 5 方法插件抽象 | 前者防自动建环幸存者偏差；后者 <20 行代码扩展至 7 种硬件/DSL 后端 |
| [AutoAutoResearch](../../../notes/autoautoresearch.md) | `Configgle` 可继承 dataclass 配方 + `Priml` 共享实验底座 + H200→B200 代理缩放 | 3 天运行 **6,164 场实验** 实现可运行交接，NanoChat 达 0.887791 SoTA |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当冻结 Judge 在 `jkb-sandbox-isolation-and-hardware-antihack` 或 `jkb-harness-anti-drift-and-honest-failure-taxonomy` 中捕获新的容器逃逸、凭据泄漏、隐式 SDK 超时或基建等待失真案例时，将对应的 **Runtime 加固检查项**（如新增 `client_close_ages` 报警阈值或容器权限剥离模板）写入本卡，并保持高权重。
  - 若某类新任务形态（如 GUI/混合动作）证实“动作空间路由”显著影响基建可行性（如 [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 中纯代码 14.41 vs 纯 GUI 0.78），应在本卡补充对应环境的默认工具栈配置指南。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 当前任务所需的具体 `apt/pip` 依赖版本号、特定私有镜像仓库地址、单次 Dockerfile 构建报错修复以及特定 GPU 节点卡型配额，均属于任务级短期工程上下文，只留在当前构建会话中解决。
