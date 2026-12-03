---
object_type: SourceCard
id: src-kernelbench
title: "KernelBench: Can LLMs Write Efficient GPU Kernels?"
short_name: "KernelBench"
year: 2025
authors_or_org: "Anne Ouyang, Simon Guo, Simran Arora, Alex L. Zhang, William Hu, Christopher Ré, Azalia Mirhoseini (Stanford University; Princeton University)"
source_type: benchmark
domains:
  - infra
  - code
raw_categories:
  - "09-Infra-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 4
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2502.10517"
  code: "https://github.com/ScalingIntelligence/KernelBench"
  blog: "https://scalingintelligence.stanford.edu/blogs/kernelbench/"
  dataset: "https://huggingface.co/datasets/ScalingIntelligence/KernelBench"
  social: ""
one_liner: "ICML 2025 奠基性 GPU Kernel 生成评测基准：以 250 个分层 PyTorch 工作负载、可调阈值 fast_p 指标与编译器/Profiler 迭代闭环确立 Infra 基准范式，同时暴露了可变软件基线与早期反作弊缺口。"
status: active
ingested_at: "2026-12-03"
---

# KernelBench: Can LLMs Write Efficient GPU Kernels?

> **Agent 速览**：KernelBench（ICML 2025，Stanford & Princeton）是 LLM 自动化 GPU Kernel 优化领域的奠基性评测框架。论文初版覆盖 **250 个 PyTorch ML 工作负载**（Level 1 单算子 100 题、Level 2 融合序列 100 题、Level 3 完整架构 50 题；后续仓库迭代至 v0.1 并新增 Level 4 HuggingFace 模型与多 DSL/AMD ROCm 支持）。核心贡献是提出将正确性与性能联合度量的可调阈值指标 $\text{fast}_p$，并验证了多轮执行/Profiler 反馈闭环（Iterative Refinement）对低资源语言（CUDA 仅占 The Stack v1.2 的 0.073%）的显著提分效果；但初版仅以 PyTorch Eager 为可变软件基线且缺乏强沙箱反作弊，后续社区与仓库（`kernel_static_checker.py`、Modal 隔离、Harbor/RLVR 适配）正据此补齐工程防线。

---

## 1. 核心问题与方法设计

- **研究动机**：现代 ML 架构（如 Transformer/Mamba）与 AI 硬件演进速度远超人工编写高效 Kernel 的产能（如 FlashAttention 在 Transformer 提出 5 年后才问世，迁移到 Hopper 又耗费 2 年）。传统代码基准仅评判功能正确性或算法渐近复杂度，无法衡量贴近硬件的**真实墙钟加速（wall-clock efficiency）**。
- **任务形式化（PyTorch-to-Kernel 自由粒度转译）**：
  - **输入**：包含 `Model(torch.nn.Module)`（定义 `__init__` 与 `forward()`）以及 `get_inputs()`、`get_init_inputs()`（显式固定张量形状与精度，避免输入规格歧义）的参考 PyTorch 程序。
  - **输出**：替换类 `ModelNew(torch.nn.Module)`，允许模型自由决定优化哪些算子、采用何种粒度（融合、Tiling、共享内存、Tensor Core）及何种语言/库（论文主实验为 PyTorch inline CUDA-C 扩展；仓库扩展支持 `triton`、`cute`、`tilelang`、`thunderkittens` 及 AMD `hip`）。
- **无标准答案的“评测即真值”设计**：KernelBench 为 evaluation-only 基准，刻意不提供固定 ground-truth kernel，因为最优实现随硬件代际、形状和精度动态变化；转而以 PyTorch `Model` 作为**跨硬件可执行语义规范（executable oracle）**，实现全自动可验证。
- **测试时反馈闭环（Test-Time Scaling）**：系统对比两类搜索范式——（1）高温重复采样（Repeated Sampling，$\text{fast}_p@k$）；（2）多轮迭代优化（Iterative Refinement，$\text{fast}_p@N$），每轮向模型反馈上一版代码 $G$、NVCC 编译/执行错误与正确性结果 $E$、以及 PyTorch Profiler 算子耗时分解 $P$。仓库已将其封装为高吞吐多轮引擎 `Caesar`、RLVR 管道 `kernelbench-tinker` 及 Harbor / OpenEvolve 集成。

