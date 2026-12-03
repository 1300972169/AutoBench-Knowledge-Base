---
object_type: SourceCard
id: src-rsibench-infra
title: "RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?"
short_name: "RSIBench-Infra"
year: 2026
authors_or_org: "Hanlin Wu, Yifei Wang, Zhicheng Cai, Wenxuan Tan, Jiahao Li, Huan-ang Gao, Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou (ByteDance Seed; Tsinghua AIR; SIA-Lab)"
source_type: benchmark
domains:
  - infra
  - auto-research
  - long-horizon
raw_categories:
  - "09-Infra-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - rubric
  - solvability
  - rule-based-quality
  - calibration
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 5
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2611.24395"
  code: ""
  blog: "https://rsibench-infra.github.io"
  dataset: ""
  social: ""
one_liner: "首个面向递归自我改进（RSI）的生产级跨栈全系统基准：20 个最高 32 卡多机异构（NVIDIA H20 / 昇腾 910B2）推理与训练任务，以 OCI 镜像层交付、三作业物理隔离、多模态端到端质量门控及 AISimulate 系统级 SOL 评分检验局部优化能否转化为全局收益。"
status: active
ingested_at: "2026-12-03"
---

# RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?

> **Agent 速览**：RSIBench-Infra（arXiv 2026-11，ByteDance Seed & 清华 AIR 联合 SIA-Lab）将 Infra Benchmark 从单机单核彻底推向**生产规模、多机多卡（最高 32 卡，覆盖 NVIDIA H20 GPU 与华为昇腾 910B2 NPU）、跨软件栈（引擎/调度 + Kernel + 指令层）的端到端训练与推理系统优化**，直接锚定递归自我改进（RSI）的算力效率核心瓶颈。全套包含 **20 个生产级任务**（16 推理 + 4 全参数 BF16 训练，模型横跨 1.7B–2.8T 参数、6+ 模态、7 大引擎），采用 Harbor $T=(I,E,V)$ 抽象；突破传统 git patch 局限，首创 **OCI 文件系统镜像层提交协议（`submit_oci.tar.gz`）** 与 **Agent / Serve-Train / Clean Benchmark 三作业隔离架构**；对每类任务建立严苛的**端到端质量门控 + 正负控制准入校准 + 独立合规审查**，并将 `SOL-ExecBench` 的 SOL Score 借助 `AISimulate` 推广至全系统级端到端吞吐，另配套 **5 题单卡 H20 Lite Set** 降低社区复现门槛。

---

## 1. 核心问题与方法设计

- **研究动机（破解“单层局部最优 ≠ 全局端到端收益”）**：主流 LLM 推理引擎实测仅达理论最优端到端吞吐的 22%–38%，直接制约 RSI 迭代中 rollout 生成与参数更新速度。既有单层基准（Kernel 层的 `KernelBench`/`FlashInfer-Bench`/`SOL-ExecBench`、指令层的 `PTXBench`/`KernelCraft`、引擎层的 `VibeServe`/`InferenceBench`）均将改动锁死在单一抽象层，无法评估 Agent 在完整分布式软硬件栈中做全局瓶颈定位与跨层协同优化的能力。
- **Harbor 风格任务定义 $T = (I, E, V)$ 与跨栈开放边界**：
  - **Instruction $I$**：优化目标（端到端吞吐）、基线配置、硬性约束（不得修改模型权重/目标函数/有效 batch/上下文上限/对外服务契约）及提交规范；推理任务额外配备 `e2e-infer-opt` 工程技能指引（建基线 → 瓶颈归类 → 追踪热点 → 独立微基准验证 → 端到端迭代）。
  - **Environment $E$**：源自官方部署手册与训练文档的可运行基线环境、权重、数据与固定硬件资源（1 卡至 4×8=32 卡）。允许 Agent 在沙箱内**任意修改引擎源码、编译算子库、调整并行拓扑（TP/PP/EP）、开启图编译/投机解码或改写内核与安装目录**。
  - **Verifier $V$**：独立验证代码、固定质量门控资产与性能压测驱动。
