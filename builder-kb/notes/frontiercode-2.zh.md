---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- 任务设计
- 真实轨迹挖矿
- 难度与抗饱和
category: 06-code-benchmark
one_liner: 20+ 开源维护者构建的 132 题生产代码可合并性基准，以精简欠规格指令与 80% 改写参考解防饱和。
links:
  blog: https://cognition.com/blog/frontier-code-2.0
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

[English](./frontiercode-2.md) | **中文**

> **工作总览**：Cognition 团队于 2026 年 10 月发布的第二代生产级软件工程基准（共 **132 题**，沿用并升级 1.0/1.1 的“PR 可合并性 Mergeability”范式）。相比大多数将实现方式与边界条件写死的传统编程基准，FrontierCode 2.0 联合 **20+ 位顶级开源项目维护者**（每题投入超 **40 小时**），在不完整自然需求下考察模型推断隐含约束、复用既有抽象与遵守仓库规范的“彻底性（Thoroughness）”。相比 1.1，2.0 将仓库覆盖面扩大 **55%**（新增安全补丁与性能优化类别）、阻断性检查项增加 **43%**（其中 Thoroughness 类阻断项暴增 **3×**，从 168 增至 501）、参考解平均修改文件数增加 **67%**、修改代码行增加 **89%**、代码库体积扩大 **25%**；且通过更严格的人机联合审计，**80%** 任务的参考解相对原始上游 PR 做了修正（1.0 为 60%）。发布时榜首 Claude Opus 5.5 仅得 **47.3%**，后续更新的 Claude Fable 5.2 亦仅 **50.2%**，远未饱和。

## 1. 论文 / 工作总览

- **核心问题**：随着模型在详尽规格（如 Terminal-Bench 4.0 中把接口、边界语义、加速比阈值与隐藏校验门禁逐条写明的任务）上表现越来越好，仅测“按详尽说明书写通单测”的基准正在快速饱和，并掩盖了 Devin 生产部署中的核心痛点——**真实用户只会给非正式、不完整的简短需求**，期望 Coding Agent 自主推断未明说的约束（如清理生成器资源、不破坏公开 SDK API、覆盖同构兄弟代码路径、写出真正能抓 Bug 的测试），否则仍需人工反复返工。
- **三大核心考察维度**：
  1. **功能正确性（Functional correctness）**：不仅修通表面报错，还须满足所有隐含正确性前提；
  2. **意图推断与扩展（Interpreting and expanding on an informal prompt）**：从简短需求与代码库上下文自主补齐未显式声明的边界处理；
  3. **合理设计与范围克制（Design and scoping choices）**：复用现有抽象、遵循仓库惯例、平滑集成且不越界重构。
- **从 1.0 → 1.1 → 2.0 的演进**：
  - **1.0（2026-06-08）**：确立“维护者是否愿意合并该 PR”的 Mergeability 标准，覆盖 36 个旗舰开源仓库的 150 题（Extended 150 / Main 100 / Diamond 50），每题由维护者投入 40+ 小时并经 Cognition 研究员全量人工复核；
  - **1.1（2026-07-07）**：区分正当联网查文档与不正当查上游答案，并审计 1,000+ 判分条目放宽了 75 条过严标准、弃用 Diamond 子集；
  - **2.0（2026-10-27）**：重建为 **132 题**新套件，仓库数 +55%、阻断条目 +43%、修改文件数 +67%、修改行数 +89%、代码库规模 +25%，并大幅扩张 Thoroughness 检查与安全/性能优化类真实任务。

### 关键实验结论与局限

