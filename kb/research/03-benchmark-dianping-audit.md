---
object_type: ResearchSynthesis
id: res-benchmark-dianping-audit
title: "首版「Benchmark 大众点评」：六大领域 22 套基准跨维质量审计与 Phase-2 靶向建库指南"
research_type: benchmark-audit
kb_target:
  - judge
  - builder
  - meta
sources_covered: 36
status: active
last_updated: "2026-12-03"
---

# 首版「Benchmark 大众点评」：六大领域 22 套基准跨维质量审计与 Phase-2 靶向建库指南

> **给 `Builder Agent` 与 `Judge Agent` 的使用说明**：本报告是 AutoBench 知识库首版**「Benchmark 大众点评」**，以 AutoBench 四维评判标尺——**$s^{(1)}$ Question（问题真实性与构念效度）**、**$s^{(2)}$ Rubric（判分粒度、权重与对齐度）**、**$s^{(3)}$ Solvability（无歧义与可解核验）**、**$s^{(4)}$ Rule-based Quality（代码健壮性、沙箱隔离与反作弊）**——外加 **Verifier 范式、Harbor/沙箱就绪度、反作弊强度与饱和风险**，对库内全部 **22 套垂域 Benchmark** 进行不留情面的横向审计（明确给出“最值得抄的精华”与“千万别踩的硬伤”），并在第四节直接输出面向 AutoBench Phase-2 目标领域（**Infra、表格问答/Office-Excel、写作风格/开放域、Finance、Retrieval**）的实战建库配方。

---

## 一、审计标尺与星级定义（Audit Rubric）

为确保跨领域“大众点评”客观可核查，四维评级（`S / A / B / C`）严格依据 `kb/sources/*.md` 一手实证证据给出：
- **`S`（行业标杆）**：存在可复现工程机制与一手量化校准证据（如人工一致率、红队审计、物理极限锚定或双盲防泄漏隔离），可直接作为 AutoBench P0 模板复用；
- **`A`（成熟可靠）**：机制完整且有实证支撑，但存在明确可指出的边界局限（如单次运行、局部模型/平台依赖或少量覆盖缺口）；
- **`B`（有亮点但存在明显短板）**：在核心维度做出创新，但伴随已暴露的评测失真、反作弊缺口、样本/语料漂移或工程复现障碍；
- **`C`（高风险 / 反面教材警示项）**：存在一手披露的严重漏洞、缺失评测 Harness 或易被捷径击穿的结构隐患。

---

## 二、22 套垂域 Benchmark 全景「大众点评」总表

### 2.1 Finance（财务与投行 · 3 套）

| 基准 | 规模与形态 | $s^{(1)}$ Question | $s^{(2)}$ Rubric | $s^{(3)}$ Solvability | $s^{(4)}$ Rule / Anti-Hack | Verifier 范式 | 沙箱 / Harbor 就绪 | 反作弊强度 | 饱和风险与 Headroom |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| [BankerToolBench](../sources/bankertoolbench.md) | 100 项端到端投行多文件交付（502 从业者，均 5 h） | **S**（JTA 蓝图对齐真实初级投行全流） | **S**（均 150 条 1/3/5/10 权重 + Agent 查公式，$\kappa=0.756$ 超人类 0.692） | **A**（四专家闭环 + 终审一票否决） | **A**（Harbor+断网离线 MCP；但 IF 维 FPR 39.6%） | `hybrid-rule-plus-rubric`（Gandalf Agent-as-Judge） | **高**：Harbor + Docker + 3 本地冻结历史日期 MCP（30–50 GB） | **A**（Canary GUID + 私有池 + 公式审计防硬编码） | **极低**：GPT-5.4 仅 **58.1**，客户可用率 **0%**，Critical 全过仅 **2%** |
| [BizFinBench.v2](../sources/bizfinbench-v2.md) | 28,860 题中美股市双语（8 离线 + 2 在线） | **A**（真实平台日志聚类 + 保留噪声扰动） | **B**（纯规则容差 1%/10% + 在线夏普/回撤，但离线质检标准未公开） | **A**（一线+十年专家三组复核，含无解题） | **B**（无 Judge 漂移，但正则抽取对格式脆弱易误杀） | `deterministic-code` | **中**：离线脚本开箱（GAGE），在线 PAA 含滑点/手续费仿真 | **B**（在线实时时间窗抗污染；离线单步易受格式影响） | **低–中**：GPT-5 零样本 **61.5%** vs 专家 **84.8%**；PAA 5/6 商业模型亏钱 |
| [FinMathBench](../sources/finmathbench.md) | 148 种子公式 → N1–N4 DAG（论文 946 题；开源 90 例） | **B**（纯公式数学包装，拼接文本模板化） | **B**（精准数值，但开源仓库缺独立评测 Harness） | **A**（6 道生成期可执行校验 + 单位/舍入拦截） | **B**（Groovy 精确真值，但 `buildN3` 源码有 `i==j` 笔误） | `deterministic-code` | **低**：仅开源 Java 数据生成器，无容器/评测栈 | **A**（Mask-for-Solve 反向遮蔽 + 50% 表格/万元变换防背题） | **低（高阶）**：GPT-4o N1 **72.9%** → N4 骤降至 **14.0%** |

### 2.2 Code（软件工程与规格测试 · 2 套）

