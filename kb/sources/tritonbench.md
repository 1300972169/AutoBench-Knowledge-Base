---
object_type: SourceCard
id: src-tritonbench
title: "TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators"
short_name: "TritonBench"
year: 2025
authors_or_org: "Jianling Li, Shangzhan Li, Zhenye Gao, Qi Shi, Yuxuan Li, Zefan Wang, Jiacheng Huang, Haojie Wang, Jianrong Wang, Xu Han, Zhiyuan Liu, Maosong Sun (清华大学; 天津大学; 哈尔滨工业大学; 香港科技大学(广州))"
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
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 4
  builder: 5
  autoresearch: 3
verification_paradigm: execution-sandbox
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2502.14752"
  code: "https://github.com/thunlp/TritonBench"
  blog: ""
  dataset: "https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a"
  social: ""
one_liner: "ACL 2025 Findings 首个面向 Triton DSL 算子生成的双通道基准：以 184 个真实 GitHub 算子（G）+ 166 个 PyTorch 接口对齐算子（T）互补覆盖高频与长尾场景，引入多分支测试与硬件理论峰值 GPU Efficiency 指标。"
status: active
ingested_at: "2026-12-03"
---

# TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators

> **Agent 速览**：TritonBench（ACL 2025 Findings，清华/天大/哈工大/港科大广州）是首个系统评测 LLM 生成 **Triton DSL GPU 算子**（`@triton.jit` kernel + Python wrapper）的基准。为克服单一数据源分布偏置，它首创**双通道互补架构**：**TritonBench-G**（从 GitHub >100 Star 仓库人工清洗调试的 **184 个真实算子**，偏高频核心算子）与 **TritonBench-T**（基于 The Stack v2 频率分层采样并合法组合的 **166 个 PyTorch v2.6.0 对齐算子**，覆盖长尾与融合算子）。评测端在传统功能正确性之外，提出区分**调用正确率（Call Acc）**与**执行正确率（Exec Acc）**，并结合 HPC 专家标注的字节/FLOPs 公式与 `triton.testing.do_bench` 扫描张量尺度计算**硬件理论峰值利用率（GPU Efficiency）**。

---

## 1. 核心问题与方法设计

- **研究动机**：Triton 凭借块级（block-based）Python 风格抽象被 vLLM、LightLLM、Liger-Kernel、Unsloth 等主流框架广泛采用，但仍需开发者精细控制指针算术、内存合并与并行调度。通用代码 LLM 在 Python 上已接近人类，却因 DSL 规范稀缺与 GPU 并行语义复杂，在 Triton 生成上几乎空白且缺乏系统评测。
- **双通道互补设计（G + T）**：
  - **TritonBench-G（GitHub Real-World Channel，184 题）**：反映工业界真实开发需求，但分布高度集中于少数热点算子（Attention 20.0%、MatMul 10.9%、LayerNorm 6.5%、SoftMax 3.8%），且整体难度偏高（d3 占 35.3%，d4 占 45.7%）。
  - **TritonBench-T（PyTorch-Aligned Channel，166 题）**：面向公开仓库覆盖不足的长尾算子，直接与 PyTorch v2.6.0 接口与文档对齐，难度分布更平滑（d1 13.3%、d2 22.3%、d3 32.5%、d4 29.5%、d5 2.4%），通过合法串联单算子专门考察融合潜力。
- **多粒度指令与 8k 训练/RAG 语料**：
  - 仓库同时提供 Simple 与 Complex 两档 Alpaca 格式指令（`*_simp_alpac_v1.json` / `*_comp_alpac_v1.json`），且故意采用显著长于 HumanEval/MBPP 的详尽需求描述（G 通道指令均值 ~297–470 tokens），还原真实工程规格。
  - 配套构建 **8k Triton 语料**用于 SFT 与 BM25 One-shot 检索：4,024 条去重 GitHub 爬取数据（`train_crawl.json`，用 CodeBertScore 严格去重防评测集泄漏）+ 4,133 条由高层抽象编译器 **Ninetoothed（九齿）** 自动合成的合法 Triton 代码（`train_synth.json`）。