---

## 2. 评测机制与验证设计（Judge 视角）

- **两阶段程序化验证**：
  1. **功能正确性（Correctness）**：对每个问题生成 `num_correctness = 5` 组指定形状和精度的随机输入张量，比对 `Model` 与 `ModelNew` 的输出等价性。附录 B.2 在 100 个生成 Kernel 上做敏感性实验，验证 5 组与 100 组随机输入的结果完全一致（50 个 5/5 且 100/100 通过，19 个数值失配 0/5 且 0/100，4 个形状失配，10 个运行时错误，17 个编译错误，未观察到部分正确现象），证明对控制流简单的 AI 算子，少量随机输入已具较高检出效率。
  2. **墙钟计时（Performance）**：在独占单卡无其他 CUDA 进程干扰下，先进行 **3 次 warmup**，随后使用 `torch.cuda.Event` 记录 **100 次 trial** 的 `forward()` 耗时并取均值（同时记录 min/max/std，报告变异系数 $\text{CV} = \text{std}/\text{mean} < 3\%$）。加速比定义为 $\text{speedup} = T_{\text{Model}} / T_{\text{ModelNew}}$。
- **核心指标 $\text{fast}_p$（抗饱和连续阶梯）**：
  $$\text{fast}_p = \frac{1}{N} \sum_{i=1}^{N} \mathbb{1}\left(\text{correct}_i \land \{\text{speedup}_i > p\}\right)$$
  - $\text{fast}_0$ 退化为纯功能正确率；$\text{fast}_1$ 为正确且快于基线的任务占比；随模型进步可不断提高阈值 $p$（如 $p=1.5, 2.0$）或替换更强基线（如 `torch.compile` 的 `default`/`reduce-overhead`/`max-autotune` 模式），避免传统二值基准快速饱和。
  - 论文亦指出一个重要基线陷阱：在 Level 1 小算子上，`torch.compile`（默认 Inductor）因可复现的运行时调度开销（非编译耗时）有时反而慢于 PyTorch Eager，导致模型相对 `torch.compile` 的 $\text{fast}_1$ 虚高（如 DeepSeek-R1 L1 达 38% vs Eager 12%）。
- **反作弊与评测加固演进（v0 → v0.1 / 仓库现状）**：
  - 论文初版（v0）未内置系统化反作弊防线；仓库 `EVAL.md` 与 `src/kernelbench/kernel_static_checker.py` 明确警示 RL 训练与进化搜索中的 Reward Hacking 风险（引用 Kevin 与社区审计），并新增正则静态检查器拦截三类绕过作弊：（1）`try-except` 异常回退至 PyTorch；（2）继承参考类并写 `pass` 绕过；（3）违规调用高层 PyTorch 算子或未真正使用目标后端原语。
  - 同时引入云端 Modal 标准化隔离执行、NVIDIA NCU Profiling 支持、`timing.py` 多计时模式对照（`cuda_event`、`triton.testing.do_bench`、`host_time`），以及实验性 Roofline 合理性校验工具 `simple-torchroofline`（“超过 cuDNN 10% 即应怀疑作弊”）。

---

## 3. 任务/环境与数据构造机制（Builder 视角）

- **三级递增难度构造（论文初版 250 题 + 仓库 Level 4）**：
  - **Level 1（100 题，单基础算子）**：矩阵乘、卷积、激活、归一化、损失函数等底层原语。挑战在于 PyTorch 底层已调用闭源专家库（如 cuBLAS/cuDNN），超越基线极难，但成功即意味着开源替代方案。
  - **Level 2（100 题，3–6 个算子序列）**：如 `Conv + Bias + ReLU`、`Matmul + Scale + Sigmoid`，重点检验算子融合减少 HBM 读写的能力，直接对标 `torch.compile` 规则式融合。
  - **Level 3（50 题，端到端模型架构）**：从 GitHub（`pytorch`、`huggingface/transformers`、`pytorch-image-models`）精选的完整网络（如 AlexNet、VGG、MobileNet、MiniGPT、Mamba），需要算法级重构（类比 FlashAttention），远超编译器启发式规则范围。
  - **Level 4（仓库扩展，20 题 HuggingFace 模型）**：面向现代开源生态完整模型的进阶挑战。