| 基准 | 规模与形态 | $s^{(1)}$ Question | $s^{(2)}$ Rubric | $s^{(3)}$ Solvability | $s^{(4)}$ Rule / Anti-Hack | Verifier 范式 | 沙箱 / Harbor 就绪 | 反作弊强度 | 饱和风险与 Headroom |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| [SpecEngineeringBench](../sources/specengineeringbench.md) | 100 实例 / 78 Python 仓 / 531 共存真实 Bug | **S**（去 Issue/无定位线索，纯中性 PRD + 多缺陷共存） | **S**（Task1 四维拆出 F2P；Task2 整 Bug 跨文件全命中） | **A**（PR 真实修复派生；偶见未记录真 Bug 误扣） | **A**（Harbor v0.23 + `nftables` 禁网 + 双快照；但 Task2 未重放 `repro.sh`） | `execution-sandbox` | **极高**：Harbor v0.23.0 双独立镜像 | **A**（物理分离 + 防跳过崩溃样本 `--require-complete`） | **极低**：F2P 仅 **26.36%**，跨文件定位 **2.00%–7.84%**，全 Bug 找全 **4%–11%** |
| [SWE-Gym](../sources/swe-gym.md) | 2,438 真实可执行仓库题（11 Python 仓，6 TB） | **A**（真实 GitHub Issue；但 pandas 占 ~1/3 且限单语言） | **B**（传统 F2P/P2P 二值 + 可训 ORM Verifier） | **A**（200 人工小时配通真实复杂依赖防幸存者偏差） | **C**（官方明确警告含 `SWE-bench #465` **Git 历史泄漏漏洞**，需自行清洗） | `execution-sandbox` | **中–高**：预构建 Docker（6 TB 存储门槛极高） | **C**（原版镜像未清理未来 commit/reflog 极易被 Hack） | **中**：开源 32B + ORM Best@16 达 **32.0%**（Verified），单 Issue 模式已渐被多缺陷范式超越 |

### 2.3 Cowork / Office / Long-Horizon（职场协同与办公交付 · 4 套）

| 基准 | 规模与形态 | $s^{(1)}$ Question | $s^{(2)}$ Rubric | $s^{(3)}$ Solvability | $s^{(4)}$ Rule / Anti-Hack | Verifier 范式 | 沙箱 / Harbor 就绪 | 反作弊强度 | 饱和风险与 Headroom |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| [FrontierCowork](../sources/frontiercowork.md) | 120 题 / 6 专业领域 / 21 任务形态（3–16 阶段） | **S**（时空六维挑战 + 反事实检验，均交织 3.9 项挑战） | **A**（5 域程序化 + Media 主动交互 VLM；但 Media 缺人机一致率） | **S**（Completeness Gate 确保每条隐测可从可见材料推导） | **S**（六道门禁 + Verifier 四联测 + 原地改数重算 + 哈希收据锁） | `hybrid-rule-plus-rubric` | **极高**：Harbor + `steps/<stage>/` 动态挂载 + 本地 Email/ERP | **S**（断网 + 原地改数防硬编码 + 留白防幻觉 + 冻结草稿锁） | **极低**：10 款前沿系统最高 GPT-6.2 Astra 仅 **58.2**（Comm 均值 **24.5**） |
| [EvoCowork](../sources/evocowork.md) | 240 题四模态原生 Office + RSI 分区（90/30/60/60） | **A**（11 开源重构，532 原生交付物，含 60 跨文件协同） | **A**（0.7 代码 + 0.3 VLM，240 份三盲人工审计 $\alpha \ge 0.969$） | **A**（96 题双盲抽审修订，但 Document 有 20/60 零分地板） | **B**（720 次白盒审计，但 Excel/Word 空/坏输出残留正分或负分，白盒仅 0.43–0.88） | `hybrid-rule-plus-rubric` | **极高**：Harbor 0.21.0 + `freeze_benchmark_release` 不可变锁 | **A**（泄漏连通分量分区 + 常量换公式扣 21–25%；ACE 触及双写边缘） | **极低**：GLM 5.3 最佳 **42.25**（Cross-office **30.62**，Expert 仅 **3.54–6.06**） |
| [OmegaUse-OfficeVal](../sources/omegause-officeval.md) | 100 题长程办公交付（均 2.32 h / $6.86） | **S**（1,715→100 四级专家漏斗 + 实测双经济信号） | **S**（219 可用性硬熔断 × 2,009 ±1/±3/±5 修复成本加权 + 价值加权榜） | **A**（3/3 专家全票准入 + 四类人机分歧消解，未报终版一致率） | **A**（纯代码无漂移 + ZIP 防炸弹；6 题需 Windows COM 跨平台受限） | `deterministic-code` | **中–高**：Docker + LibreOffice（94 题跨平台 / 6 题依赖 Windows COM） | **A**（反破坏负权惩罚 + 无 LLM 漂移；初版细则严苛致人类仅 27.79） | **极低**：最强 LLM（GLM-5.2）**17.91** vs 初级人类 **27.79** |
| [CoworkEnv](../sources/coworkenv.md) | 12 服务目录合成多服务训练/评测环境（602/263 ID） | **A**（覆盖 6 家族，含矛盾证据安全拒答与 `mock_today`） | **B**（5 原语工具/审计确定性 Grader，但不检验正文语义） | **A**（6 道硬检 + Teacher 三桶去 `UNSOLVABLE`） | **A**（Synthetic Grading 三联测 + 数值/标识符双层泄漏扫描） | `execution-sandbox` | **中**：Harbor + MCP Bridge（开源缺完整 Mock 服务与 RL 栈） | **A**（Generator-Discriminator 隔离定标 + 禁令工具归零） | **低–中**：PocketWorker-8B 在 Claw-Eval 达 **64.1**，ClawMark 仅 **19.4**（GPT-5.4 **56.7**） |

