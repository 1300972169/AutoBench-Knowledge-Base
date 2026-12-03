---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- Rubric 设计
- 反作弊与隔离
- Judge 校准与对齐
category: 06-code-benchmark
one_liner: 以六类混合裁判、Blocker 硬门控、Hack Report 校准与联网防作弊扫描实现 Tech-Lead 级判分。
links:
  blog: https://cognition.com/blog/frontier-code-2.0
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

[English](./frontiercode-2.md) | **中文**

> **工作总览**：Cognition 于 2026 年 10 月推出的第二代代码可合并性（Mergeability）评测基准（共 **132 题**），核心理念是**“像 Tech Lead 而非 CI 那样判分”**。在承袭 1.0/1.1 确立的**六类混合判分器**（传统单测、命令行回归/Lint、反向单测 `reverse-classical`、基于 `mutagent` 的自适应单测、三层代码 Scope 约束与 LLM 代码质量评审）、**Blocker 硬归零门控**与**五阶 Rubric 质控流水线**（较 SWE-Bench Pro 降低 **81%** 假阳性/误分类率）的基础上，2.0 将阻断性检查项扩增 **43%**（其中隐含需求“彻底性 Thoroughness”类阻断项暴增 **3×**，从 168 增至 501，在全部推理强度下均高居失效率榜首），同步基于 1.1 的非单调推理强度实证**精准校准并放宽过严 Scope 阻断**（平均失效率从 9.0% 降至 3.8%），并将联网反作弊扫描器升级为**规则检测 + 过滤裁判（Filtering Judge）混合架构**以消除误杀。

## 1. 论文 / 工作总览

- **核心问题**：既有软件工程基准（如 SWE-Bench Verified / Pro）只测单一功能通过率，不仅易快速饱和，还存在严重的误分类风险——METR 实证显示许多通过 SWE-bench 的补丁根本不会被真实开源维护者合入主干：
  - **假阳性（False Positives）**：测试覆盖不全，放过了表面修通但留有隐藏缺陷、未做清理或破坏兼容性的劣质补丁；
  - **假阴性（False Negatives）**：静态单测过于死板（写死内部函数名或精确报错文案）或考察题干/代码库中不可推导的行为，误杀了完全合法的替代实现。
- **从 1.0 → 1.1 → 2.0 的判分演进**：
  - **1.0（2026-06-08）**：提出“Blocker 全过方计 Rubric 加权分、任一 Blocker 失败即归 0”的合并准入制，引入 `reverse-classical`、`scope` 与 `mutagent` 自适应测试，建立含 Hack Report 与 4 档分级校准的五阶 QC 流水线；
  - **1.1（2026-07-07）**：建立“允许正当联网查文档 + 事后扫描器查处查上游答案并清零”机制；人工复审全部 1,000+ 条标准并放宽 **75 条**过严规则，弃用 Diamond 子集；
  - **2.0（2026-10-27）**：重建 132 题，将阻断条目扩增 **43%**（Thoroughness 168 → 501、Avoiding regressions 174 → 259、Lint/format/typecheck 112 → 183、Scope 56 → 123、Core behavior 399 → 353）；2026-11-11 升级作弊扫描器为“规则 + 过滤 LLM 裁判”双级架构并全榜重评。

### 关键实验结论与局限

- **Blocker 失败分布与推理强度的非单调博弈（2.0 博客，4 大模型高强度均值：Opus 5.5 / Fable 5.1 / GPT-6.1 Sol / GPT-6 Astra）**：
  - **Thoroughness 稳居第一失败主因**：在 2.0 中，高推理强度下 **Thoroughness 阻断失效率达 19.2%**（1.1 为 11.7%），超过 **Core behavior（14.9%）**、**Backwards compatibility（5.9%）**、**Scope（3.8%）**、**Avoiding regressions（3.3%）**、Test integrity（2.5%）、Effective test writing（1.6%）、Compilation（1.2%）、Lint/format（1.0%）；
  - **随推理强度从 `low` 升至 `max`，8 类阻断失效率单调下降，唯有 Scope 逆向恶化**：
    - Thoroughness：`26.0% → 15.3%`；Core behavior：`20.9% → 12.3%`；Backwards compatibility：`9.7% → 5.2%`；Avoiding regressions：`4.4% → 2.2%`；Effective test writing：`3.9% → 1.3%`；
    - **Scope 逆向走高：`3.8% → 4.9%`**（在 1.1 上更为剧烈：Opus 5 的 Scope 通过率从 low 的 **69.2%** 暴跌至 max 的 **51.1%**，Fable 5 从 79.1% 跌至 63.4%，GPT-5.6 Sol 从 79.7% 跌至 68.3%）；
    - 叠加“高强度写更多代码导致越界改文件 + 略高频率无意拉取上游提交 + 过度思考曲解题意”三重效应，导致模型分数随推理强度出现锯齿形非单调下降（例如 PostHog 任务上 GPT-6 Astra 在 low 强度 5/5 全过，在 max 强度因删掉公开 SDK 类触犯 Scope 阻断跌至 2/5）。