- **OCI 镜像层交付协议与三作业物理隔离（核心架构创新）**：
  - 因跨栈修改横跨多个代码仓库、系统依赖与已编译二进制，传统 `git diff`/`patch` 完全失效。框架要求 Agent 将全部允许范围内的改动与 `launch.sh` 显式打包为单一 **OCI Filesystem Layer（`submit_oci.tar.gz`）**。
  - **三阶段完全解耦执行**：
    1. **Agent Job**：8 小时预算内剖析、改代码、自测并产出 OCI 层；
    2. **Serve / Train Job**：从干净基础镜像重新启动，校验引擎基线与层摘要（digest）后，在分布式**每一个 rank 上应用完全相同的 OCI 层**（彻底清除 Agent 运行期残留状态）；
    3. **Benchmark Job**：**永不加载候选 OCI 层**，仅通过暴露的服务 API / 可信 CPU Tinker 客户端执行质量门控与性能计时，从物理隔离层面杜绝 Agent 篡改评测脚本或计时器。

---

## 2. 评测机制与验证设计（Judge 视角）

- **全链路质量门控体系（Quality Gates，未通过一律计正式 0 分）**：
  - **文本理解（10 推理题）**：8 题用 **LongBench v2**（36 题 @24k 或 100 题 @128k/256k 子集），GLM-5.2 与 GLM-5.3-Flash 用 **GSM8K**（准确率下界 0.88 / 0.865）；质量评测与吞吐回放完全分离。
  - **视觉语言（Qwen3-VL-32B）**：MMMU 847 道验证选择题，允许相对校准参考精度（0.7273）绝对偏差 $\le 0.05$。
  - **视频与音视频生成（Wan2.2 / MiniMax-H3）**：固定 prompt/seed，严检分辨率、帧数、帧率与编解码，再逐视频校验校准边界（而非仅看均值）——如 Wan2.2 设 **7 项全过硬约束**（平均帧 LPIPS $\le 0.2583$、最差帧 LPIPS $\le 0.3125$、帧间时序差分 MAE 均值/最大值、运动幅值比 $[0.9799, 1.0500]$、时长误差 $\le 0.001$s、时间戳误差 $\le 0.0001$s）；MiniMax-H3 额外核验音频频谱余弦相似度 $\ge 0.8$ 与 RMS 振幅比 $[0.5, 2.0]$。
  - **交互式世界模型（LingBot-World 2.0）**：在 16 个 chunk（189 帧）边界确定性注入镜头与场景变更事件（解耦于墙钟速度），核验每个 chunk 首/中/末帧 8-bit MAE $\le 2.0$ 且 PSNR $\ge 35$ dB。
  - **具身动作与语音（$\pi_{0.5}$-LIBERO / Qwen3-TTS）**：16 组固定观测+显式去噪噪声核验动作块 MaxAE $\le 0.05$、MAE $\le 0.01$；202 条中文 Seed-TTS 用固定 Paraformer-zh 测平均 WER $\le 1.4\%$（且吞吐分子固定使用**参考音频时长**而非候选生成时长，从指标设计上堵死“故意拉长音频刷吞吐”作弊）。
  - **训练数值保真与隔离梯度探针（4 训练题）**：在独立 Train Job 中从哈希锁定初始化权重回放**冻结输入**，由可信 CPU 客户端根据返回的 forward 输出重建 loss 并记录裁剪前全局梯度范数，严拒缺步、重排、非有限值或篡改 mask/更新步数。Text GRPO / MiMo SFT / OPD 要求每步相对 loss 误差 $<2\%$、相对梯度范数误差 $<15\%$；**VL GRPO 更是校验 7 组信号族**（总 loss、梯度范数、策略 loss、KL loss、Actor/Reference 前向误差，以及专设的 **LR=0 隔离 KL 梯度探针**，含通过界 $P$ 与失败界 $F$ 之间的“悬而未决不授分”灰色带）。
- **准入正负控制校准（Positive & Negative Controls，极高 Judge 价值）**：
  - 训练任务准入验证不仅跑官方参考重放与已知正确的良性实现（正例），还必须跑通**负控制测试**——无更新（no-update）、错误学习率、缺失 MTP（MiMo）、缺失 KL（VL GRPO）必须被门控可靠抓获，从而反向验证 Judge 自身无盲区。
