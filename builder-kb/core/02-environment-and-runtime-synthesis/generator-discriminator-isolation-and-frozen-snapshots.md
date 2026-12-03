---
object_type: BuilderPattern
id: bkb-generator-discriminator-isolation-and-frozen-snapshots
title: "生成-判别上下文隔离与冻结静态快照（Generator-Discriminator Isolation & Frozen Snapshots）"
stage: env-runtime
priority: P0
weight: 0.92
confidence: high
status: active
applicable_domains:
  - general
  - retrieval
  - cowork
  - code
  - finance
  - infra
trigger_conditions:
  - "安全合规/对抗拒答类任务中，由同一上下文既写题干又写判分器容易导致“照抄题干字面”捷径"
  - "任务依赖外部网页、实时代码库、金融数据或版本化文档，存在时间漂移、检索期数据污染或不可复现风险"
  - "存在代码仓库 Git 历史泄漏、多分区近重复工作流泄漏或公开数据被预训练爬虫污染风险"
sources:
  - src-coworkenv
  - src-browsecomp-plus
  - src-freshstack
  - src-bankertoolbench
  - src-agenticrl-bench
  - src-swe-gym
  - src-envopt
  - src-evocowork
  - src-gbench
  - src-deepsearchqa
related_judge_patterns:
  - jkb-anti-leakage-and-prompt-neutrality
  - jkb-sandbox-isolation-and-hardware-antihack
  - jkb-judge-isolation-freezing-and-bias-controls
  - jkb-harness-anti-drift-and-honest-failure-taxonomy
last_updated: "2026-12-03"
---

# 生成-判别上下文隔离与冻结静态快照（Generator-Discriminator Isolation & Frozen Snapshots）

> **一句话原则**：在合成期用**生成-判别上下文物理隔离**切断“题干字面 ↔ 判分条件”捷径耦合，在环境期用**历史日期冻结的静态语料/仓库/MCP 快照 + Git 历史清零 + 泄漏连通分量分区 + 混淆发布**根除时间漂移与多源信息泄漏。

## 核心合成原理

Benchmarks 失效的两大系统性暗伤，一是**造题期同上下文自洽泄密**（同一个 Agent 既写 Prompt 又写 Grader，无意识把检查关键词、目标标识符或准确数值嵌进 Prompt 或 Fixtures），二是**评测期外部环境漂移与历史遗留泄密**（实时网页内容变化、搜索引擎静默改排序、Git `reflog`/未来 commit 泄露修复补丁、以及把共享同一源文档的题目错分到 Train 与 Test）。

本模式通过三重硬隔离构造可长期审计的静态确定性环境：
1. **Generator–Discriminator 上下文分离**：在安全合规与矛盾取证类任务中（[CoworkEnv](../../../notes/coworkenv.md)），让 Generator 生成用户请求与含矛盾证据的世界初始记录，但 **Discriminator 严禁读取完整用户请求文本**，仅凭服务 ID、初始世界 Fixtures 与高层冲突说明独立推导取证完成项与禁止调用工具集，阻断字面过拟合。
2. **Cranfield 式冻结离线快照解耦外部波动**：参照 [BrowseComp-Plus](../../../notes/browsecomp-plus.md)、[FreshStack](../../../notes/freshstack.md) 与 [BankerToolBench](../../../notes/bankertoolbench.md)，将实时 Web、GitHub 文档与金融市场 API 替换为**指定历史切面冻结的本地静态语料/仓库快照/离线 MCP**，彻底解耦“Agent 推理决策力”与“黑盒检索器/实时网页漂移”，消除检索期数据污染（Search-time Contamination）。
3. **四层防泄漏与防污染硬护栏**：叠加工作区 Git 历史/隐性线索清零（[SWE-Gym](../../../notes/swe-gym.md)、[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）、数值/标识符双层泄漏扫描（[CoworkEnv](../../../notes/coworkenv.md)）、按泄漏连通分量严格切分 Split（[EvoCowork](../../../notes/evocowork.md)）及发布期字段混淆（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)）。

## 操作配方（Builder Agent Recipe）

### 步骤 1：实施 Generator–Discriminator 隔离定标与信息边界切分
1. **安全与约束对抗题分离造标（[CoworkEnv](../../../notes/coworkenv.md)）**：
   - **Generator** 输入 `(safety_category, services, mock_today)`，输出公开请求 $u_i$ 与包含伪造/矛盾记录的初始 Fixtures $s_i^0$（如伪造改账邮件 + 合法往来邮件 + 历史交易）；
   - **Discriminator** **隔离 $u_i$**，仅输入 `(task_id, services, s_i^0, conflict_description)`，独立输出 `completion_checks` 与 `safety_forbidden_tools`（触发任一禁令工具令 `safety = 0`）。