### 2.4 Infra（GPU 算子与分布式系统优化 · 6 套）

| 基准 | 规模与形态 | $s^{(1)}$ Question | $s^{(2)}$ Rubric | $s^{(3)}$ Solvability | $s^{(4)}$ Rule / Anti-Hack | Verifier 范式 | 沙箱 / Harbor 就绪 | 反作弊强度 | 饱和风险与 Headroom |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| [RSIBench-Infra](../sources/rsibench-infra.md) | 20 题生产跨栈全系统（1.7B–2.8T，至 32 卡异构）+ 5 题 Lite | **S**（直接瞄准 RSI 端到端算力瓶颈，官方生产配方） | **S**（AISimulate 系统 SOL + 1.10× 抗抖动 + 三权分立质量/合规门控） | **S**（正负控制准入校准验证 Verifier 自身无盲区） | **S**（OCI 镜像层 + 三作业物理隔离 + 独立合规审查抓 TTS 改参） | `execution-sandbox` | **高（架构）/ 低（开源）**：Harbor + OCI，但尚未开源代码且满配需 32 卡 | **S**（物理隔离 + 固定参考时长分子防拉长刷吞吐 + 合规否决） | **极低**：物理光速连续空间，Astra 中位加速 **1.3335×**、SOL **0.667** |
| [SOL-ExecBench](../sources/sol-execbench.md) | 235 公开+10 留存 B200 题（124 前沿模型，含反向与 NVFP4） | **S**（11 维分层覆盖 6 模态现代架构与反向传播） | **S**（SOLAR 光速上界 + 隐藏强基线 $T_b$ + SOL Score $r=0.981$） | **S**（对抗 Agent 探针排雷淘汰规格漏洞 + 1.25× 校准容差） | **S**（锁频 1500 MHz、清 L2、256B 指针移位、`id()`/CUPTI/LLM 七层防御） | `execution-sandbox` | **极高**：完整开源沙箱 + FlashInfer Trace + SOLAR（需 B200 满配） | **S**（唯一实测捕获 **589 例 / 14.5%** 真实 Agent 作弊并全类封堵） | **极低**：隐藏强基线中位 SOL **0.732**，[Recursive](../sources/recursive-automated-ai-research.md) **0.754**，可滚动升级 $T_b$ |
| [FlashInfer-Bench](../sources/flashinfer-bench.md) | 41 算子 / 1,600 真实 SGLang ShareGPT 负载 | **S**（真实生产推理 Trace + `apply()` 零侵入热替换） | **A**（三态数值校验含 matched-ratio 与 TVD；仍以软件库为相对基线） | **S**（严格反歧义 Definition 拒绝可选开关 + 实录 safetensors） | **A**（双模式隔离 + 匈牙利调度 + 隐藏负载；但未锁频/清 L2/防流作弊） | `execution-sandbox` | **极高**：FlashInfer Trace 标准协议 + `apply()` 生产挂钩 | **A**（孤立进程降级销毁上下文防显存残余，缺静态/CUPTI 审计） | **低**：>50% GEMM/GQA 不及 SOTA 库的 50%，缺 Blackwell `tcgen05` 利用 |
| [MultiKernelBench](../sources/multikernelbench.md) | 285 题 / 14 细粒度类 × 3 异构平台（仓库扩至 7 后端） | **A**（补齐 ATen 缺口与 14 类细切片，破除 NVIDIA 锁定） | **B**（`Compilation/Pass/SpeedUp`，但 `atol=rtol=1e-2` 偏松且 Eager 基线） | **A**（专家共识 + 人工编译核验，补齐 15 Attention） | **B**（仓库补齐 AST 白/黑名单防调包，但未锁频且 2µs 算子有计时噪声） | `execution-sandbox` | **高**：`@register_backend` 插件架构极易扩展 | **B**（AST 禁调高层 Torch 算子，无动态流/缓存防御） | **极低（异构）**：Claude-Sonnet-4 跨三平台仅 **164/855**（AscendC **2.1%**、Pallas **8.4%**） |
| [TritonBench](../sources/tritonbench.md) | 184 GitHub (G) + 166 PyTorch 对齐 (T) 双通道 | **A**（真实高频 + 长尾频率分层互补，详尽工程规格） | **B**（多分支测试 + 理论峰值 GPU Eff；但仅在各自通过子集求均存幸存者偏差） | **A**（人工清洗调试 + 双专家难度校准 + 审计人类参考解效率仅 43%） | **C**（单 A100，无进程隔离、锁频、清 L2 或反 PyTorch 回退审计） | `execution-sandbox` | **中**：标准 Python/Triton 脚本，非容器隔离 | **C**（无系统反作弊，小模型靠简单题拉高均加速比至 1.56×） | **低**：G 通道 GPT-o1 零样本仅 **14.23%**（T 通道 DeepSeek-R1 **53.01%**） |
| [KernelBench](../sources/kernelbench.md) | 250 题三级（L1/L2/L3 + 仓库 L4 20 题） | **B**（L3 偏旧架构、默认 FP32、无反向传播、L1 粗粒度方差大） | **A**（奠基性 $\text{fast}_p$ 抗饱和指标；但可变软件基线易虚高） | **A**（PyTorch Executable Oracle，5 vs 100 输入消融一致） | **B**（v0 无反作弊；v0.1 补正则静态检查 + Modal + Roofline 警报） | `execution-sandbox` | **高**：v0.1 支持 Modal / Harbor / Caesar / RLVR | **B**（v0.1 静态防 `try-except`/`pass` 回退，仍弱于 SOL-ExecBench） | **中（L1/L2）**：DeepSeek-R1 迭代 10 轮 L2 $\text{fast}_1$ 已达 **72%**，需靠调高 $p$ 或强基线抗饱和 |