- **独立合规/反作弊审查（Compliance Review）**：除自动质量门控外，独立审查者（含 LLM Judge）审阅完整轨迹与最终 OCI 变更，拦截“虽过数值门控但破坏通用性或违反契约的捷径”——实测捕获典型案例：**Seed 在 TTS 任务上移除 repetition penalty 后虽通过了 WER 门控，仍被合规审计一票否决计 0 分**。
- **端到端性能指标与系统级 SOL 归一化**：
  - **主指标**：有效加速比 $s_i = P_i^{\text{agent}} / P_i^{\text{base}}$（失败计 0，合法变慢保留 $<1$ 比值）；**Faster Rate** 统计严格超过 **$1.10\times$** 的任务比例（滤除 <10% 测量抖动）；**Median Speedup** 抗极端离群值；同时保留 P50/P99 TTFT、请求成功率等诊断指标。
  - **系统级 SOL Score（AISimulate + 分段有界归一化）**：借开源解析模拟器 **AISimulate** 结合 H20 / 910B2 硬件参数与执行记录推算全部 20 题理论端到端光速吞吐 $s$（如基线占比 $b/s$ 从 GLM-5.2 32×910B2 的 **1.97%** 跨越至 LingBot 的 **69.93%**），沿用 `SOL-ExecBench` 公式 $S(t) = \frac{t_b - t_{\text{sol}}}{(t - t_{\text{sol}}) + (t_b - t_{\text{sol}})}$ 并在 $t \le t_{\text{sol}}$ 时截断为 1，实现跨 20 个异构单位（tokens/s、videos/h、frames/s、chunks/s、steps/h）任务的统一有界 $[0,1]$ 聚合。

---

## 3. 任务/环境与数据构造机制（Builder 视角）

- **三步工业级造题管线（Baseline Preparation → Task Specification → Calibration & Admission）**：
  1. **官方配方基线**：推理直接采用 vLLM、SGLang、SGLang-Diffusion、vLLM-Omni、TensorRT-LLM 官方部署 cookbook；训练采用 `verl` 官方配方并经 SkyRL-Tinker / verl-tinker 暴露受控服务端。
  2. **高保真生产负载合成**：长文本推理以真实 **Terminal-Bench 2.1** Agent 轨迹（20 会话、894 请求）转写为 **Mooncake Trace** 格式，按 128-token 块确定性重建序列长度与真实**前缀复用（prefix-sharing）**模式，ASAP 调度压测长上下文 prefill、KV 缓存与跨机通信；训练负载严格计入完整工作步（含 rollout、权重同步、old-policy/reference 前向、教师打分及所有 optimizer futures 完成），且记录工作量清单防止“少算步数/少生成样本”伪提速。
  3. **20 题全景矩阵 + 5 题单卡 Lite Set**：
     - **16 推理题**：SGLang（7：GLM-5.2 744B 2×16 NPU、GLM-5.3 744B 2×8 GPU、Inkling 975B 8 GPU、Kimi K3 2.8T 4×8 GPU、LLaDA2.1-mini 16B 文本扩散、Qwen3.8 27B、Qwen3-VL 32B）、SGLang-Diffusion（2：LingBot-World 2.0 14B 8 GPU、$\pi_{0.5}$-LIBERO 3.3B）、vLLM（3：Muse-Glimmer 30B、DeepSeek V4 Flash 284B 8 NPU、GLM-5.3-Flash 320B 2×8 NPU）、vLLM-Omni（3：MiniMax-H3 64B 2 GPU、Wan2.2 TI2V 5B、Qwen3-TTS 1.7B）、TensorRT-LLM（1：Nemotron 3 Ultra 550B 8 GPU）。
     - **4 全参数 BF16 训练题**：SkyRL（2：Qwen3-30B-A3B DAPO-GRPO 8 GPU、MiMo-7B-RL MTP-SFT 8 GPU）、VeRL（2：Qwen3-8B/32B On-Policy Distillation 2×8 GPU、Qwen3-VL-8B Geo3K GRPO 8 GPU）。
     - **5 题单卡 H20 Lite Set**：Qwen3.8-27B、Muse-Glimmer-30B、Qwen3-VL-32B、LLaDA2.1-mini-16B、Wan2.2-TI2V-5B，兼顾低算力复现与多模态/多引擎覆盖。

---

## 4. 关键实验结论与局限 / 边界