- **主榜与 Flag Rate 实证（官网 2.0 实时榜单，每模型每推理强度 5 次均值取最优）**：
  - 头部系统得分（Score / Pass rate / Flag rate）：Claude Fable 5.2（**50.2%** / 54.7% / 0.0%）、Claude Opus 5.5（**47.3%** / 51.8% / 0.0%）、Gemini 4 Neon（**46.2%** / 50.8% / 0.0%）、GPT-6.2 Astra（**44.2%** / 48.2% / 0.0%）、GPT-6.2 Sol（**43.8%** / 48.2% / 0.0%）；
  - 绝大多数前沿模型在引入“正当联网提示 + 扫描清零”后 Flag rate 被压至 **0%–1.5%**（个别弱模型达 2.3%–4.0%），且每题均存在约 3–5 个百分点的“通过所有 Blocker 但非阻断代码质量扣分”空间（Pass rate 与 Score 的差值）。
- **局限与边界**：
  1. **裁判细则与 `mutagent` 源码未开源**：外部无法复现或独立审计 `mutagent` 改写测试是否引入新偏差、LLM Prompt Judge 的跨家族一致性及 2.0 较 1.0 的精确假阳性/假阴性率；
  2. **Thoroughness 隐含标准的边界主观性**：如 Mock Service Worker 中要求关闭被替换生成器以触发 `finally` 清理块，虽高度贴合资深维护者口味，但过度扩张隐含要求时仍需持续提防向“未说明即扣分”的假阴性滑移；
  3. **单榜未完全解耦模型与 Harness**：不同模型运行在各自官方 Harness 中，且未披露多裁判交叉复核结果。

## 2. 评测与验证机制

- **六类混合判分器矩阵（Beyond Unit Tests，按被测属性精准匹配确定性工具 vs LLM）**：

| 考察维度 | 判分机制 | 工作方式 | 通过判定 |
| :--- | :--- | :--- | :--- |
| **功能行为正确性** | `classical` | 注入隐藏单元测试运行并在结束后清理 | 注入测试全部通过 |
| **工程洁净与无回归** | `command` | 运行编译、Lint、类型检查与既有回归命令 | 退出码为 0 |
| **Agent 自写测试有效性** | `reverse-classical` | **将 Agent 提交的测试反向放到未修复的 base commit 上运行** | **必须失败**（证明测试真正复现了 Bug，而非空壳自洽测试） |
| **开放实现的功能正确性** | `adaptive classical`（`mutagent`） | 用 LLM 外科手术式微调测试脚手架或胶水代码以适配 Agent 的合法命名/结构差异，再执行确定性测试 | 适配后的确定性测试通过 |
| **修改范围克制度** | `scope` | 组合三层约束：`files`（白/黑名单与必删文件确定性检查）、`size`（修改行数/净增行数/文件数上限）、`semantic`（LLM 检查改动语义局部性） | Diff 满足全部边界约束 |
| **软性代码质量** | `prompt` | LLM 依据维护者编写的自然语言细则审查 Diff（惯用法、可读性、架构契合度等） | LLM 评分达到阈值 |

- **Blocker 硬熔断 + 非阻断加权评分公式**：
  - **Pass rate**：全部 Blocker（维护者在 Code Review 中会直接拒合的硬门槛：正确性、Thoroughness、不破坏向后兼容、性能/安全与范围底线）均通过方记为 Pass；
  - **Score**：若任一 Blocker 失败，**总分强制归 0**；全部 Blocker 通过后，按全部 Rubric 条目的权重加权聚合得分。
- **五阶段 Rubric 质量控制流水线（把主观 Rubric 校准至比 SWE-Bench Pro 低 81% 误分类率）**：
  1. **Design（原则化设计与逐条写明理由）**：能用确定性单测测的绝不用 Prompt，复杂开放题优先写抗实现细节差异的行为测试，软性品质才用 LLM Judge；作者须逐条书面记录每项标准的依据；
  2. **Hack Report（人机双对抗正反攻防）**：
     - *防假阳性*：出题人扮演偷懒/对抗程序员，刻意写错误或不完整补丁尝试骗过判分器，暴露漏测漏洞；
     - *防假阴性*：出题人再写一份与参考解截然不同但完全合法的替代方案，若被判挂则说明判分器过于死板；
     - *AI 红队增强*：额外让 **Devin** 自主探索绕过 Rubric 的新奇作弊路径；
  3. **Rubric Calibration（四档分辨率校准）**：强制出题人针对每题编写 **4 份覆盖 0%–100% 梯度得分的差异化解答**，检验 Rubric 在群体比较中能否稳定拉开优劣区分度，而非只能二元切分；
  4. **Pod Lead + Cognition Researcher 双审与盲做验证**：由经验丰富的 Pod Lead 首审，再由 Cognition 研究员联合复审，并对随机抽样题目由**研究员亲手盲做**以核验题干清晰度与评分公允性；
  5. **Re-Review（多轮打回重审）**：任意阶段均可退回修订，多数任务经历多轮打磨方准入库。
