---
object_type: BuilderPattern
id: bkb-formula-and-programmatic-oracle-synthesis
title: "先验公式逆向设题与可执行程序 Oracle 合成（Formula & Programmatic Oracle Synthesis）"
stage: ground-truth
priority: P0
weight: 0.94
confidence: high
status: active
applicable_domains:
  - finance
  - infra
  - code
  - office
  - multimodal
  - general
trigger_conditions:
  - "目标领域存在可形式化的数学公式、物理变换、工程规范或确定性可执行参考程序"
  - "需要彻底消除 LLM 自行心算/编造标准答案带来的算术与逻辑错误，同时防范预训练记忆背答案"
  - "任务的最优解随硬件/环境动态演变，或交付物包含活公式/多分支代码/复杂结构，无法用单一静态文本作为标答"
sources:
  - src-finmathbench
  - src-mediastormbench-cameralog
  - src-kernelbench
  - src-sol-execbench
  - src-omegause-officeval
  - src-frontiercowork
  - src-tritonbench
  - src-specengineeringbench
  - src-soft-sverl
related_judge_patterns:
  - jkb-oracle-solvability-and-nugget-support-gate
  - jkb-whitebox-contract-and-mutation-audit
  - jkb-hybrid-code-and-agent-judge-routing
  - jkb-hard-availability-fuse-and-rework-penalty
last_updated: "2026-12-03"
---

# 先验公式逆向设题与可执行程序 Oracle 合成（Formula & Programmatic Oracle Synthesis）

> **一句话原则**：**绝不让 LLM 心算标准答案，也绝不把脆弱的静态文本或低效参考实现当成唯一标答**；优先将领域先验固化为确定性公式引擎、可执行参考程序（Executable Oracle）或差分代码/公式探针，由程序前向算准高精度真值或行为契约，再逆向遮蔽非常规变量并由 LLM 仅承担自然语言外衣与干扰包装（配硬性后置正则回检）。

## 核心合成原理

在金融计算、底层系统优化、代码规格工程与原生办公交付四大高频场景中，直接让 LLM 生成“题目 + 标准答案 + 判分器”存在三重系统性风险：
1. **算术与边界失真**：LLM 既会算错高精度多步数学，也会在改写题干时私自改动小数/百分比单位或擅自塞入与标答精度冲突的舍入指令（[FinMathBench](../../../notes/finmathbench.md)）。
2. **Implementation-as-Oracle 陷阱**：让 Coding Agent 面对有缺陷的仓库写验证测试时，高达 **67.44%** 的测试把当前错误实现当作真值源（在缺陷版与修复版上均通过，完全无判别力，[SpecEngineeringBench](../../../notes/specengineeringbench.md)）。
3. **语义参考与计分上界混淆**：在系统优化与硬件算子领域，静态参考解本身可能极慢（[TritonBench](../../../notes/tritonbench.md) 审计发现 **19.6%** 的人类开源 GitHub 算子 GPU 效率低于 10%）且随硬件迭代过时，必须将“**极简可读的数学语义真值（Executable Semantic Oracle）**”与“**强计分基线 / 物理上界**”彻底解耦（[KernelBench](../../../notes/kernelbench.md)、[SOL-ExecBench](../../../notes/sol-execbench.md)）。

## 操作配方（Builder Agent Recipe）

### 路径 A：先验公式引擎 × Mask-for-Solve 逆向设题（计算/金融/物理类）
参照 [FinMathBench](../../../notes/finmathbench.md)（Groovy 表达式执行器）与 [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md)（12 条厂商白皮书公式库）：
1. **构建可执行公式库与约束断言**：每条种子公式显式声明 `(parameterList, result, solvable_flags, range_bounds, constraintList, executable_expr)`，并在入库前通过两道程序门禁：① 符号完备性检查（全部参数与结果出现在表达式中）；② 执行引擎实跑过滤异常。
2. **参数随机采样 + Mask-for-Solve 逆向设题**：
   - 在满足上下界、非零与跨变量业务约束（最多 500 次重试）的前提下，由确定性代码引擎前向算出 **8 位高精度精确真值**（`BigDecimal` `HALF_DOWN` 去尾零）；
   - **逆向遮蔽**：不仅遮蔽等号左侧常规结果，还依次将等号右侧**任意 `solvable` 输入变量**设为 `mask=true` 作为待求目标，直接打击大模型“背标准公式顺算”的统计偏置；
   - 允许少量处于合法极端边界的真实数值，测试模型是否会错误地自行“修正”合法输入。