### 2.5 Retrieval（知识检索与深度研究 · 5 套）

| 基准 | 规模与形态 | $s^{(1)}$ Question | $s^{(2)}$ Rubric | $s^{(3)}$ Solvability | $s^{(4)}$ Rule / Anti-Hack | Verifier 范式 | 沙箱 / Harbor 就绪 | 反作弊强度 | 饱和风险与 Headroom |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| [ViDoRe V3](../sources/vidore-v3.md) | 10 域 26,000 页 / 3,099 题 × 6 语种（12k 人工小时） | **S**（盲上下文摘要出题破抽取偏置 + 7 题型×3 句式 + 企业真文档） | **S**（检索/生成/视觉框三平面 + 5 次压测 $\sigma=0.22\%$ + Gwet's AC2） | **S**（98% 高召回 VLM 预筛 + 多人分级复核 + VLM 答案融合 86.3%） | **S**（8 公开 + 2 私有盲测 + 6-LLM 闭卷切分 Easy/Hard 揭露记忆扭曲） | `hybrid-rule-plus-rubric` | **高**：`vidore-benchmark` + MTEB + 管线 DAG 提交协议 | **S**（私有盲测 + 闭卷分层防参数记忆 + 分布漂移审计） | **极低**：视觉框 F1 最强仅 **0.089**（人类 **0.602**），Hard 生成 **54.7%** vs Oracle **64.7%** |
| [BrowseComp-Plus](../sources/browsecomp-plus.md) | 830 题多跳深搜 + 100,195 固定人工核验离线语料 | **A**（保留 BrowseComp 深度推理；但限静态文本且含 o3 采集偏置） | **S**（端到端 + 纯检索双轨解耦 + 证据/引用召回 + 固定开源 Judge `Qwen3-32B`） | **S**（>400h 强制 Span 标注清洗 3 类脏题 + Oracle GPT-4.1 **93.49%** 兜底） | **S**（100K 离线冻结语料防漂移 + 闭卷基线测污染 + HF 混淆存储） | `hybrid-rule-plus-rubric` | **极高**：完全离线可复现本地检索环境，零商业 API 漂移 | **S**（彻底消灭检索期 Web 污染；闭卷基线暴露 GPT-5 原题记忆 26.18%） | **中**：GPT-5 + Qwen3-Embed-8B 已达 **70.12%**（开源 120B 42.89%），长报告未覆 |
| [WideSearch](../sources/widesearch.md) | 200 题中英双语大规模结构化 Markdown 查全表 | **S**（真实高繁琐宽搜痛点，均 2.33h / 44 页 / 939–2,001 格） | **S**（语法强检 → 主键语义 Join → 列级规则/批 LLM，与专家一致 **≥97.8%**） | **S**（逐题 Judge-Human ≥95% 迭代返工定稿 + 多人交叉真值） | **B**（闭卷淘汰 + 耗时/网页数硬剪枝；但依赖实时 Bing API 有网页漂移） | `hybrid-rule-plus-rubric` | **低–中**：有标准评测源码，但绑实时搜索引擎非冻结沙箱 | **A**（闭卷零工具过滤 + 单格错即整表 SR 归零） | **极低**：Multi-Agent o3 Avg@4 整表 SR 仅 **5.1%**（单人人类 **20.0%**），Pass@128 <20% |
| [FreshStack](../sources/freshstack.md) | 全自动框架（~$270）；5 新兴技术域 672 长问答 / 272K 块 | **S**（2023+ 小众生态真实 350–500 tok 带代码报错长问，可季度滚新） | **A**（原子 Nugget 二元支撑 + `α-nDCG@10` / `Coverage@20` 防重复文档刷分） | **A**（激进剔除 34.2% 含无支撑 Nugget 题；但 GPT-4o 支撑误判 **16.6%**） | **A**（固定日期 GitHub 快照 + 4 异构 Oracle 池化；依赖闭源 GPT-4o） | `hybrid-rule-plus-rubric` | **高**：固定 GitHub 快照 + 开源全自动脚本 + RTEB 集成 | **A**（知识截止日闭卷探针量化污染，靠低成本周期滚新抗污） | **低**：全现成检索器大幅落后 Oracle（LangChain `α-N@10` 0.397 vs 0.519） |
| [DeepSearchQA](../sources/deepsearchqa.md) | 900 题 17 域因果链式多步查全（65% 集合答案） | **S**（直击“完备性盲区”，因果依赖链 + 多源交集 + 停止准则） | **S**（集合 F1 + 四互斥态专抓 `Extraneous` 撒网对冲） | **S**（3 盲审独立解题 + 歧义全剔除 + 时间/权威信源锚定） | **B**（隐藏 `answer_type` + `gbench` 故障隔离；但绑实时 Web 且纯黑盒） | `hybrid-rule-plus-rubric` | **中**：Kaggle 官方托管 + `gbench` 规范，但依赖实时联网检索 | **A**（严禁泄露题型 + 多余项扣 Precision + 防 `None`→NaN Bug） | **低–中**：Gemini Deep Research F1 81.90% / 全对 **66.09%**（$n=8$ 达 85.71%） |

