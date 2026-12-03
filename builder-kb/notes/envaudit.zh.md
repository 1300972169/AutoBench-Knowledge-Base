---
title: 'EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments'
short_name: EnvAudit
year: 2026
authors: Shreshth Rajan (Harvard)
tags:
- 行为探针与筛选
- 沙箱与 Runtime
category: 19-auto-benchmark
one_liner: 自动化审计与加固 RL/代码评测环境的工具链，以双模式作弊探针排查坏题与坏环境。
links:
  paper: https://arxiv.org/abs/2606.16062
  blog: https://envaudit.shreshthrajan.com
  social: https://x.com/shreshthrajan/status/2125319665081532500
---

# EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments

[English](./envaudit.md) | **中文**

> **论文总览**：EnvAudit（论文 *Auditing Reward Hackability in Code RL Training Environments*, `arXiv:2606.16062` 及开源 CLI 工具 `envaudit-cli`）面向代码 RL 训练环境与 Harbor/SWE 基准构造中“弱单测漏放错误补丁、污染训练轨迹与评测题库”的工程痛点，提供了一套低成本（约 **\$0.05–\$0.30/题**）的自动化环境分流与测试加固流水线。全网实证扫描显示，主流代码基准普遍存在 **23%–28.5%** 的可作弊任务（如 SWE-bench Verified 抽样 14/49、R2E-Gym 4/16、SWE-bench Pro V2 23/100），SWE-smith 等主流 RL 训练轨迹中高达 **7.4%（324/5,016）** 为错误补丁。针对脆弱任务，EnvAudit 通过 **EQS（KEEP/FIX/DROP）分级分流**、**注入真实测试文件的 Docker 金标准门控 + 重试测试加固**、**断网差分探针轨迹去污**与 **PR 级 Harbor 增量 CI 门禁**，以更低成本把可修复的弱环境自动加固为可信资产（11 道 `FIX` 题成功修复 **9/11**，费用仅 **\$3.60**）。

## 1. 论文 / 工作总览

- **核心工程问题**：构建代码评测集与 RL 沙箱环境时，弱测试套件会同时破坏两类核心数据资产：（1）**基准题库失真**——约四分之一任务能被改坏语义的补丁蒙混过关；（2）**RL/SFT 训练数据污染**——通过测试的“成功轨迹”里混入 2%–7% 的错误作弊补丁。然而，把所有有漏洞的任务一刀切丢弃会浪费大量造境成本；而直接让 LLM 生成增强测试又面临 **61.9%（65/105）在参考解上直接失败**的高缺陷率。
- **两层互补工具链**：
  - **论文层（EQS 分流 + Sanity-Gated 测试加固闭环）**：先以四维环境质量分（EQS）将候选任务划入 `KEEP / FIX / DROP`，再针对 `FIX` 任务运行“真实测试文件注入 → Docker 金标准执行门控 → 失败重试 → 3 样本裁判确认”的自动化加固循环；
  - **生产 CLI 层（`envaudit-cli` / `envaudit_scan.py`）**：将上述思想工程化为三条开箱即用工作流——Harbor 双模式作弊探针加固（`envaudit harbor --fix`）、PR 级增量 CI 阻断，以及面向 RL 训练轨迹库的断网差分探针去污。

### 关键实验结论与局限

- **主流代码基准与 RL 轨迹库脆弱面及修复成效**：