3. **层级 DAG 多公式组合（N1 → N4）**：在严格匹配变量类型（整型/浮点）、`solvable` 属性、非百分比量纲与值域子集条件下，将多道 N1 原子题递归嵌套为 2/3/4 公式树状 DAG；限制基题复用上限（如 N2/N3/N4 分别 `≤3/4/10` 次），代入子题真值重新执行主公式与全部约束复验真值。
4. **LLM 外衣包装 + 四重确定性文本回检**：仅让 LLM 负责自然语言场景叙述、无关干扰名词（`mix_items`）植入、50% 概率 Markdown 表格化与 50% 概率单位换算（元→万元）；生成后**强制执行代码回检**：
   - 严禁 LLM 私自把小数改写成 `%`；
   - 校验全部核心数值（含千分位格式）原封不动出现在题干中；
   - **硬拦截“保留 X 位小数”等舍入词**防止与 8 位真值精度冲突；
   - DAG 拼接时校验被替换槽位数值在主问题文本中**恰好出现一次**。

### 路径 B：Executable Semantic Oracle + 差分/扰动程序化真值（代码/Infra/原生办公类）
1. **代码与 Kernel 算子（语义参考 ≠ 计分基线）**：
   - 参照 [KernelBench](../../../notes/kernelbench.md) 与 [SOL-ExecBench](../../../notes/sol-execbench.md)，用极简可读、零歧义的参考程序（如 PyTorch `Model` + `get_inputs()` / `get_init_inputs()`）定义**跨硬件可执行语义真值**，将隐藏强计分基线 $T_b$ 与解析物理上界 $T_{\text{SOL}}$ 独立托管。
   - **逐负载噪声校准容差**：对存在浮点/非确定性波动的算子，先对参考程序多次随机重跑测得固有抖动再乘 **`1.25×` 安全系数**固化为该题三元组 `(atol, rtol, matched_ratio)`，替代一刀切常数容差（[SOL-ExecBench](../../../notes/sol-execbench.md)）。
   - **多分支控制流全覆盖 + 编译器合成**：参照 [TritonBench](../../../notes/tritonbench.md)，单测必须显式覆盖全部控制流分支（均值 3.6 分支/题，≤4 分支字典校验）；条件允许时可用领域编译器（如 Ninetoothed）批量合成语法与语义 100% 合法的参考与检索语料。
   - **多粒度差分真值锚定**：针对仓库缺陷类任务，参照 [SpecEngineeringBench](../../../notes/specengineeringbench.md) 直接从参考 PR diff 自动导出双快照 F2P 真值、`File / Function / Hunk (τ=3)` 定位坐标及参考变更行集合 $\Delta_i$。
2. **原生办公交付物（原地改数重算 + 编译式纯代码判分）**：
   - **原地改数重算验证活公式（[FrontierCowork](../../../notes/frontiercowork.md)）**：Office 判分在原生 LibreOffice 打开交付工作簿，**原地篡改输入单元格并触发公式重算**，结合检查点哈希收据彻底封堵硬编码常量作弊。
   - **四步编译法将专家细则转为确定性代码（[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)）**：① LLM 初拟细则 → 专家剔除主观不可测项并赋正向（$+1/+3/+5$）与破坏返工负向（$-1/-3/-5$）权 + 可用性熔断项 $U_t$；② Coding Agent 编译 Python 判分器并经 LLM Reflection 复审；③ 专家与代码在真实 Agent 产物上逐项盲对，把分歧归入四类定向修复（代码 Bug / 细则歧义 / 人工尺度漂移 / 合法等价解法未覆盖），循环收敛至高对齐确定性代码判分器。

### 路径 C：半可验证开放任务的强模型离线原子清单合成
当任务确无确定性代码 Oracle 时，参照 [Soft-SVeRL](../../../notes/soft-sverl.md) 遵循两条硬纪律：
- **必须用顶级强推理模型（如 DeepSeek-R1 级别）离线生成并冻结原子 Yes/No 清单**（实证显示强模型清单相对弱模型清单可在 20B 裁判上带来 **+7.34 pp** 增益）；
- **强制剔除 4 类缺陷**：严禁欠拆解（双约束捆绑）、过拆解（稀释核心约束）、**伪标准（Spurious Criteria，加入题干未要求的主观修辞）**与漏约束；严格仅保留完整正确绝对必需的原子项并按重要性降序排列。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：把硬拼接占位符当自然业务叙事**
  - *实证风险*：[FinMathBench](../../../notes/finmathbench.md) 源码审计发现多公式拼接使用固定 `x0（x0需要通过其他步骤求解得到）` 与省略号硬拼，模板痕迹较重（且源码 `buildN3` 曾存在 `i==j || i==k || i==j` 漏判 `j==k` 的实现笔误），Builder 在复用此类模板时必须增加去重索引单测与自然语篇润色回检。