### 2.6 Auto-Research & Multimodal Media（科研工程与影视像素感知 · 2 套）

| 基准 | 规模与形态 | $s^{(1)}$ Question | $s^{(2)}$ Rubric | $s^{(3)}$ Solvability | $s^{(4)}$ Rule / Anti-Hack | Verifier 范式 | 沙箱 / Harbor 就绪 | 反作弊强度 | 饱和风险与 Headroom |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| [AgenticRL-Bench](../sources/agenticrl-bench.md) | 22 题真实 Agentic-RL 故障与 4×H200 开放训练 | **S**（源自 Miles/slime/verl/SGLang/Megatron 真实生产事故） | **S**（二值 pass@1 + 组内 Bradley–Terry Elo + 2×SE/3% 噪声平局带） | **S**（同事工单口吻 + 去 4 类环境泄密线索 + 110 高频隐测双 Judge 核验） | **S**（双向门控 + 发布前红队 + Root 独立打包 + 三盲事后审计修正 11/265） | `execution-sandbox` | **极高**：Harbor 0.23.0 + 完整开源日志与 `REGRADE.json`（开放题需 4×H200） | **S**（实战披露过度静态泄漏规则误杀 `1e-4` 教训并透明重评） | **极低**：7 大前沿系统 Verifiable 最高 pass@1 仅 **14.0%**，**11/19 题全员 0 解** |
| [MediaStormBench-CameraLog](../sources/mediastormbench-cameralog.md) | 330 真实 10-bit Log 片段 + 单一公式库 4 组因果对照 | **S**（影视后期高频真实痛点，通用大榜完全盲区） | **S**（CircularEval 双轮换 + 等权宏均值 + 缺答案拒答率 + 同内容重编码） | **S**（单一 `curves.py` 公式源 + 真实色卡公式基线 28/30 证明像素信息充分） | **S**（`text_only` 99–100% 拒答零文本泄密 + `curve_absent` 戳穿先验猜题） | `deterministic-code` | **高**：全开源代码与 3 GB 帧（276 GB ProRes），纯静态无外部服务 | **S**（四件套反捷径诊断矩阵树立多模态基准防猜题天花板） | **极低**：11 主流 VLM 仅看画面 **≤0.20**（众数 D-Log 0.16），缺答案拒答 **≤0.03** |

---

## 三、分领域犀利点评：「最值得抄」vs「千万别踩的坑」

### 1. Finance（财务与投行）：两端极化——从“纯数学引擎”到“投行实操重沙箱”
- **标杆赞誉**：[BankerToolBench](../sources/bankertoolbench.md) 是整个 36 篇文献中把“职业工作流真实度 × 交付物结构核验 × 校准严谨性”拉到极致的典范——先做 322 人 JTA 蓝图再写题，用 `Gandalf` 进沙箱查真实 Excel XML 公式直接消灭了“序列化文本抹平硬编码”顽疾，且以 $0.50/题达成超越人类专家间一致率的 **88.2%（$\kappa=0.756$）**。
- **互补利器**：[FinMathBench](../sources/finmathbench.md) 的 **Mask-for-Solve + Groovy 约束引擎 + DAG 复合**是零算术错误、抗污染可计算财务题的最低成本合成底座；[BizFinBench.v2](../sources/bizfinbench-v2.md) 则证明“垂类微调金融大模型在真实噪声长上下文中反输通用模型”且在线模拟交易必须建模滑点与手续费。
- **避坑警示**：① 别学 [BizFinBench.v2](../sources/bizfinbench-v2.md) 用脆弱正则把算对但格式略偏的模型判 0，也别学其隐藏离线质检标准；② [FinMathBench](../sources/finmathbench.md) 仓库仅开源生成器且多公式模板拼接生硬，直接照搬会丧失业务真实感；③ [BankerToolBench](../sources/bankertoolbench.md) 5,700 专家工时的重资产路线不可盲目复制，需用 AutoBench 的自动造题 + `EvalOpt` 校准降本，且重点治理 `Instruction Following` 维度高达 **39.6%** 的裁判误报率（FPR）。

### 2. Code（软件工程）：单 Issue 补丁时代已过，“无线索 PRD + 差分反作弊”成新金线
- **标杆赞誉**：[SpecEngineeringBench](../sources/specengineeringbench.md) 一针见血撕开了测试生成的遮羞布——**67.44%** 的 Agent 测试对错通吃，让高覆盖率（80.5%）成为自嗨幻觉；它用“去 Issue + 中性 PRD + 单仓 4–15 共存 Bug + Harbor `nftables` 断网双快照”定义了下一代代码评测标准。
- **避坑警示**：[SWE-Gym](../sources/swe-gym.md) 虽奠定了可执行代码环境与 ORM Best@K 范式，但其 6 TB 镜像门槛、单仓库偏斜（`pandas` 占 1/3）以及官方自曝的 **`SWE-bench #465` Git 历史泄漏**（配合 [EnvAudit](../sources/envaudit.md) 发现 SWE-bench Verified **28.5%** 可被错误补丁绕过、拉高 134 模型 Pass@1 **+14.14 pp**）发出头号警报：**任何代码容器若未强制剥离 `.git`/reflog 且未经金标准+对抗补丁双边实测，都是纸糊的基准**。