- **环境与规格设计特点**：
  - 每个任务自包含 `Model` + `get_inputs()` + `get_init_inputs()`，天然跨硬件可移植（论文在 L40S 主测，同时在 A10G/H100 等多卡做泛化对比）。
  - 工程上采用 CPU 并行编译缓存（`build_cache=True`）与多 GPU 异步编排器（Appendix H），解耦编译瓶颈与 GPU 计时，支持高吞吐批评测与 RLVR 奖励计算。
- **上下文信息注入设计**：支持在提示词中模块化注入（1）极简 `add` One-shot 格式示例；（2）硬件优化 Few-shot 示例（融合 GeLU、Tiled Matmul、Minimal FlashAttention 共享内存管理）；（3）目标 GPU 硬件参数（型号、带宽、TFLOPS、SM/Warp/Thread-block 概念）。

---

## 4. 关键实验结论与局限 / 边界

- **主实验硬件与软件基线**：裸金属 NVIDIA L40S（48 GB HBM，300W，Ada Lovelace），Python 3.10，PyTorch 2.5.0+cu124，CUDA 12.4，FP32 主测（仓库已扩展 FP16/BF16）。
- **One-shot 贪婪基线（$\text{fast}_1$ vs PyTorch Eager，L1 / L2 / L3）**：
  - 前沿推理模型领先但整体远不及格（均值 <20%）：**DeepSeek-R1**（12% / 36% / 2%）、**OpenAI o1**（10% / 24% / 12%）；
  - 非推理模型更弱：**Claude 3.5 Sonnet**（10% / 7% / 2%）、**DeepSeek-V3**（6% / 4% / 8%）、**GPT-4o**（4% / 5% / 0%）、**Llama 3.1-405B**（3% / 0% / 2%）、**Llama 3.1-70B**（3% / 0% / 0%）。
  - 推理模型主要降低了编译/运行时执行错误（总失败率 <55% vs 非推理 >70%），但所有模型在**功能数值正确性**上同样挣扎。
- **Test-Time Scaling 收益（预算 = 10 次调用 vs 100 次采样）**：
  - **重复采样**：DeepSeek-V3 在 Level 2 上 $k=100$ 将 $\text{fast}_1$ 从 4% 提升至 37%，但对基座固有能力为零的子类（如 L1 中 34 个卷积变体）采样 100 次仍 0 解。
  - **迭代优化（$N=10$，$G+E+P$）**：在 6 组模型×层级对比中有 5 组优于等预算重复采样；**DeepSeek-R1** 在 L1 / L2 / L3 的 $\text{fast}_1$ 从 12% / 36% / 2% 跃升至 **43% / 72% / 18%**，且在 L1/L2 上功能正确率超 90%。但反馈收益强依赖基座能力（Llama 3.1-70B 与 DeepSeek-V3 未必稳定受益于 Profiler 反馈）。
- **硬件上下文与优化涌现**：
  - Few-shot 硬件示例促使 o1 在 77% 的 GEMM 变体中尝试 Tiling，但激进优化推高编译/执行错误，反而拉低整体 $\text{fast}_1$；
  - 注入硬件规格后，R1 在 ~50% 的 L1 矩阵乘中尝试 `wmma` 指令，但绝大多数编译失败，**全实验未观察到成功利用 Tensor Core 指令的正确解**；
  - 跨硬件泛化弱：R1 在 L2 上的 $\text{fast}_1$ 于 L40S 为 36%，换到 A10G 变为 47%。
  - 少量亮点案例：稀疏/对角矩阵乘跳过零元素获 **13×** 加速；GELU 融合 2.9×；共享内存优化余弦相似度 2.8×。
- **核心局限与后续演进边界**：
  1. **软件基线漂移与无硬件上限锚定**：仅比对 PyTorch Eager 无法区分“基线本身极慢（如对角矩阵乘未利用稀疏性）”与“真正接近硬件极限”，后续被 `SOL-ExecBench` 的硬件 Speed-of-Light 指标修正。
  2. **任务时效性与粗粒度分类缺陷**：Level 3 偏向旧架构（AlexNet/VGG/ResNet/MiniGPT），默认 FP32 且不含反向传播与现代 FP8/FP4；Level 1 将激活函数与卷积混在同一层级，掩盖了算子间巨大难度方差（后被 `MultiKernelBench` 批判并细分为 14 类）。
  3. **初版沙箱隔离与反作弊不足**：未锁 GPU 频率、未清 L2 Cache、缺少防异步流/缓存作弊机制，直接使用易在 RL/进化搜索中被 Hack。

