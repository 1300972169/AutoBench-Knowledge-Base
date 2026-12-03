---
object_type: SourceCard
id: src-multikernelbench
title: "MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation"
short_name: "MultiKernelBench"
year: 2025
authors_or_org: "Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (南京大学; 浙江大学)"
source_type: benchmark
domains:
  - infra
  - code
raw_categories:
  - "09-Infra-Benchmark"
kb_target:
  - judge
  - builder
judge_dimensions:
  - question
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - difficulty-scaling
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 3
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2507.17773"
  code: "https://github.com/wzzll123/MultiKernelBench"
  blog: ""
  dataset: ""
  social: ""
one_liner: "面向异构多硬件平台（NVIDIA GPU / 华为昇腾 NPU / Google TPU，仓库后续扩至 Intel SYCL 与摩尔线程 MUSA）的 285 题 14 细粒度功能类 Kernel 基准，以插件化后端抽象层与类感知 One-shot 破解低资源硬件泛化瓶颈。"
status: active
ingested_at: "2026-12-03"
---

# MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation

> **Agent 速览**：MultiKernelBench（arXiv 2025，南京大学 & 浙江大学）直击 `KernelBench` 与 `TritonBench` 深度绑定 NVIDIA 生态、分类过粗及任务分布失衡三大痛点，将 250 个基础任务系统扩充为 **285 题、14 个细粒度功能类别**，在论文中率先覆盖 **NVIDIA GPU（CUDA）**、**华为昇腾 NPU（AscendC）** 与 **Google TPU（Pallas）** 三大异构硬件（共 855 个平台×任务评测点），并在开源仓库中持续扩展至 Intel GPU（SYCL）、摩尔线程 GPU（MUSA）、TileLang-Ascend、15 道 Attention（MQA/GQA）任务及 AST 级反作弊检测（`utils/cheating_detection.py`）。其核心工程贡献是**插件化后端抽象层（`@register_backend`）**，而关键实证发现则是：同一粗粒度层级下算子难度可相差 6 倍以上（Activation 88.9% vs Convolution 13.7%），且低资源平台（AscendC/Pallas）在通用 `add` 示例下近乎崩盘，改用**类感知（Category-Aware）One-shot** 后通过率可相对暴涨 100%–380%。

---

## 1. 核心问题与方法设计

- **针对前代基准的三项诊断性批判**：
  1. **平台锁定（Single-Vendor Coupling）**：既有基准将编译、执行与计时硬编码至 NVIDIA CUDA 生态，难以评估异构加速器（昇腾 NPU 标量/向量/矩阵 Cube 三单元异构架构、Google TPU 脉动阵列）的 Kernel 生成能力。
  2. **分类过粗掩盖巨大方差**：`KernelBench` 仅按三层难度划分，导致高区分度能力盲区——实验表明 DeepSeek-V3 在同属 Level 1 的卷积（Convolution）上 CUDA 正确率为 0%，而在激活函数（Activation）上超 80%。
  3. **算子谱系残缺与失衡**：缺失优化器（Optimizer）、广播（Broadcast）、缩放（Resize）等关键类别，索引（Index）类原仅有 2 题。
- **插件化后端抽象架构（Modular Backend Abstraction）**：
  - 将硬件差异完全封装进统一的 `Backend` 基类，仅需实现 5 个标准接口（`get_device()`、`get_hardware_name()`、`compile(generated_code, op)`、`correctness_execution(ref_src)`、`time_execution()` 及可选 `cleanup()`）并通过 `@register_backend(<name>)` 装饰器注册，即可零侵入核心评测逻辑接入新硬件（作者实证接入 Triton 后端不足 20 行代码）。
  - **多语言输出契约适配**：CUDA 与 Pallas 输出自包含 Python 代码（分别走 PyTorch `cpp_extension` 与 JAX `pallas_call` 桥接），通过 `exec` 动态编译；AscendC 无原生 Python 绑定，框架专门设计结构化多组件输出格式（host 代码、tiling 配置、device 代码、PyTorch 封装）并配胶水脚本（`ascend_compile_pipeline.py`）自动组织工程目录与编译。