---

## 2. 评测机制与验证设计（Judge 视角）

- **分层串行评测管道（仓库 4 步流程）**：
  1. **代码相似度（仅 G 通道）**：使用 **CodeBLEU**（N-gram、weighted N-gram、AST syntax、dataflow 四项各占 0.25 权重）作为参考实现相似度的辅助佐证信号。
  2. **调用正确率（Call Accuracy，`0_call_acc.py`）**：检验生成的 Triton 代码能否在无报错情况下完成编译与函数调用。
  3. **执行正确率（Execution Accuracy，`1_exe_acc.py`）**：基于 PyTorch 生成 GPU 随机张量测试集，检验各测试分支的输出与参考算子的一致性。**关键设计**：针对含多控制流分支的算子，LLM 辅助生成并经人工调试的测试脚本强制覆盖所有执行分支（G 通道平均 **3.6 个测试分支/算子**，限制 ≤4 分支且将各分支结果存入 `test_case_n` 字典逐一比对），避免单分支盲测漏检。
  4. **性能与硬件效率（`2_efficiency.py`）**：仅对正确执行的算子统计两项指标：
     - **相对加速比（Speed Up）**：$\text{SpeedUp}(gen) = t_{ref} / t_{gen}$。
     - **GPU Efficiency（早期硬件利用率锚定雏形，Appendix B）**：由 HPC 专家为 G 通道每个算子手工标注随输入张量维度变化的**总访存字节数（Bytes）**与**总浮点运算数（FLOPs）**；采用 `triton.testing.do_bench` 逐步增大 warmup 与重复次数直至耗时稳定（多数算子运行数十万次），在**多组递增尺寸的张量**上扫描运行，分别除以时间得实测吞吐（GB/s 与 TFLOPS），再除以 NVIDIA A100 Tensor Core GPU 理论峰值取比率，以性能报告中的**峰值利用率**作为算子最终 GPU 效率分。
- **基准自身参考解的质量审计（Benchmark Self-Audit）**：作者先用 GPU Efficiency 给 G 通道 184 个人类参考算子“打分”，发现人类算子平均 GPU 效率为 **43.0%**，且有 **19.6%** 专业程序员编写的 GitHub 算子效率低于 10%——这一量化审计直接暴露了“开源参考解本身参差不齐”的事实，也为后续基准向硬件上限演进埋下伏笔。
- **精细化错误归因体系（16 小类 → 4 大类）**：仅统计编译器/运行时抛出的 16 类错误并聚合为 `Syntax`、`Attr&Type`、`Name&Ref` 与 `Run&Logc`（含 `CompilationError` 与输出失配 `ResultsError`），用于诊断模型在不同检索设置下的退化原因。

---

## 3. 任务/环境与数据构造机制（Builder 视角）

- **TritonBench-G 三步构造流水线（过滤 → 人工精修 → 规格与测试生成）**：
  1. **高质量源筛选**：爬取 >100 Stars 的 95 个 Triton GitHub 仓库（845 个 Python 文件），用带严格规则的 Filtering Prompt（要求提取 `@triton.jit` 内核及调用包装器，丢弃第三方自定义装饰器及嵌套在函数体/字符串内的假阳性）筛选出 250 个候选文件。
  2. **人工深度重构与去重**：人工补全缺失组件、拆分同文件多算子、为无包装器的纯 kernel 补写 Python wrapper、逐个调试运行，并用 **CodeBertScore** 去重，最终精炼至 **184 个高质量独立可执行算子**。
  3. **双维难度分级与双专家复核**：使用 Difficulty Prompt 从**内存布局复杂度**（tiling、转置、地址对齐、缓存利用、全局访存次数）与**计算调度复杂度**（指令并行、计算-访存流水、线程块设计、线程间通信、分支发散）两维度 1–5 分打分取均值上取整（`d1`–`d5`），再由两位领域专家人工核验；结果显示代码行数（26 → 250 行）、token 数（369 → 4581）、参数量随 `d1`–`d5` 单调递增。