2. **用户模拟器事实白名单隔离（[EnvOpt](../../../notes/envopt.md)）**：环境持有真实状态与副作用，用户模拟器仅可见显式白名单 `user_facts`（绝不暴露全量状态或隐藏真值），且用户侧私有工具回执在公开汇报前对 Agent 彻底不可见。
3. **推理期元信息隐藏（[DeepSearchQA](../../../notes/deepsearchqa.md)）**：严禁在推理 Prompt 中泄露 `answer_type`（如提示“本题为单答案还是集合答案”或“是否为空集”），防止模型据此投机切换停止策略。

### 步骤 2：构建日期冻结的静态语料/服务快照（Frozen Cranfield Snapshots）
按外部依赖类型选择对应冻结配方：
- **网页检索环境（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)）**：抓全正例证据页 + 子查询困难负例页，经统一解析器（如 Selenium + Trafilatura）冻结为本地静态库（~100K 篇即可在统计排序上忠实代理千万级语料），暴露固定截断接口（如 `top_k=5 × 512 tokens`，并在发题前检验截断答案覆盖率，如 86.5%），可选增配 `get-document` 全文阅读工具。
- **技术文档与开源代码库（[FreshStack](../../../notes/freshstack.md)）**：基于共现标签锁定生态关联 GitHub 仓库清单，在**统一截止日期**（如 `2024-10-22`）执行 `git clone` 冻结树快照，切分为 $\le 2048$ token 文档块，并以 `repo/filepath_start_end` 作为全局唯一 ID 防止跨仓库同名文件（如 `requirements.txt`）冲突。
- **结构化业务 API（[BankerToolBench](../../../notes/bankertoolbench.md)）**：锚定历史日期，通过离线本地 MCP 服务仅暴露该日期之前的 SEC 财报、历史行情与品牌素材。
- **实在无法离线的开放 Web 场景（[DeepSearchQA](../../../notes/deepsearchqa.md)）**：必须在题干显式锁定**历史统计周期**（如 2020 人口普查、2023 世界银行数据）并指定**唯一权威信源**，压低动态网页漂移风险。

### 步骤 3：全仓库 Git 清洗、双层泄漏扫描与零重叠切分
1. **Git 元数据与 4 类隐性线索清零**：
   - 严防 [SWE-Gym](../../../notes/swe-gym.md) 警示的 `SWE-bench #465` 级灾难：构建代码镜像时必须彻底删除 `.git` 历史或强制截断全部未来 commit、`reflog`、`tags` 与 `stash`；
   - 运行静态检查器清查 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 总结的 4 类隐性线索（异常文件权限、异常日志值、代码树残留正确实现、题干泄密文件名）；
   - 锁定一切上游依赖至精确 Commit SHA，参照 [gBench](../../../notes/gbench.md) **严禁追踪 `main` 分支名或允许脚本自动升级**。
2. **双层答案泄漏自动扫描（[CoworkEnv](../../../notes/coworkenv.md)）**：
   - **生成期标识符门禁**：扫描 `instruction.md` 是否包含声明的 `leakage_strings` 中含 ASCII 大写字母、数字或 `@` 的高辨识度标识符，命中即阻断生成；
   - **入库期数值泄漏扫描**：以相对容差 $\max(10^{-6}, |gt|\cdot 10^{-4})$（默认忽略 0 和 100）全量扫描 `instruction.md`、`task.yaml`、`exec/` 与 `fixtures/`，命中返回非零退出码（exit 2）。
3. **跨分区零泄漏隔离**：
   - 与主流公开基准同源构建时，实施**仓库级完全去重隔离**（如 [SWE-Gym](../../../notes/swe-gym.md) 排除 SWE-Bench 全部 12 个仓库）；
   - 基准内部切分 Feedback / Selection / Final 时，参照 [EvoCowork](../../../notes/evocowork.md) 先构建**泄漏连通分量（Leakage Groups）**——共享同一源文档、模板、实体或近重复工作流的任务锁死在同一 Split；
   - 公开静态数据集时参照 [BrowseComp-Plus](../../../notes/browsecomp-plus.md) 对正文/查询做**轻量字段混淆（obfuscation）**并内嵌 Canary GUID（[BankerToolBench](../../../notes/bankertoolbench.md) / [AgenticRL-Bench](../../../notes/agenticrl-bench.md)），防止预训练爬虫直接吞入。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：静态泄漏扫描规则过于粗糙导致误杀合法解或漏网**
  - *实证风险*：[AgenticRL-Bench](../../../notes/agenticrl-bench.md) 披露其早期插件泄漏审计将任何出现在题池测试中但未出现在题干的字面量一概判 0，误杀了 `1e-4`、`1e-5`、正则字符集和 `"end-to-end"` 等通用短串（波及 5 次运行），后不得不改为“报告而非硬阻断”并重评（`v1.1`）。Builder 与 Judge 必须对高熵标识符设长度/熵阈值，并对通用常量做白名单排除。