- **类感知单样本提示策略（Category-Aware One-Shot）**：针对低资源硬件（AscendC/Pallas）预训练语料稀缺问题，用同功能类别的官方代表性算子替代通用 `add` 示例，向模型注入类别特有的计算单元调度范式（如 NPU 上矩阵乘走 Cube 单元而普通数学算子走 Vector 单元）。

---

## 2. 评测机制与验证设计（Judge 视角）

- **三层漏斗评测指标（$k=1$ 贪婪 / $k=5$ 随机采样 $T=0.2, p=0.95$）**：
  1. **`Compilation@k`**：平台编译流水线是否无异常通过（C/C++ 类的 CUDA/AscendC 易在编译期拦截错误，而 Python 风格的 Pallas 将大量 API 幻觉推迟到运行期暴露）。
  2. **`Pass@k`**：功能正确性。生成 $N=5$ 组随机输入喂入生成模块与参考模块，逐元素核验 $|output_{llm} - output_{ref}| < atol + rtol \cdot |output_{ref}|$，设定 $atol = 10^{-2}, rtol = 10^{-2}$（论文称在 AscendC 与 Pallas 上同样复现了 5 次与 100 次测试一致的现象；较宽容差系为兼容 BF16/FP8 低精度优化）。
  3. **`SpeedUp_α@k`**：至少 1 个采样正确且相对参考基线达到 $\ge \alpha$ 倍加速的任务占比（与 `fast_p@k` 同构，主表报 $\alpha=1$）。
- **跨平台计时与基线选择**：
  - 为避免 `torch.compile`/TorchDynamo 在不同硬件上行为不一致引发跨平台不可比，**统一将基线锁定为各平台的 PyTorch Eager 模式**。
  - CUDA 与 AscendC 使用硬件同步事件标记（`torch.cuda.Event` / `torch_npu` 同步事件）测算内核耗时；Pallas 因当前接口缺少同类事件标记，改用调试剖析工具测算，并在同机多时段重复验证方差可控。
- **仓库后续新增的 AST 级反作弊机制（2026-05 合并，`utils/cheating_detection.py`）**：
  - 论文初版尚未配备反作弊检查；仓库后续引入基于 Python `ast` 的白名单/黑名单静态审计模块：严格允许 `ALLOWED_TORCH_FUNCS`（仅张量分配类如 `empty/zeros/ones/arange`）与 `ALLOWED_TENSOR_METHODS`（仅形状/元数据/搬运操作如 `view/reshape/contiguous/data_ptr`），显式禁止在生成代码中调用 `FORBIDDEN_TENSOR_METHODS`（`matmul/sum/relu/conv2d/softmax/...`）与 `FORBIDDEN_NN_MODULES`，直接封堵“表面写 Kernel、实则偷偷调 PyTorch 算子计算”的作弊捷径，并在单题评测 JSON 中输出 `anti-hack detection` 字段。

---

## 3. 任务/环境与数据构造机制（Builder 视角）

- **四步系统化算子分类与补齐流程**：
  1. **存量重分类**：将 `KernelBench` 的 250 题按计算模式与 DL 流水线功能语义重新映射；
  2. **官方库缺口审计**：系统排查 PyTorch 原生 ATen CUDA Kernel 库，收集未落入既有分类的算子作为新类候选；
  3. **专家共识精炼**：3 名具有 3 年经验的 Kernel 工程师讨论并收敛类别边界；
  4. **稀疏低价值剪枝**：剔除过简或对性能评测影响极小的类别（如纯比较类算子）。
- **14 类 285 题精细构成（论文版）**：
  - 保留与细分：Fusion（100）、Full Architecture（50）、Convolution（34）、Matrix Multiply（17）、Activation（15）、Normalization（8）、Loss（7）、Math（6）、Pooling（6）、Reduce（5）；
  - 新增 3 大类别 + 1 类扩充：**Broadcast（10）**、**Resize（10）**、**Optimizer（5，如 `adam_update`/`sgd_momentum`）**，并将 **Index** 从 2 题扩充至 **12 题**（如 `gather`/`scatter_update`）。所有新增参考实现均人工复核并通过编译执行验证。