- **TritonBench-T 频率分层 + 合法组合合成流水线**：
  1. 从 PyTorch v2.6.0 筛选需 GPU 交互的算子，基于 **The Stack v2** 真实代码出现概率（阈值 45%）划分高频（common）与低频（uncommon）算子，各采样 **40 个**。
  2. 按“高频+高频 / 高频+低频 / 低频+低频”构造类型与形状衔接合法的组合融合序列，最终形成 **166 个算子**；直接复用官方 PyTorch 文档拼接生成指令，大幅降低人工编写规格成本。
- **反泄漏隔离**：对配套 8k 训练/检索语料使用 CodeBertScore 系统剔除与 TritonBench-G 高相似样本。

---

## 4. 关键实验结论与局限 / 边界

- **评测环境**：单卡 **NVIDIA A100**（`triton=3.1.0`, `torch>=2.5.1`），评测零样本（zero-shot）与 BM25 检索单样本（one-shot）两类设置；开源小模型（Qwen2.5-Coder-7B、DeepSeek-Coder-6.7B）额外评测 8k 语料 SFT 后版本（3 epochs, lr=5e-5）。
- **TritonBench-G 主结果（Zero-shot / One-shot）**：
  - 未微调的代码小模型几乎全灭（Qwen2.5-Coder-7B 与 DeepSeek-Coder-6.7B 执行正确率均为 **0.00% / 0.00%**）；经 8k 语料 SFT 后分别升至 4.89% / 10.87% 与 9.87% / 11.96%（且 Qwen-sft 正确子集平均加速比达 1.56×，因通过题偏简单）。
  - 通用前沿推理模型领先但绝对值仍极低：**GPT-o1** 执行正确率 **14.23% / 23.91%**（SpeedUp 0.92× / 1.14×，GPU Eff 54.25% / 46.37%）；**DeepSeek-R1** 为 **13.05% / 22.83%**（SpeedUp 1.11× / 1.22×）；**Claude-3.5-Sonnet** 为 **9.79% / 19.57%**（One-shot SpeedUp 1.54×）；**GPT-4o** 为 10.33% / 16.84%。
  - One-shot 检索对 G 通道带来约 **+10%** 正确率跃升（主要集中在 Attention/Softmax 密集的 `d4` 级），且 Call Acc 与 Exec Acc 高度贴近，说明一旦调用成功极少出现数值错误。
- **TritonBench-T 主结果（Zero-shot / One-shot）**：
  - 难度显著低于 G 通道：**DeepSeek-R1** 零样本执行正确率最高达 **53.01%**（One-shot 降至 45.78%，但平均加速比达 **1.91×**，主要归功于多算子融合减少显存读写）；**GPT-o1** 为 **32.53% / 43.37%**（SpeedUp 1.21× / 1.10×）；**Claude-3.5-Sonnet** 为 29.52% / 37.95%；**GPT-4o** 为 36.75% / 32.53%。
  - **跨源检索负迁移发现**：因为检索库源自 GitHub 而 T 通道源自 PyTorch，One-shot 反而导致 DeepSeek-R1（-7.23%）、GPT-4o、Qwen2.5-72B 等多个模型在 T 通道准确率下降；同时错误谱显示 One-shot 普遍降低 `Run&Logc` 错误却显著推高 `Name&Ref` 与 `Syntax` 错误（受不完全匹配的检索示例干扰）。