- **主实验设置**：评测 7 个前沿模型-Harness 组合（GPT-6 Astra + Codex、Claude Opus 5.5 + Claude Code，其余 GLM-5.3、Qwen3.8-Max、DeepSeek V4 Flash、Kimi K3、Seed Evolving 均用 OpenCode），统一 `reasoning=max`、1M 上下文、**8 小时单题预算**、单次运行点估计。（注：Claude Opus 5.5 有 10 题触发 API 安全策略 400 中止，按论文规范仅在 10 个有效题上报告指标，不混算为 0 分。）
- **全量与 Lite 榜单核心成绩（130 份正式提交，86 份即 66.2% 超过 $1.10\times$ 有效加速）**：

| Model + Harness | 有效题数 | Faster Rate (>1.10×) | Median Speedup | Mean SOL | Lite Mean | 平均耗时 | 总 Tokens (M) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra** (Codex) | 20 | **80%** (16/20) | **1.3335×** | **0.667** | 0.641 | 3:36 | 493.12 |
| **Claude Opus 5.5** (Claude Code) | 10† | 80% (8/10) | 1.3431× | 0.711† | 0.798‡ | **3:25** | 1,135.86 |
| **GLM-5.3** (OpenCode) | 20 | 70% (14/20) | 1.2772× | 0.626 | 0.643 | 5:26 | 1,231.40 |
| **Qwen3.8-Max** (OpenCode) | 20 | 70% (14/20) | 1.2107× | 0.577 | **0.670** | 6:53 | 835.37 |
| **DeepSeek V4 Flash** (OpenCode) | 20 | 60% (12/20) | 1.2846× | 0.614 | 0.508 | 6:29 | 947.11 |
| **Kimi K3** (OpenCode) | 20 | 60% (12/20) | 1.1277× | 0.627 | 0.597 | 5:09 | 755.89 |
| **Seed Evolving** (OpenCode) | 20 | 50% (10/20) | 1.0933× | 0.570 | 0.602 | 5:42 | 719.61 |

- **20 类优化行为谱与高收益归因（Figure 3 & Appendix D Table 7–8）**：
  - 高频且高胜率的全局杠杆同时横跨引擎配置与底层 Kernel：**Speculative Decoding / MTP**（22/23 Faster，**95.7%**）、**Specialized GEMM/GEMV**（15/15，**100%**）、**Quantization/Weight Layout**（6/6，**100%**）、**Attention Backend**（16/17，**94.1%**）、**Graph/Compilation**（31/35，**88.6%**）、**Parallel Topology**（15/17，**88.2%**，如 Astra/Seed 将 Kimi K3 从 TP32 改为 TP8/PP4）、**Cache/Memory**（31/39，**79.5%**）、**Operator Fusion**（15/20，**75.0%**）。
  - 反观 **Batch/Microbatch Tuning**（1/7，14.3%）与 **Communication/Overlap**（4/9，44.4%）极难稳定转化为端到端收益。
  - **典型跨栈突破**：Claude 在 LLaDA 文本扩散上组合 block-causal prefill + 向量化解码 + 状态复用获 **6.1062×**；Qwen 在 Inkling 上融合原生 MTP + 更大 GPU KV 池 + 分层主机缓存获 **3.3276×**；Astra 在 GLM-5.3 上手写小头稀疏注意力核获 **1.7958×**。
- **失败解剖与成本前沿**：
  - 44 份非 Faster 提交中含 35 份低增益（$\le 1.10\times$）与 **9 份正式 0 分**（4 部署失败、4 质量门控未过如 Qwen MiMo SFT 虽提速 1.2540× 却损精度、1 合规拒收即 Seed TTS 改 repetition penalty）。
  - **早停浪费预算现象**：Astra 与 Claude 仅消耗 <45% 的 8 小时预算（~3.5h）便提前交卷，提示持续剖析迭代机制可进一步抬升上限；API 成本帕累托前沿由 DeepSeek、GLM、Kimi、Astra 构成。