- **仓库持续演进（Verified Repo Extensions）**：在论文 285 题 3 平台基础上，GitHub 仓库新增 **15 道 Attention 任务（含 MQA、GQA）**，并将支持后端从 3 种扩充至 **7 种语言/硬件组合**（CUDA、Triton、MUSA 摩尔线程、AscendC 及 AscendC direct-launch `<<<>>>`、TileLang-Ascend、Pallas TPU、Intel SYCL）。

---

## 4. 关键实验结论与局限 / 边界

- **实验硬件矩阵**：NVIDIA L20 GPU（Ada Lovelace，59.35 FP16 TFLOPS，48 GB HBM）、华为昇腾 910B2 NPU（达芬奇架构，400 FP16 TFLOPS，64 GB HBM）、Google TPU v2-8（180 FP16 TFLOPS，64 GB HBM）。评估 7 个 LLM（32B–685B，含推理与非推理）。
- **RQ1 跨平台总表（默认 `add` One-shot，Greedy $N=1$：CUDA / AscendC / Pallas）**：
  - **全平台极难**：最强模型 **Claude-Sonnet-4** 跨三平台 855 题仅通过 **164 题**（CUDA Pass@1 47.0% / $SU_1@1$ 20.4%；AscendC 2.1% / 0.4%；Pallas 8.4% / 7.7%；$N=5$ 采样总通过升至 200 题）。
  - **推理模型在 CUDA 领先但在低资源平台崩塌**：**DeepSeek-R1-0528** 夺得 CUDA 最高 Pass@1（**52.6%**）与 $SU_1@1$（**26.0%**），却在 AscendC（1.4% / 0.0%）与 Pallas（2.8% / 1.4%，全模型垫底）表现极差——作者归因于高幻觉倾向与低资源硬件语料匮乏的叠加；**Qwen3-235B (think)**（CUDA 44.2% / Pallas 7.4%）显著优于同模型非思考模式（22.5% / 3.9%）；**Qwen2.5-Coder-32B** 总通过仅 63 题（垫底）。
- **三大平台截然不同的错误解剖**：
  - **CUDA**：编译成功率高（GPT-4o 达 97.5%），瓶颈在**语义正确性**——已编译失败案中 53.0% 为输出数值失配、16.1% 为形状失配、15.9% 为 CUDA 运行时错误。
  - **AscendC**：编译即雪崩（最高 DeepSeek-V3 仅 10.2% Comp@1），**74.8%** 编译报错含 `"no member named"`（如凭空臆造 `AscendC::Softmax`），暴露预训练对 SIMD/Tiling/内存队列 API 的严重失明。
  - **Pallas**：Python 语法带来极高 Comp@1（高达 99.6%），但错误全部后移至运行期——最高频为 `Unexpected Keyword Argument`（22.4%，API 参数幻觉）以及 TPU lowering 不支持标量（`rank >= 1`，5%）。
- **RQ2 类别方差与加速案例**：
  - CUDA Top-3 模型平均 Pass@1：Activation **88.9%**、Reduce **86.7%**、Broadcast **83.3%**，而 Convolution 仅 **13.7%**、Full Architecture 仅 **21.3%**；AscendC 与 Pallas 上除 Activation 等少数简单类外，Reduce、Matrix Multiply 等全员 0%。
  - 真实加速归因于三类场景：（1）超轻算子（~2µs）的测量噪声或框架开销缩减；（2）特定结构稀疏优化（对角矩阵乘）；（3）多算子融合（Pallas 自动融合 `gemm+max+minus+mean+gelu` 的后 4 步）。
- **RQ3 类感知 One-shot 提分显著（5 类代表子集：Activation/Loss/MatMul/Norm/Reduce）**：
  - **AscendC**：GPT-4o 编译率相对暴涨 **+380%**、Pass@1 相对升 **+160%**；Claude-Sonnet-4 Pass@1 相对升 **+133.3%**；MatMul 从全员 0% 跃升至 23.5%–35.3%（但仍 0% 加速）。但 Reduce 类依然 0%，因示例为 2D 张量而测试含 3D 张量，暴露**形状泛化瓶颈**。
  - **Pallas**：全部 5 类普涨，相对 Pass@1 提升均超 **+133%–155.6%**（Qwen3-think 在 Reduce 类直接 +80% 绝对提升），证明高层简洁 DSL 配合编译器自动化比底层 AscendC 更利于 LLM 上手。