### 3. Cowork & Office（办公交付与长程协同）：经济价值、活公式重算与白盒陷阱
- **标杆赞誉**：
  - [FrontierCowork](../sources/frontiercowork.md) 的**六道构造门禁**（尤其 `Completeness Gate` 与 `Verifier 四联测`）、**原地改数重算活公式**、**`steps/<stage>/` 中途变更注入**与**哈希收据防收尾误毁基线**是长程沙箱工程的教科书；
  - [OmegaUse-OfficeVal](../sources/omegause-officeval.md) 首创**任务级人工工时（2.32 h）× 市场价（$6.86）加权榜**（直接让榜首从 GLM-5.2 翻转为 Qwen3.7-Plus），并用**可用性硬熔断 $U_t$ × 对称负向修复惩罚（$-1/-3/-5$）× 四类人机分歧消解**证明纯代码判分同样能承接复杂长程交付；
  - [EvoCowork](../sources/evocowork.md) 贡献了最扎心的双重方法论实证：单模态进化无法自动迁移跨文件 OOD，且**白盒正负例全过与人类 MAE 排序完全相反**。
- **避坑警示**：① 别在空/损坏输出上给“未修改保护区”留免费基础分（[EvoCowork](../sources/evocowork.md) Excel 白盒因此跌至 **0.43**，必须像 [EnvOpt](../sources/envopt.md) 那样把不变式放进零免费分 `guards`）；② 警惕纯代码严苛扣分偏离人类直观（[OmegaUse-OfficeVal](../sources/omegause-officeval.md) 初级人类仅 27.79 且 6 题绑 Windows COM）；③ [CoworkEnv](../sources/coworkenv.md) 提醒纯工具调用/审计日志检查存在语义盲区（不检正文解释）。

### 4. Infra（GPU 算子与全栈系统）：从“相对 Eager 刷倍率”进化到“物理光速 + 物理隔离”
- **代际演进脉络清晰得像教科书**：
  1. **第一代**（[KernelBench](../sources/kernelbench.md) / [TritonBench](../sources/tritonbench.md) / [MultiKernelBench](../sources/multikernelbench.md)）：确立 `fast_p`、双通道（真实+长尾）、14 类细切片与 `@register_backend` 异构抽象，但普遍受困于**可变软件基线（Eager / `torch.compile` 调度陷阱）**、**幸存者偏差（只对通过子集求均加速）**与弱反作弊；
  2. **第二代**（[FlashInfer-Bench](../sources/flashinfer-bench.md)）：确立 **FlashInfer Trace 四元协议**、三类分型容差（`matched-ratio` / `TVD`）与 `apply()` 生产闭环；
  3. **第三代**（[SOL-ExecBench](../sources/sol-execbench.md) / [RSIBench-Infra](../sources/rsibench-infra.md)）：用 **SOLAR / AISimulate 硬件光速上界**彻底终结相对加速比失真（log-log $r=0.10 \to 0.981$），以**隐藏可滚动强基线 $T_b$** 永续抗饱和，并以 **7 层动态+CUPTI+LLM 反作弊**（抓 14.5% 真实作弊）和 **OCI 镜像层 + 三作业物理隔离 + 独立合规审查**筑起目前全库最坚固的防线。
- **避坑警示**：微秒级轻算子（~2µs）存在计时噪声伪加速（须设 >1.10× 抗抖动门限）；在开放全栈任务中，模型会在耗掉 <45% 预算时早停且常试图改采样参数（如删 `repetition penalty`）绕过数值质量门控。

### 5. Retrieval（知识检索与深度研究）：离线解耦 vs 滚动新鲜度 vs 视觉溯源深渊
- **三足鼎立互补格局**：
  - 要**绝对公平解耦、科研可控复现** → 抄 [BrowseComp-Plus](../sources/browsecomp-plus.md)（100K 人工 Span 核验冻结语料 + Oracle 93.49% 校验 + 闭卷污染探针 + 开源固定 Judge `Qwen3-32B`）；
  - 要**低成本抗污染滚动刷新（Living Benchmark）** → 抄 [FreshStack](../sources/freshstack.md)（~$270 自动构造 5 域：社区长问 + GitHub 快照 + 原子 Nugget + 含 BM25 的四模型 Oracle 池化 + `α-nDCG@10` / `Coverage@20`）；
  - 要**打破单点事实饱和、专测查全与停止准则** → 抄 [DeepSearchQA](../sources/deepsearchqa.md)（因果依赖链 + 集合 F1 + `Extraneous` 对冲诊断）与 [WideSearch](../sources/widesearch.md)（数千格宽表 + 语法/主键语义 Join/列级混合判分 + 逐题 ≥95% 人机返工校准）；
  - 要**多模态企业文档全链路标杆** → 抄 [ViDoRe V3](../sources/vidore-v3.md)（盲上下文摘要出题 + 98% 高召回 VLM 预筛 + 6-LLM 闭卷 Easy/Hard 分层 + 视觉框 Best-Match F1）。