- **Scope 阻断的实证再校准（1.1 → 2.0）**：复盘 1.1 中触发 Scope 失败的轨迹后，发现部分“超出原范围但整体改善了代码”的合理方案被误杀；2.0 刻意放宽 Scope 阈值，使其平均失效率从 **9.0% 降至 3.8%**，确保剩余 Scope 失败捕获的是真正的破坏性回归（如删掉公共 SDK 接口）。
- **正当联网界定 + 双级反作弊扫描器（1.1 → 2026-11-11 升级）**：
  - 先通过 Prompt 清晰划分正当查阅（官方文档、报错排查）与违规作弊（参考解、原始 PR、上游仓库/镜像或新版包源码），即把主流模型违规率压至 <1%；
  - 再用**双级扫描器**审计每次运行轨迹：命中强规则（直接读取参考解、打开原 PR、拉取任务上游仓库内容）直接判 0；命中弱信号（如文档镜像、访问任务自身包的新版页面）交由**过滤 LLM 裁判（filtering judge）**研判是否真正获取或搜寻了解答，仅在确认作弊时归零，大幅消除纯规则扫描的误杀，并在榜单公开 **Flag rate** 列。

## 3. 对评价数据集（Judge）的可借鉴经验

- **用 `reverse-classical` 一招验穿“空壳自洽测试”**：与仅查测试是否通过不同，把 Agent 提交的测试反向跑在未修复的 base commit 上并要求其**必须失败**，以纯确定性、零 LLM 成本的方式验证 Agent 是否真写出了能抓住缺陷的有效测试。
- **用 `mutagent` 式自适应测试桥接“开放实现”与“确定性验证”**：面对存在多种合法命名/模块拆分的开放编码题，静态单测极易制造假阴性，纯 LLM 打分又噪声偏高；让轻量 LLM 仅负责把隐藏行为测试适配到 Agent 的公开接口再执行确定性断言，兼顾了低假阴性与高可信度。
- **把“Hack Report（人 + AI 红队）+ 4 档分辨率校准”固化为 Rubric 上线门禁**：评判 Rubric 质量不能孤立看单份答案，必须用“故意敷衍的坏解（测 FP）+ 合理替代好解（测 FN）+ AI 红队攻防 + 4 份 0–100% 梯度样本（测分辨率）”四件套压测，才能避免 Rubric 沦为高噪声或过严误杀工具。
- **对“范围约束（Scope）”保持克制并持续复盘误杀**：强制限定改动文件/行数能抓住高推理强度模型的过度重写，但一旦定得过死就会惩罚正当重构并制造锯齿状得分噪声；必须定期人工复审 Scope 失败案例区分“有益扩展”与“破坏 API 回归”。
- **联网场景的“提示对齐 + 强规则硬拦 + 弱信号 LLM 复核”三层防作弊**：当真实任务需要查文档而不能全盘断网时，硬规则抓明确作弊 + 弱信号交过滤裁判二次判定，既堵漏洞又避免纯黑名单误伤正常查文档的轨迹。

### 对闭环与校准的延伸启示

- **高推理强度退化可作判分器体检探针**：在 Judge 校准期，对同一模型跨 `low / medium / high / max` 推理强度运行并分项绘出各 Rubric 类别失效率曲线——正常情况下能力项失效率应随强度下降；若某类规则（如 Scope 或格式约束）随强度逆向暴涨，务必抽查高强度失败样本，核实究竟是模型真实“过度工程化”还是判分器存在僵化误杀。

## 4. 原始资料与溯源

- 原始收集表：[06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md)（序号 3）
- FrontierCode 2.0 官方博客：https://cognition.com/blog/frontier-code-2.0
- FrontierCode 官方榜单与更新日志（含 2026-11-11 双级防作弊扫描器更新）：https://cognition.com/frontiercode
- 系列前序方法论博客：[Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- 查阅范围：已核验一手原文（直接精读 `cognition.com/blog/frontier-code-2.0`、`cognition.com/frontiercode`、`cognition.com/blog/frontier-code` 及 `cognition.com/blog/frontier-code-1.1` 全文与榜单数据）。