---

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **可调阈值复合评分范式（$\text{fast}_p$，面向 `rubric` & 抗饱和）**：将硬性正确性门控 $\mathbb{1}(\text{correct}_i)$ 与连续效率阈值 $\{\text{speedup}_i > p\}$ 乘积耦合，单公式同时输出正确率曲线（$p=0$）与加速分布曲线（AUC），避免模型用“慢但对”或“快但错”刷分，可直接迁移至所有带成本/时延约束的 Agent 评测。
- **基线选择审计意识（面向 `rule-based-quality`）**：揭示 `torch.compile` 在小算子上因框架调度开销反而慢于 Eager 的反直觉现象——Judge 在审查性能类基准时，必须核验 baseline 是否存在框架病理开销导致加速比虚高。
- **轻量反作弊防线清单（面向 `rule-based-quality`）**：从 `kernel_static_checker.py` 提炼“异常回退（`try-except`）”、“继承透传（`pass`）”与“调用禁令高层 API”三类高频静态作弊模式，以及“物理 Roofline 合理性阈值警报”作为 Judge 异常高分复核触发器。
- **随机测试充分性校准实证（面向 `solvability` / `rule-based-quality`）**：通过 5 组 vs 100 组随机输入的一致性消融，提供计算类任务测试集规模的实证校准范式（而非拍脑袋选测试条数）。

### 对 Builder KB 的可迁移资产
- **Executable Oracle 替代静态标准答案（面向 `ground-truth`）**：对于最优解依赖运行环境、版本或硬件的开放优化题，直接以简洁可读的参考程序 + 明确输入构造器（`get_inputs()` / `get_init_inputs()`）作为单一语义真值源，避免标准答案过时。
- **原子 → 组合 → 端到端三级阶梯构造（面向 `task-framing` & `difficulty-scaling`）**：L1 原语 / L2 组合融合 / L3 全架构的三级结构提供清晰的复杂度梯度，且支持通过提高指标阈值 $p$ 实现“题库不变、难度自动爬坡”的抗饱和机制。
- **高吞吐评估解耦架构（面向 `env-runtime`）**：将 CPU 编译与 GPU 计时解耦、配合构建缓存与无服务器容器（Modal/Harbor），是大规模 Agent 评测与 RL 奖励环境的基础工程模板。

### 对 Auto-Research 闭环的启示
- **反馈信号粒度决定自我改进上限**：KernelBench 证明“编译错误 + Profiler 耗时分解（$G+E+P$）”显著优于盲目多采样（Repeated Sampling），但当进入功能数值失配阶段时，因数值误差反馈不如编译器报错精细，迭代收益趋于停滞——提示 Auto-Research 闭环必须设计**诊断级细粒度反馈**而非仅返回标量 Pass/Fail。
- **激进优化与正确性的探索-利用权衡**：注入高阶优化示例虽能激发 Tiling/WMMA 尝试，却因编译失败率上升拉低单次得分，说明 Auto-Research 需将“探索性变异”与“执行验证棘轮（Ratchet）”解耦，仅保留验证通过的更优解。

---

## 6. 原始资料与溯源

- 原始收集表条目：[09-Infra-Benchmark.md](../../Benchmark-Collection/09-Infra-Benchmark.md)（序号 1）
- 论文（ICML 2025）：[KernelBench: Can LLMs Write Efficient GPU Kernels? (arXiv:2502.10517)](https://arxiv.org/abs/2502.10517)
- 官方代码仓库：[ScalingIntelligence/KernelBench](https://github.com/ScalingIntelligence/KernelBench)（含 `EVAL.md` 与 `src/kernelbench/kernel_static_checker.py`）
- 数据集与博客：[HuggingFace Dataset](https://huggingface.co/datasets/ScalingIntelligence/KernelBench) · [Stanford Blog](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [v0.1 Release Blog](https://scalingintelligence.stanford.edu/blogs/kernelbenchv01/)