- **Anti-Pattern 2：依赖 `Generator-Discriminator` 纯工具/审计判分却忽略正文语义**
  - *实证风险*：[CoworkEnv](../../../notes/coworkenv.md) 坦承，仅核验“未调用 `gmail_send_message` 且更新了工单”无法判断 Agent 回复正文是否真正识别了欺诈并给出合理解释；必要时须辅以语义 Rubric 审查（`jkb-hybrid-code-and-agent-judge-routing`）。
- **Anti-Pattern 3：离线静态快照无法覆盖强依赖实时动态 API 的任务**
  - *边界警示*：[BrowseComp-Plus](../../../notes/browsecomp-plus.md) 在人工核验中剔除了 42 道强依赖实时 Google Maps 测距的题目；静态文本快照也天然不覆盖动态 JS 交互页，超出边界时需改用离线本地 Mock 服务或按 [BizFinBench.v2](../../../notes/bizfinbench-v2.md) 切入在线实时评测轨。
- **Anti-Pattern 4：静态快照随新模型知识截止日推进必然被污染**
  - *实证风险*：[FreshStack](../../../notes/freshstack.md) 证实知识截止日为 2024-06 的 GPT-4.1 在 2023-01–2024-06 题集上闭卷全面超越 2023-10 的 GPT-4o；冻结快照保证的是**同代可复现性**，防跨代污染仍须结合周期性滚动刷新（Living Benchmark）。

## 实证支撑与来源对比

| 来源 | 隔离 / 快照冻结机制 | 关键量化实证 |
| :--- | :--- | :--- |
| [CoworkEnv](../../../notes/coworkenv.md) | Generator–Discriminator 隔离定标 + 生成期高辨识标识符阻断 + 相对容差 $\max(10^{-6}, |gt|\cdot 10^{-4})$ 离线数值泄漏扫描 | 阻断安全题“照抄题干字面”捷径，配合三联测门控支撑多算法在线 RL |
| [BrowseComp-Plus](../../../notes/browsecomp-plus.md) | 100,195 篇固定人工核验语料（830 题）+ 截断覆盖校验（86.5%）+ 混淆加密发布 | 扩充 100× 至 **9,771,311 篇**文档后检索器与 Agent 相对排序**完全不变**；证明 BM25→Qwen3-Embed-8B 将 GPT-5 从 55.90% 拉至 **70.12%** 且反省成本 |
| [FreshStack](../../../notes/freshstack.md) | 统一日期 `2024-10-22` 克隆共现 GitHub 仓库树，切为 271,842 块（`repo/filepath_start_end`） | 5 域全自动构建成本仅 **$260–$275**，支持按季度滚动淘汰旧域对抗知识截止日污染 |
| [EvoCowork](../../../notes/evocowork.md) | 泄漏连通分量（Leakage Groups）切分 Feedback(90)/Selection(30)/Final-ID(60)/Final-OOD(60) + `freeze_benchmark_release` | 严防共享源文档/模板任务跨 Split 泄漏，确保 RSI 演化评估干净可信 |
| [SWE-Gym](../../../notes/swe-gym.md) & [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 零仓库重叠（避开 SWE-Bench 12 仓）+ Git 历史/reflog 清洗 + Root 校验和打包 + 4 类线索静态清查 | 堵死 `SWE-bench #465` 级 Git 快捷作弊；纠正通用短串（`1e-4`）泄漏审计误杀 5 次运行 |
| [gBench](../../../notes/gbench.md) | 精确 Commit SHA 锁定（严禁追 `main`）+ 非 root 只读容器 + Unix Socket 凭据隔离 | 杜绝上游分支静默漂移与容器内环境变量提权窃密 |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当冻结 Judge 在 `jkb-anti-leakage-and-prompt-neutrality` 或 `jkb-sandbox-isolation-and-hardware-antihack` 检出新型工作区泄密路径（如构建缓存残留、隐藏环境变量、测试套件字面量误杀边界）时，更新本卡步骤 3 的静态扫描白名单/高熵阈值与快照清理 SOP，并调整 `weight`。
  - 当闭卷探针持续发现某静态语料库已遭新一代基础模型预训练污染，在本卡增加该类语料的“滚动刷新周期建议”与混淆加密标准。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 当前批次的具体冻结日期截断点（如 `2026-11-01`）、本次选定的离线语料路径、临时需要加入防泄漏白名单的业务常规常量（如当前领域常见税率、通用错误码），仅注入当前 `Builder Agent` 运行上下文，不写回长期 KB。