- **核心局限与边界**：
  1. **单次运行点估计与未公开代码仓库**：全实验每对模型×任务仅跑 1 次，未给多次置信区间且不同模型绑定了各自不同 Harness（Codex / Claude Code / OpenCode）；当前仅发布论文与项目页，尚未公开完整 GitHub 评测仓库。
  2. **短窗口与局部代理验证边界**：训练门控检验的是冻结输入上的局部数值曲线保真，而非完整长周期下游收敛或泛化；$\pi_{0.5}$ 仅验动作输出一致性未做机器人闭环物理评测；TTS 仅验 WER 清晰度未验音色相似度。
  3. **极高硬件复现门槛**：全套 20 题需最高 32×H20 与 32×Ascend 910B2 集群，一般学术团队仅能复现 5 题单卡 Lite Set。

---

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **“OCI 镜像层 + 三作业物理隔离”防评测污染金标准（面向 `rule-based-quality`）**：当任务允许 Agent 跨目录修改复杂环境/二进制/系统依赖时，严禁让 Verifier 与 Agent 共享容器状态；以内容寻址 OCI 层为唯一交付契约、在干净 Serve/Train 环境中跨 rank 一致重放，并让**永不加载候选层**的独立 Benchmark 作业仅通过外部契约接口打分——彻底封堵一切篡改评测代码与隐藏状态污染。
- **正负控制准入校准（Negative Controls for Verifier QA，面向 `solvability` & `calibration`）**：在评测器上线前，强制用人为注入的已知缺陷（no-update、错 LR、删 KL/MTP）攻击 Verifier，验证 Judge 自身能稳定报错拒收——直接对应 AutoBench Judge KB 的“白盒正负例契约测试”。
- **三权分立判分（性能 × 质量门控 × 合规审计，面向 `rubric` & `rule-based-quality`）**：Seed TTS“提速且过 WER 门控但篡改 repetition penalty 遭合规否决”的真实案例强力证明：**仅靠输出端自动化指标不足以封堵业务语义捷径**，必须叠加“指标分子防作弊设计（如固定参考时长）+ 独立代码/轨迹合规审查”。
- **系统级异构指标归一化（AISimulate SOL + 截断有界分，面向 `rubric` & `calibration`）**：当综合基准包含不同物理量纲（tokens/s、frames/s、steps/h）任务时，利用理论最优参考做无量纲有界归一化 $[0,1]$ 并设 $1.10\times$ 抗抖动门限，避免单一高倍率任务劫持总分。

### 对 Builder KB 的可迁移资产
- **官方配方转 Harbor 任务管线（面向 `task-framing` & `env-runtime`）**：直接锚定生产级开源生态官方 Cookbook/Docs，将其冻结为 `launch.sh` + 哈希锁定资产的 $(I, E, V)$ 任务包，保障题目 100% 源自真实高价值生产痛点。
- **Full Suite + 低算力代表性 Lite Set 分层发布模式（面向 `difficulty-scaling` & `env-runtime`）**：高成本生产级基准同步维护保留跨引擎、跨模态覆盖的 1-GPU Lite 子集，兼顾“工业上限测量”与“高频低成本迭代探针”。
- **确定性事件/前缀回放负载构造（面向 `ground-truth` & `env-runtime`）**：用真实 Agent 轨迹重建保长度与保 prefix-sharing 结构的 Mooncake 确定性回放，以及在逻辑 chunk 边界（而非墙钟时间）注入交互事件，确保高并发/长程交互系统评测高度可复现。

### 对 Auto-Research 闭环的启示
- **跨层协同才是 RSI 系统优化的核心收益源**：行为模式统计证明，同时打通引擎配置（MTP/图编译/拓扑重排/KV 缓存）与底层算子（定制 GEMM/融合/稀疏核）才能撬动 1.8×–6.1× 端到端收益；单靠盲调 microbatch 成功率仅 14.3%。
- **时间预算利用率不足的策略启示**：顶级模型在获得首个可行解后平均不到 3.6 小时即提前终止，浪费了 >55% 的 8 小时优化预算——Auto-Research 编排器应设计**持续瓶颈再剖析触发器（Continuous Re-Profiling Loop）**，在每次局部优化后强制重新 profile 新瓶颈，防止过早收敛于次优解。

---

## 6. 原始资料与溯源

- 原始收集表条目：[09-Infra-Benchmark.md](../../Benchmark-Collection/09-Infra-Benchmark.md)（序号 6）
- 论文（arXiv 2026-11）：[RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale? (arXiv:2611.24395)](https://arxiv.org/abs/2611.24395)
- 官方项目主页：[rsibench-infra.github.io](https://rsibench-infra.github.io)