- **核心局限与边界**：
  1. **单一硬件与单编程语言**：论文明确指出全部评测仅在 NVIDIA A100 上完成，且仅覆盖 Triton 一种 DSL。
  2. **无硬件级反作弊与选择偏置**：SpeedUp 与 GPU Efficiency 仅在各模型“各自通过的子集”上求平均（论文亦坦言 SFT 小模型 SpeedUp 高达 1.56× 系因其仅通过了简单算子所致），横向比较存在幸存者偏差；且缺少独立进程隔离、锁频、清 L2 与防 PyTorch 回退作弊校验。
  3. **多算子融合粒度有限**：相较 `KernelBench` L3 或生产推理引擎，仅覆盖单算子与小规模 PyTorch 算子组合，不含模型级/系统级负载。

---

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **多分支覆盖测试约束（面向 `rule-based-quality` & `solvability`）**：避免仅用默认参数测一条快乐路径；要求单测显式触发算子全部控制流分支（并做上限约束与字典化输出校验），可泛化到任意复杂函数/工具接口的自动化单测审计。
- **参考真值自身的质量分布体检（面向 `solvability` & `calibration`）**：在发布基准前，先用硬件效率指标反向评估人类参考实现（发现 19.6% 参考解效率 <10%），防止将低质参考解奉为绝对上限。
- **幸存者偏差警示（面向 `rubric` & `calibration`）**：性能指标若仅在“各模型通过题子集”上求平均，会导致弱模型因只做对简单题而获得虚高的平均加速比/GPU 效率（如 7B SFT 模型 1.56× > GPT-o1 1.14×）。Judge 在审核性能类聚合指标时必须强制检查是否对未通过题赋零或采用全集指标（如 `fast_p` / SOL Score）。
- **多尺度扫参稳定计时协议（面向 `rule-based-quality`）**：通过递增张量尺寸绘制性能饱和曲线并动态拉长 warmup/repeat 至方差收敛，避免在极小输入上受 launch overhead 支配得出失真效率评估。

### 对 Builder KB 的可迁移资产
- **双通道互补采样配方（真实挖掘 + 分布补盲，面向 `task-framing`）**：真实仓库挖掘（G 通道）保业务保真度但天然长尾缺失；基于语料频率分层的程序化组合合成（T 通道）专门补齐低频与融合盲区——两通道配对是解决“真实度 vs 覆盖均衡性”矛盾的通用造题范式。
- **领域语义驱动的难度评分 Rubric（面向 `difficulty-scaling`）**：用显式可拆解的领域复杂度维度（访存布局复杂度 + 计算调度复杂度）引导 LLM 预打分 + 专家校准，并用代码结构统计量（行数/参数/算子数）做单调性检验，验证难度分级有效性。
- **编译器驱动的合成语料 + 语义去重防泄漏（面向 `ground-truth` & `probe-filtering`）**：利用领域编译器（Ninetoothed）批量生成语法/语义保证合法的训练与检索样本，并用 CodeBertScore 双向去重确保训练/RAG 集与测试集零泄漏。

### 对 Auto-Research 闭环的启示
- **跨源 RAG 负迁移现象**：TritonBench-T 的对比实验证明，当检索库与目标任务分布失配时，One-shot 示例反而引入 `Name&Ref` / `Syntax` 幻觉拉低强推理模型表现（DeepSeek-R1 降 7.23%）——提示 Auto-Research 中的经验检索（Experience Retrieval）必须基于同分布/同类别精准路由，而非盲目全库 BM25 召回。

---

## 6. 原始资料与溯源

- 原始收集表条目：[09-Infra-Benchmark.md](../../Benchmark-Collection/09-Infra-Benchmark.md)（序号 2）
- 论文（ACL 2025 Findings）：[TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators (arXiv:2502.14752)](https://arxiv.org/abs/2502.14752)
- 官方代码仓库：[thunlp/TritonBench](https://github.com/thunlp/TritonBench)
- 官方数据集集合：[HuggingFace TritonBench Collection](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)