- **核心局限与边界**：
  1. **容差偏宽松且未锁硬件频率/清缓存**：$atol=rtol=10^{-2}$ 虽便于兼容低精度，却可能放过 FP32 下的细微数值缺陷；且在 2µs 极轻算子上作者亲自承认存在测量噪声导致的伪加速。
  2. **仅评测单次/少量采样与静态 PyTorch Eager 基线**：未纳入多轮编译反馈修复闭环，也未对照各硬件的厂商优化库（如 CANN/XLA 融合图）或理论硬件上限（SOL）。
  3. **类感知示例依赖人工挑选且缺乏形状感知**：仅验证了 5 个具备清晰范例的类别，跨维度（2D→3D）依然失效。

---

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **细粒度能力切片防掩盖原则（面向 `question` & `calibration`）**：强实证表明粗粒度难度分桶（如 KernelBench L1）会把 88.9% 正确率与 13.7% 正确率混为一谈；Judge 审核 Benchmark 覆盖度与区分度时，必须要求按**功能语义维度切片报告**，防止简单子类的通过率掩盖核心难类的 0 分盲区。
- **极短耗时任务的“伪加速”噪声审计（面向 `rule-based-quality`）**：作者在 2µs 激活算子上揭示“略快于基线可能源自计时噪声或框架调度差”，提示 Judge 应对微秒级轻负载设置最小工作量阈值或显著加速门槛（如 >1.10×），避免把噪声判作能力进步。
- **AST 白名单/黑名单防偷梁换柱检测（面向 `rule-based-quality`）**：仓库 `cheating_detection.py` 提供的“仅放行张量分配/视图操作、禁用高层计算原语”的 AST 审计模式，是所有要求“手写底层实现而非调包”类代码基准的可直接复用防作弊守则。
- **编译期 vs 运行期错误迁移识别（面向 `rubric`）**：C++ 类语言把 API 幻觉拦截在 `Compilation@k`，而 Python DSL 把同类错误推迟到 `Pass@k`；跨语言评测不能仅看编译成功率做横向公平对比。

### 对 Builder KB 的可迁移资产
- **插件化后端注册抽象（面向 `env-runtime`）**：通过极简统一接口（初始化/编译/正确性/计时/清理）+ 装饰器注册，将硬件/执行引擎细节与核心题库和评分流程彻底解耦，是 AutoBench 构建跨环境、易扩展执行沙箱的标杆架构。
- **存量基准缺口审计法（面向 `task-framing`）**：从“重分类存量基准 → 对照底层官方原生库（ATen）查漏补缺 → 专家共识剪枝低价值类”的四步造题法，可系统化迁移到其他领域构建高覆盖、无偏置的任务分类体系。
- **维度/形状敏感的示例分层设计（面向 `difficulty-scaling`）**：AscendC Reduce 类“2D 示例无法泛化到 3D 测试”的失败诊断提示 Builder：构造多维张量或结构化输入任务时，应把输入维度/阶数（Rank）作为显式难度轴而非仅按算子名分类。

### 对 Auto-Research 闭环的启示
- **高抽象 DSL 显著放大 Agent 优化杠杆**：对比 AscendC 与 Pallas 的类感知 One-shot 增益曲线可见，当目标语言抽象层级高且把底层调度下放给编译器时，少量领域示例即可带来全类别 >130% 相对提分；Auto-Research 探索系统优化时应优先设计“对 Agent 友好、约束清晰的中高层 DSL 或中间表示”。

---

## 6. 原始资料与溯源

- 原始收集表条目：[09-Infra-Benchmark.md](../../Benchmark-Collection/09-Infra-Benchmark.md)（序号 3）
- 论文（arXiv 2025）：[MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation (arXiv:2507.17773)](https://arxiv.org/abs/2507.17773)
- 官方代码仓库：[wzzll123/MultiKernelBench](https://github.com/wzzll123/MultiKernelBench)（含 `utils/cheating_detection.py` 及后续多硬件扩展记录）