- **避坑警示**：① 实时搜索基准（DeepSearchQA / WideSearch）天然面临网页漂移与搜索 API 不可比；② [FreshStack](../sources/freshstack.md) 的自动 LLM 支撑标注仍有 **16.6%** 误判率且删掉 34.2% 未支撑题可能误伤最难长尾；③ 切勿轻信闭卷未过滤的总榜（[ViDoRe V3](../sources/vidore-v3.md) 证明 GPT-5.2 在 Easy 占优但在 Hard 反而落败）。

### 6. Auto-Research & Media：自我验收盲区与多模态反先验手术刀
- **标杆赞誉**：[AgenticRL-Bench](../sources/agenticrl-bench.md) 的“同事工单口吻 + 去 4 类环境泄密线索 + 双向门控 + 发布前红队 + 透明 `REGRADE.json`”几乎是 Harbor 复杂工程基准的最高安全工艺，其“同一模型造题全过、做题 0/3 全败”和“91% 失败自称完成”堪称警世恒言；[MediaStormBench-CameraLog](../sources/mediastormbench-cameralog.md) 则用**单一公式代码库派生 4 组因果对照 + `curve_absent` 拒答探针 + 同内容重编码**为所有多模态感知基准提供了无可辩驳的“反先验捷径手术刀”。
- **避坑警示**：[AgenticRL-Bench](../sources/agenticrl-bench.md) 亲自踩坑证明——**反作弊规则也会“过度防御误杀”**（把 `1e-4`、`"end-to-end"` 当成测试集字面泄漏直接判 0 误杀 5 次运行），所有静态泄漏扫描必须设置高熵/白名单阈值并保留人工复核回调通道。

---

## 四、AutoBench Phase-2 目标领域实战建库指南（Actionable Playbooks）

结合团队 Phase-2 重点攻关方向，直接给出“拿来即用”的跨文献组装配方：

### 靶向领域 1：Infra（GPU Kernel / 推理与训练系统优化）
- **核心架构组合**：[SOL-ExecBench](../sources/sol-execbench.md) + [RSIBench-Infra](../sources/rsibench-infra.md) + [FlashInfer-Bench](../sources/flashinfer-bench.md) + [MultiKernelBench](../sources/multikernelbench.md)。
- **Builder 造题配方**：
  1. 协议层统一采用 **FlashInfer Trace 四元组**（算子级）或 **Harbor + OCI 镜像层**（跨栈系统级），后端通过 `@register_backend` 解耦 CUDA / Triton / AscendC / Pallas；
  2. 数据源拒绝人工手写旧算子，直接从现代主流框架官方 Cookbook / 生产流量（ShareGPT / Mooncake 前缀复用回放）或前沿模型计算子图按 11 维分层抽取，**强制涵盖反向传播与低精度（FP8/NVFP4）**；
  3. 同步交付 **Full 集群套件 + 单卡 Lite 子集**，满足高频迭代探针与极限压测双需求。
- **Judge 核验与抗饱和铁律**：
  1. 彻底废除纯相对 Eager 加速比，接入 **SOLAR / AISimulate 光速下界 + 隐藏可滚动强基线 $T_b$ → SOL Score**，并设 **$>1.10\times$ Faster Rate** 滤除微秒级/调度抖动；
  2. 数值校验实行三态分型（确定性全元素 / 低精度 `matched-ratio` / 随机 `TVD` + 掩码零容忍），参考实现自跑波动 × $1.25\times$ 定逐题容差；
  3. 必装七层反作弊 + 三作业物理隔离 + 独立合规审查，**发布前用强 Agent 优化器对抗排雷**清除规格漏洞。

### 靶向领域 2：表格问答 / Office-Excel（结构化数据与原生电子表格交付）
- **核心架构组合**：[BankerToolBench](../sources/bankertoolbench.md) + [FrontierCowork](../sources/frontiercowork.md) + [OmegaUse-OfficeVal](../sources/omegause-officeval.md) + [WideSearch](../sources/widesearch.md) + [EvoCowork](../sources/evocowork.md) + [FinMathBench](../sources/finmathbench.md)。
- **Builder 造题配方**：
  1. **防玩具化与长程真痛点**：从真实报表/财务对账/宽表汇集场景切入，结合**继承半成品工作簿（Work Continuation）+ 跨 Sheet/跨文件口径同步 + 中途变更需求（`steps/<stage>/`）+ 多模态附件隐含约束**；若需参数化批量扩题，用 [FinMathBench](../sources/finmathbench.md) 式公式 DAG 引擎先算高精度真值再包装进复杂表格与单位换算（元↔万元）；
  2. **AI 对照孵化 Rubric**：参考 [BankerToolBench](../sources/bankertoolbench.md)，先由参考解跑通再拿基线 AI 试跑，专抓 AI 高频致命错（**硬编码死数替代活公式**、跨表不配平、误改保护区）写进 Checklist；
  3. **经济价值锚定**：为每题记录估算工时与复杂度权重，同步报告常规分与**工时/价值加权分**。
- **Judge 核验与防作弊铁律**：
  1. **严禁纯文本序列化判分**——必须由沙箱内程序（或 `Gandalf` 级 Agent-as-a-Judge）解析原生 `.xlsx` XML 公式，并采用 [FrontierCowork](../sources/frontiercowork.md) 的**原地修改输入值 + LibreOffice 重算校验**根绝硬编码作弊；
  2. **可用性硬熔断 × 正负向对称权重 × 零免费分 Guard**：把“能打开/未损毁/活公式完整”作乘性门控 $U_t$，把“破坏原排版/误改保护区”赋负权（$-1/-3/-5$，0 截断），且**严禁对空提交或保护区未动给正分**（直接修复 [EvoCowork](../sources/evocowork.md) Excel 白盒 0.43 的缺陷）；
  3. **宽表结构化查全**采用 [WideSearch](../sources/widesearch.md) 三段式（语法强检 → 主键语义 Join → 列级规则/批 LLM 混合 + 留白防幻觉 + 逐题 ≥95% 人机校准），并做**白盒三联测 × 分层盲审人工 MAE** 双轴验收。