- **Anti-Pattern 2：盲目信任人类开源参考实现作为性能或正确性上限**
  - *实证风险*：[TritonBench](../../../notes/tritonbench.md) 对 184 个 GitHub 人类参考算子做自审计，发现平均 GPU 效率仅 43.0% 且 **19.6% 低于 10%**；参考实现只可定**语义真值**，绝不可未经审计直接当最优性能上界。
- **Anti-Pattern 3：对可程序化核验的交付物用纯文本序列化或通用 LLM Judge 替代**
  - *实证风险*：[BankerToolBench](../../../notes/bankertoolbench.md) 指出 serialize-then-grade 会彻底抹平 Excel 动态公式为静态数值；[EvoCowork](../../../notes/evocowork.md) 亦证实常量替换活公式必须靠原生文件结构解析才能稳定拦截（可精准扣减 21%–25% 分值）。
- **Anti-Pattern 4：无条件信任 LLM 直接生成的增强测试代码**
  - *实证风险*：[EnvAudit](../../../notes/envaudit.md) 实证高达 **61.9%** 的 LLM 生成增强测试在金标准参考解上直接失败；任何自动合成的程序化 Oracle 必须送入 [行为探针与对抗排雷](../05-behavior-probe-and-filtering/behavior-probe-and-solvability-bucketing.md) 过金标准实跑门控。

## 实证支撑与来源对比

| 来源 | 程序化 Oracle / 公式真值机制 | 关键量化实证 |
| :--- | :--- | :--- |
| [FinMathBench](../../../notes/finmathbench.md) | 148 金融种子公式 Groovy 引擎 + Mask-for-Solve + N1–N4 DAG + 6 道生成期校验 | 946 题评测 40 LLM；GPT-4o 随公式链增深从 N1 **72.9% 暴跌至 N4 14.0%**；反向求输入参数显著退化 |
| [MediaStormBench-CameraLog](../../../notes/mediastormbench-cameralog.md) | 单一 `curves.py` 白皮书公式库派生合成集与零训练物理约束解析基线 | 解析基线在合成色卡达 **1.00**、真实色卡 **0.83**（跨 ALEXA 35 全部 15 档 EI）、合成自然图 **0.71** |
| [SOL-ExecBench](../../../notes/sol-execbench.md) & [KernelBench](../../../notes/kernelbench.md) | PyTorch `run()` 可执行语义参考 + 隐藏强基线 $T_b$ + SOLAR 物理下界 + $1.25\times$ 噪声容差 | 避免静态标答随硬件过时；SOL Score 与优化空间回收率相关达 **$r = 0.981$**（vs 相对加速比 $r = 0.10$） |
| [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) | 219 可用性熔断 + 2,009 正负权细则经 4 步人机分歧消解编译为纯代码判分器 | 94 题跨平台纯静态解析 + 6 题 Windows COM，完全消除 LLM-as-a-Judge 版本漂移 |
| [FrontierCowork](../../../notes/frontiercowork.md) | Office 原地改数触发 LibreOffice 重算 + Engineering 仿真重放与哈希收据 | 6 域中 5 域实现全程序化客观验证，仅 Media 域保留最小化独立 VLM 评审 |
| [SpecEngineeringBench](../../../notes/specengineeringbench.md) | 从参考 PR diff 自动导出双快照 F2P + File/Function/Hunk ($\tau=3$) + 变更行 $\Delta_i$ | 抓出 67.44% Agent 自写测试“对错通吃”的 Implementation-as-Oracle 幻觉 |
| [Soft-SVeRL](../../../notes/soft-sverl.md) | 强推理模型（DeepSeek-R1）离线合成冻结原子必要 Checklist | 相比弱模型自生成清单，强模型清单在 20B 裁判上令 IFEval 提升 **+7.34 pp**（75.07% → 82.41%） |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当冻结 Judge 在 `jkb-oracle-solvability-and-nugget-support-gate` 或 `jkb-whitebox-contract-and-mutation-audit` 检出 LLM 包装改写破坏数值/精度、参考实现数值抖动误判或等价合法解法被死板代码误杀时，将新发现的**后置回检正则规则**、**经验噪声容差安全系数**或**等价输出判定模板**永久回写至本卡并提升 `weight`。
  - 若多任务反复遇到某类“纯代码无法表达但 Agent 写脚本能审计”的交付物（如复杂 PPT 版式/跨页勾稽），在本卡明确增加向 Agent-as-a-Judge（`jkb-hybrid-code-and-agent-judge-routing`）的路由边界。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 当前垂直领域的具体公式库文件、本次任务的单位换算表与干扰词池（`mix_items`）、以及单个任务人机分歧消解时的局部 Python 判分脚本补丁，仅作用于当前 `Builder Agent` 运行期，不写回长期 KB。