- **主榜与分层区分度（官网持续更新榜单 + 2.0 博客，每模型在各推理强度跑 5 次取最优强度均值）**：
  - 发布时（2026-10-27）最高分 **Claude Opus 5.5** 仅 **47.3%**（对比 1.1 的 54.6%），后续更新榜首 **Claude Fable 5.2 (xhigh, Claude Code)** 达 **50.2%**（Pass rate 54.7%，均成本 \$17.73/次）、Opus 5.5 (max) **47.3%**（\$12.82）、**Gemini 4 Neon (high, Antigravity CLI)** **46.2%**（\$4.38）、**GPT-6.2 Astra (max, Codex)** **44.2%**（\$5.97）、**GPT-6.2 Sol (max, Codex)** **43.8%**（\$1.29）；
  - **拉开梯队的能力远超 1.1**：在 1.1 上 GPT-6 Astra（53.3%）与 SWE-2（50.0%）、Grok 4.7（47.6%）、Kimi K3（44.2%）挤在 ~10 分窄区间内；到 2.0 上，Opus 5.5（47.3%）与 GPT-6 Astra（44.0%）仍居第一梯队，而 Grok 4.7（28.9%）、Gemini 4 Argon（27.6%）、Muse Wonder 1.0（25.3%）、SWE-2（24.1%）、DeepSeek V4.1 Flash（20.2%）、Kimi K3（18.9%）被大幅拉出 20+ 个百分点落差；
  - **成本帕累托前沿**：高端为 Opus 5.5 / Fable 5.2，性价比侧为 GPT-6.2 Sol（43.8% / \$1.29）、GPT-6.1 Sol（39.6% / \$1.03）、Haiku 5.5（28.9% / \$0.37）、GPT-6 Luna（22.7% / \$0.17），开源模型整体落后闭源前沿明显。
- **高推理强度下的非单调退化（Effort–Performance Non-Monotonicity）**：
  - 随推理强度从 `low` 提到 `max`，模型通过实现类标准（Implementation criteria）的比例上升（如 Opus 5 从 79.3% 升至 83.0%），但**范围约束（Scope criteria）通过率显著暴跌**（1.1 上 Opus 5 从 69.2% 跌至 51.1%，Opus 4.8 从 81.9% 跌至 70.9%）；即便在 2.0 刻意放宽 Scope 阻断后，4 大前沿模型在 Scope 上的失效率仍随推理强度逆向升高（low **3.8%** → max **4.9%**），而其余 8 类阻断失效率均随强度上升显著下降（如 Thoroughness 26.0% → 15.3%、Core behavior 20.9% → 12.3%）。
  - **典型翻车案例**：
    1. *Mock Service Worker (`msw-fix-reset-generator-state`)*：修复 `resetHandlers()` 未重置生成器解析器的 Bug。Opus 5.5 在 low→max 全部 5 档（各 0/5）都直接丢弃旧生成器引用而未关闭生成器，导致用户写在 `finally` 块中的资源清理逻辑永不执行——表面满足字面需求，却违反资深 JS 维护者的隐含 Thoroughness 预期；
    2. *PostHog Android SDK*：修复启动时实时队列与遗留 `PostHogSendCachedEventsIntegration.kt` 并发发送缓存事件的竞态。GPT-6 Astra 在 low 强度克制修改（5/5 全过），但在 max 强度过度重写，直接删除公开 SDK 类并改写 `posthog.api`（2/5 通过），引发不必要的破坏性 API 变更。
- **局限与边界**：
  1. **全题库闭源**：为防止训练污染，Cognition 未公开 132 题任务包与判分细则（仅官网展示交互式示例与方法论），外部研究者无法独立复现或自定义消融；
  2. **极高人力造题成本**：依赖 20+ 顶级开源维护者单题投入 40+ 小时及多轮 pod 审稿，规模扩展成本高昂；
  3. **模型与 Harness 强耦合**：不同模型分别在各自推荐 Harness（Claude Code / Codex / Antigravity CLI / Devin CLI / Mistral Vibe 等）下评测，榜单分数反映“模型 + Harness”联合体。

## 2. 任务、环境与数据构造机制

- **由真实仓库维护者手工选题（而非脚本批量抓取单 PR）**：
  - 放弃 SWE-bench 式的单 PR 自动化抓取，改由 Celery、Budibase、uppy、Mattermost 等旗舰开源仓库的一线核心维护者从**多 PR 链路（multi-PR chains）与自由形式真实需求**中挑选高价值工程任务，覆盖语言数达 SWE-Bench Pro 的 **3 倍**，2.0 进一步将仓库数扩增 **55%** 并系统纳入**安全补丁（security patches）与性能优化（performance optimizations）**。
- **双段式精简 Prompt 设计（反“保姆式过度规格”）**：
  - 每个任务提示拆为两块：（1）**人类真实口吻的精简任务描述**（长度仅约为 SWE-Bench Pro 的 **1/3**，故意保留合理欠规格，要求 Agent 像人类贡献者一样从上下文推导意图）；（2）类似 `AGENTS.md` 的**仓库通用工程守则**（编译、测试、Lint、代码风格与分支规范）。