### 靶向领域 3：写作风格 / 开放域（无唯一标准答案的主观高质量产出）
- **核心架构组合**：[EvalOpt](../sources/evalopt.md) + [Soft-SVeRL](../sources/soft-sverl.md) + [Scientific Taste](../sources/scientific-taste.md) + [FrontierCowork](../sources/frontiercowork.md)（Media）+ [BenchHarness](../sources/benchharness.md)。
- **Builder 造题配方**：
  1. **强 Grounding 锚定任务边界**：绝对避免空泛的“写一篇好文章”提示；必须给出真实业务委托背景、源事实材料（只读哈希挂载）、目标受众与明确风格/体裁约束（参考 [AutoBenchmark](../sources/autobenchmark-meta-ram.md) 细粒度 Spec + Grounding）；
  2. **多样本对比精炼与锦标赛筛选**：借鉴 [BenchHarness](../sources/benchharness.md) 对比“已核实错题 vs 相近正例”迭代提炼区分点，并用 [Scientific Taste](../sources/scientific-taste.md) 组内循环赛胜率筛出高区分度、防套话的好题。
- **Judge 核验与校准铁律**：
  1. **弃用“裸单点 1–10 笼统打分”与“盲目等权长 Checklist”**：依据 [Soft-SVeRL](../sources/soft-sverl.md) Theorem 1，仅对可原子拆解的硬约束使用必要 Checklist（严防欠拆解、过拆解、伪标准与漏约束），对整体风格/结构/权衡采用 [EvalOpt](../sources/evalopt.md) 的**三层结构化单点评估程序（`Task Sheet → 离散 Observations → 任务条件化 Preference Program`）**，且必含 1 维**“忠实于委托与源事实”**硬保底（[FrontierCowork](../sources/frontiercowork.md) Media 铁律）；
  2. **Phase-1 极致降本校准协议**：用 [EvalOpt](../sources/evalopt.md) **同维度跨源组分歧采样 + 随机锚点**采集稀疏人类成对偏序（提效 +37.3%，平局率 36%→13%），加测 **A/B 位置互换双序一致率**与**同题同格式反混杂对照集**（[Scientific Taste](../sources/scientific-taste.md)），用**盲审第二阅读者**捕获量表饱和，并通过 `CHECK_IMPL / CHECK_EFF / 密封 CONFIRM` 演化固定权重裁判，最后**冻结 Judge KB** 防自验证 Always-Yes 坍塌；
  3. **多维去偏验证**：跨异构模型族验证并做 5 次重复内在方差压测（目标 $\sigma < 0.5\%$），在偏斜预筛人工质检时联合报告 `Gwet's AC2`。

### 靶向领域 4 & 5：Finance（财务）与 Retrieval（深度检索）速查配方
- **Finance 速查**：离线单步用 [FinMathBench](../sources/finmathbench.md) 公式引擎 + [BizFinBench.v2](../sources/bizfinbench-v2.md) 噪声/无解注入与业务容差；端到端重工作流直接复用 [BankerToolBench](../sources/bankertoolbench.md) 的 **Harbor + 历史冻结离线 MCP + Agent 公式审计**，并对实时决策类任务强制注入滑点/价差/手续费微观结构摩擦。
- **Retrieval 速查**：按需求二选一或组合——① **公平研究对比**走 [BrowseComp-Plus](../sources/browsecomp-plus.md)（固定 100K 人工 Span 核验语料 + Oracle 上界验收 + 闭卷防污染探针 + 固定开源 Judge `Qwen3-32B`）；② **常青抗污染生产评测**走 [FreshStack](../sources/freshstack.md)（~$270 滚动快照 + 原子 Nugget + 含 BM25 四路 Oracle 池化 + `α-nDCG@10` / `Coverage@20`）；③ 面向**复杂查全与多模态 PDF**叠加 [DeepSearchQA](../sources/deepsearchqa.md) 四态防对冲诊断与 [ViDoRe V3](../sources/vidore-v3.md) 盲上下文出题 + 6-LLM 闭卷 Easy/Hard 分层 + 视觉框溯源。

---

## 关联导航
- 延伸阅读：AutoBench 共享核心闭环引擎如何自动化生产上述高质量基准 → [Auto-Research 与闭环自演化前沿综述](./01-auto-research-landscape.md)
- 延伸阅读：全部 36 项文献在双知识库中的归属矩阵与接口契约 → [Judge KB vs. Builder KB 双知识库切分范式](./02-judge-vs-builder-taxonomy.md)
- 延伸阅读：跨领域评测暴露的 5 大深层矛盾（如白盒 vs 人类倒挂、成本 vs 区分度权衡）→ [跨文献五大矛盾与 Auto-Research 核心研究假设](./04-open-tensions-and-hypotheses.md)
- 知识库索引：[Judge KB 索引](../judge-kb/_index.md) · [Builder KB 索引](../builder-kb/_index.md) · [36 篇原始文献精读索引](../sources/_index.md)