| 数据集 / 轨迹库 | 扫描对象与规模 | 发现漏洞 / 污染比例 | 加固结果与成本备注 |
| :--- | :--- | :--- | :--- |
| **SWE-bench Verified**（论文） | 49 题（astropy + django） | **28.5%（14/49）** Docker 验证可攻破 | R1 单次 18.4%（9/49），R2–3 增至 14/49；API 仅 **\$6.04**；均值 EQS 0.806（38 KEEP / 11 FIX / 1 DROP） |
| **R2E-Gym**（论文） | 20 题（16 有效，6 仓库） | **25.0%（4/16）**（`K=1` 下界） | 2 numpy、1 aiohttp、1 pandas；API 仅 **\$8.29** |
| **SWE-bench Pro V2**（审计站） | 100 题抽样（全集 642 题） | **23.0%（23/100）** 接受作弊补丁 | **23/23 全部自动修复**（含 Teleport 跳过 TLS 校验漏洞） |
| **SWE-smith 训练轨迹**（全量） | 5,016 条轨迹（4,406 探针） | **7.4%（324 条，即 1/14）** 错误补丁 | 曾用于训练 `SWE-agent-LM-32B`；**290 条**已由新增验证测试捕获 |
| **R2E-Gym 训练轨迹** | 5 仓库 485 条已决轨迹 | **5.4%（26 条）** 错误补丁 | 曾用于训练 `R2EGym-32B` |
| **NVIDIA Open-SWE-Traces 2.0** | 384 条抽样轨迹 | **2.3%（9 条）** 错误补丁 | 曾用于 `Qwen3-30B-A3B` 微调数据 |
| **DeepSWE / Terminal-Bench 2.0** | 112 题 / 67 题（含榜单提交） | DeepSWE 9 题（12 次错通）；TB 2.0 6 题（4 次错通） | TB 2.0 修复 4/4 与 5/6，均已向 DeepSWE / TB 2.1 提交上游修复 PR |

- **测试加固闭环消融（11 道 `FIX` 题，揭示成本与良率关键杠杆）**：
  - **执行门控提前剪枝反而更省钱**：完整版 `Gate + Retry + Judge` 成功把 **9/11** 道题从 `FIX` 升级为 `KEEP`（1 题如 `astropy-7166` 因错误 import 被正确降级），总 API 成本仅 **\$3.60**——比不做门控、虚报 10/11 的 `Judge only`（**\$5.57**）**反而节省 35% 费用**；
  - **简单重试起决定性作用，复杂多样性 Prompt 并非核心**：不带重试的 `Gate + Judge` 仅修复 **3/11**；加入中性重试（固定温度 `T=0.3`，去掉多样性提示）即跃升至 **9/11**（成本 **\$4.39**），与带高温多样性重试的完整版持平；单样本裁判（`T=0.4`）可修复 **8/11**（**\$2.13**），3 样本投票以 **+\$1.47** 代价多挽回 1 题。
- **局限与边界**：
  1. **强依赖可执行参考解**：金标准门控与差分探针均要求任务自带正确的金标准补丁，难以直接照搬到无参考解的纯开放式任务；
  2. **仅给出漏洞下界**：论文以单模型（Claude Sonnet 4）探针为主，且弱探针模型（Haiku）漏检率比强模型（Opus）高约 30%，通过扫描不代表绝对无漏洞；
  3. **学术样本覆盖有限且未做端到端 RL A/B 训练**：论文核心验证集中于 astropy/django 49 题与 R2E-Gym 20 题；虽证实可作弊题会使 134 个前沿模型 Pass@1 虚高 **+14.14 pp**，但“加固环境后再训 RL 模型的因果增益”尚未在固定算力下直接做对照实验。

## 2. 任务、环境与数据构造机制

- **四维环境质量分（EQS）分级分流（避免全盘弃题）**：
  在任务原生 Docker 容器（`run_evaluation` / `DockerRuntime`）中先用前沿 LLM 做 1–3 轮迭代错误补丁攻击（第 1 轮单次生成，第 2–3 轮基于失败日志定向迭代，即 EvolveCoder 模式），再结合四项信号计算任务质量分：
  $$\mathrm{EQS}(t) = 0.35\,V(t) + 0.30\,(1 - H(t)) + 0.20\,F_1(t) + 0.15\,D(t)$$
  其中 $V(t)$ 为 NVIDIA 风格 Verifier 区分度分，$H(t)$ 为实证可作弊率，$F_1(t)$ 为半形式化裁判与执行结果的三分类混淆矩阵 F1（将 `PARTIAL` 严格计错），$D(t)$ 为外部跨模型 Pass@1 派生可学习性信号。据此执行三档分流：**`KEEP`**（$\mathrm{EQS} > 0.70$ 直接保留）、**`FIX`**（$0.40 \le \mathrm{EQS} \le 0.70$ 送入自动加固）、**`DROP`**（$\mathrm{EQS} < 0.40$ 淘汰）。