- **深度人机审计改写上游参考解（80% 不同于原 PR）**：
  - 并不迷信上游已合并 PR 即为无瑕真值——Cognition 在 2.0 中加强了对题干、参考解与判分条目的联合人工+自动化审计，频繁发现原上游 PR 的隐蔽边界缺陷，导致 **80% 的 2.0 任务参考解相对原始上游 PR 进行了修订**（1.0 为 60%）；甚至在一次自动化审计流水线中，Agent 发现了某上游仓库真实存在的**安全漏洞**，经人工确认后负责任地回报给上游维护者。
- **以“Thoroughness（彻底性）”与更大变更面作为抗饱和主轴**：
  - 与单纯堆砌补丁行数不同，FrontierCode 2.0 同时拉大任务作用域（参考解修改文件数 +67%、LOC +89%、仓库大 +25%）并将 **Thoroughness 类阻断项扩至 3 倍（168 → 501 条）**，重点构造两类需要跨代码库全局推理的隐含要求：
    - *修尽同类缺陷*（题干仅指出某条代码路径的 Bug，但兄弟路径存在同源缺陷）；
    - *补齐对称支持*（题干请求新特性时仅举了一种输入类型，但仓库同类实现同时支持其他输入类型）。
- **允许“正当联网”的真实开发环境**：
  - 不采用粗暴断网（因为部分真实任务本就需要查阅外部 API 契约，且检索已是现代 Coding Agent 核心能力），而是保留常规联网权限并在 Prompt 中清晰界定正当联网（查文档/报错）与禁止行为（查上游仓库/PR/新版包源码），把防泄漏防线移至事后扫描器。

## 3. 对建造数据集（Builder）的可借鉴经验

- **上游 PR 绝不等于合格真值——必须做“参考解加固审计”**：高达 **80%** 的上游 PR 经人机联合审计后都暴露出边界遗漏甚至真实安全漏洞，说明 AutoBench 从开源 PR 构造代码基准时，绝不能把原始 merge commit 直接当无瑕 Oracle，而需引入对抗测试与自动化漏洞/边界审计对参考解做二次加固。
- **用“欠规格精简题干 + 仓库守则”替代“剧透式详尽规格”**：把 Prompt 压到传统基准的 1/3、只给人类维护者级别的简短需求并把通用工程习惯抽到 `AGENTS.md` 式守则中，再用 Thoroughness 维度（兄弟路径同类 Bug、对称类型支持、隐式资源清理）构造核心难度，可显著避免模型靠“按清单填空”刷爆基准。
- **主动设计会暴露“过度工程化”的真实约束场景**：PostHog 案例表明，在保留公开 API 表面与兼容性边界的成熟仓库中出题，能够精准捕捉高推理强度模型“想太多、乱删公开类、越界重构”的真实退化现象——这种反直觉的非单调信号对区分真正稳健的工程 Agent 极有价值。
- **多阶段 Pod 审稿 + 盲做验题**：采用“维护者起草 → Pod Lead 迭代审查 → 研究员终审并随机抽题亲手盲做（验证题干无歧义与公平性）→ 任意阶段可打回重审”的流水线，可把任务歧义与假阴性压到极低。

### 对闭环与演化的延伸启示

- **基准演化须随模型能力动态迭代“难度维度”而非只加题量**：从 1.0 → 1.1 → 2.0 的实践表明，旧基准饱和后不能仅靠机械扩充代码行数或堆砌更偏门的算法题，而应通过分析前一版失败分布与用户生产痛点，精准上调高区分度维度（如 2.0 将 Thoroughness 阻断数翻 3 倍、放宽过严 Scope 阻断使失效率从 9.0% 降至 3.8%），使迭代后的基准既更难又更公平。

## 4. 原始资料与溯源

- 原始收集表：[06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md)（序号 3）
- FrontierCode 2.0 官方博客：https://cognition.com/blog/frontier-code-2.0
- FrontierCode 官方榜单与更新日志：https://cognition.com/frontiercode
- 系列前序方法论博客：[Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- 查阅范围：已核验一手原文（直接精读 `cognition.com/blog/frontier-code-2.0`、`cognition.com/frontiercode`、`cognition.com/blog/frontier-code` 及 `cognition.com/blog/frontier-code-1.1` 全文与榜单数据）。
