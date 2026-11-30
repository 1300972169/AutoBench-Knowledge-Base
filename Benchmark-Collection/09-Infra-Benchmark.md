# 9. Infra Benchmark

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

| 序号 | Benchmark名称 | 论文链接 | 发表 | Github链接 | 主要单位 | Google Scholar引用 | Github Star | 内容 |
|---:|---|---|---|---|---|---:|---:|---|
| 1 | KernelBench | [论文](https://arxiv.org/abs/2502.10517) | ICML 2025 | [Github](https://github.com/ScalingIntelligence/KernelBench) | Stanford；Princeton | [412 *](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=A4r7bcEAAAAJ&pagesize=100&sortby=pubdate&citation_for_view=A4r7bcEAAAAJ:9yKSN-GCB0IC) | 1,349 | 给模型 PyTorch 参考实现和输入规格，要求生成可替代的 GPU kernel，论文初版覆盖 250 个机器学习工作负载。通过数值正确性和计时测试，以相对 PyTorch 的加速比及 fast_p（正确且加速超过阈值 p 的任务比例）评分，并支持利用执行与性能分析反馈迭代修改。 |
| 2 | TritonBench | [论文](https://arxiv.org/abs/2502.14752) | ACL 2025 Findings | [Github](https://github.com/thunlp/TritonBench) | 清华；天津大学；哈工大；港科大广州 | [105](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=dT0v5u0AAAAJ&pagesize=100&sortby=pubdate&citation_for_view=dT0v5u0AAAAJ:r5WMYYrv30cC) | 143 | 包含 184 个真实算子组成的 G 通道，以及对齐 PyTorch 接口的 T 通道，要求模型根据算子功能描述与接口生成 Triton 实现。按通道检查调用和执行正确性，并统计相对参考实现的加速比、GPU 效率等指标，评估模型生成高效 GPU 算子的能力。 |
| 3 | MultiKernelBench | [论文](https://arxiv.org/abs/2507.17773) | arXiv 2025 | [Github](https://github.com/wzzll123/MultiKernelBench) | 南京大学；浙江大学 | [34](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=U_yKZbYAAAAJ&pagesize=100&sortby=pubdate&citation_for_view=U_yKZbYAAAAJ:r0BpntZqJG4C) | 75 | 提供 285 个任务、14 类算子，要求模型把 PyTorch 参考模块改写为 NVIDIA GPU、昇腾 NPU 或 Google TPU 上的 kernel 及调用代码。编译后使用相同输入与参考模块对照，按 Compilation@k、Pass@k 和 SpeedUp_α@k 分别评估编译成功、数值正确性和运行加速。 |
| 4 | FlashInfer-Bench | [论文](https://arxiv.org/abs/2601.00227) | arXiv 2026 | [Github](https://github.com/flashinfer-ai/flashinfer-bench) | UW；CMU；NVIDIA；UC Berkeley | [30](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=7nlvOMQAAAAJ&pagesize=100&sortby=pubdate&citation_for_view=7nlvOMQAAAAJ:1yQoGdGgb4wC) | 313 | 基于真实 LLM 推理 trace 提供 kernel 定义、工作负载与参考实现，供 Agent 生成或优化 GPU kernel。按真实输入检查正确性、测量延迟和加速比，并通过 apply() 将优选实现接入 SGLang/vLLM，检验 kernel 优化能否转化为推理系统收益。 |
| 5 | SOL-ExecBench | [论文](https://arxiv.org/abs/2603.19173) | arXiv 2026 | [Github](https://github.com/NVIDIA/sol-execbench) | NVIDIA | [14](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=7nlvOMQAAAAJ&pagesize=100&sortby=pubdate&citation_for_view=7nlvOMQAAAAJ:NJ774b8OgUMC) | 346 | 从 124 个 AI 模型抽取 235 个 CUDA kernel 优化任务，要求 Agent 在 NVIDIA Blackwell GPU 上改写实现并通过数值正确性检查。比较候选实现、固定软件基线和解析计算的硬件 Speed-of-Light 上界，用 SOL Score 衡量性能差距缩小的程度，并提供隔离计时与反作弊检查。 |
| 6 | RSIBench-Infra | [论文](https://arxiv.org/abs/2611.24395) | arXiv 2026 11 | — | ByteDance Seed；清华 AIR；联合 SIA-Lab | [未核实](https://scholar.google.com/scholar?q=RSIBench-Infra%3A+Can+Agents+Optimize+Training+and+Inference+Infrastructure+at+Production+Scale%3F) | — | 提供 20 个生产级任务（16 个推理、4 个训练）和可运行基线，允许 Agent 跨引擎、kernel 与指令层修改软件栈，任务规模最高达 32 个加速器。通过 OCI 镜像层提交改动，在独立评测中检查质量约束并测端到端加速比，评估局部优化能否提升整体训练或推理效率。 |