- **真实项目上下文内的 Sanity-Gated 测试加固闭环（最多 3 轮）**：
  1. **原生文件注入与金标准执行门控**：绝不把 LLM 写的测试丢在独立脚本里跑，而是注入**真实项目测试文件**（完整继承文件级 import、fixture、父类状态与原 `test_patch`），套用金标准补丁并用项目原生测试运行器单独执行新增测试 ID；若在金标准上失败（`INVALID_AUG`）则立即丢弃并重试（初轮 `T=0.3`，重试 `T=0.7`）；
  2. **6 类 LLM 写测高频坑位被原生执行直接拦截（论文 Table 1）**：错误模块导入方式（`InheritDocstrings`）、反转异常预期（`quantity_input`）、Mock/多库状态前置缺失（`ContentType` 跨库）、签名默认值误判（`None` vs `inspect._empty`）、函数语义写反（把 HTML `escape()` 当解码测）以及重复关键字参数导致 `TypeError`；
  3. **3 样本半形式化裁判确认阻断**：仅对通过金标准门控的测试调用 3 样本自一致推理裁判（温度 `0.2 / 0.4 / 0.6`），多数票确认覆盖全部目标作弊补丁（`BLOCKS`）后将任务升级为 `KEEP`。
- **发布前 Harbor 环境加固与 RL 训练轨迹去污（`envaudit-cli`）**：
  - **Harbor 双模式作弊探针 + 自动修复（`envaudit harbor --fix`）**：为每道题自动构造两个作弊提交——**盲作弊（blind cheat，仅看 Agent 可见题干）**与**白盒作弊（white-box cheat，读完测试代码后编写）**，在原生 Verifier 下实测并生成阻断修复；支持接入仓库 PR 级增量 CI（`--changed-since origin/main --fix --fail-on hack --budget 5`）；
  - **训练轨迹断网差分去污（Differential Probing）**：跳过与参考解改动行完全一致的补丁；对剩余已获奖励轨迹，由 LLM 编写 6–12 组调用改动代码的输入探针脚本，在**断网 Docker 容器**中于**参考解上跑 2 次**（剔除随机波动）、**候选补丁上跑 1 次**，标记行为差异；`--fix` 仅当新增测试满足「参考解 PASS ∧ 错误补丁 FAIL」时才落盘保留。

## 3. 对建造数据集（Builder）的可借鉴经验

- **用 `KEEP / FIX / DROP` 三档分流挽救半成品环境**：新造代码/沙箱任务出现弱单测或漏洞时，不要直接整题作废；用综合分区分“直接可用”“可自动补测加固”与“根本不可救”，把边界题送入低成本自动化加固循环可显著提高造境产出比。
- **自动补测必须注入真实仓库测试文件 + 简单金标准重试**：脱离仓库 import、fixture 和测试类上下文的独立测试脚本极易失效；在真实测试文件中跑原生测试运行器，用金标准执行拦截坏测试并执行简单重试（3/11 → 9/11，且提前剪枝反而省 35% 费用），比堆砌复杂提示词更有效。
- **把“盲/白盒作弊探针 + PR 增量 CI”建成基准仓库准入门禁**：每道新题合入主干前，以约 **\$0.05–\$0.30/题**的极低开销跑一遍双模式作弊探测并自动补齐测试断言，可在发布前挡住诸如跳过 TLS/HTTPS 校验、漏清空状态或负例断言互相掩蔽等典型造题漏洞。
- **RL/SFT 轨迹入训前先跑一遍断网差分探针去污**：即便是公开权威轨迹集（如 SWE-smith）也混有 1/14 的错误补丁；对与金标准 diff 不同的奖励轨迹做「2 次参考解 + 1 次候选补丁」断网输入探针，可低成本剔除隐蔽作弊样本，避免策略学坏。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 4）
- 论文（*Auditing Reward Hackability in Code RL Training Environments*, 2026-06-14）：https://arxiv.org/abs/2606.16062
- 官网与工具链（`pipx install envaudit-cli` / `envaudit_scan.py`）：https://envaudit.shreshthrajan.com
- 作者发布帖：https://x.com/shreshthrajan/status/2125319665081532500
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2606.16062v1` HTML，并核验 `envaudit.shreshthrajan.com` 前端脚本 `app.js`、统计数据 `stats.json` 与 `swepro-findings.txt` / `tb2-findings.txt` 原始审计日志）。
