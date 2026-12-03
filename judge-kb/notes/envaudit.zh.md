---
title: 'EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments'
short_name: EnvAudit
year: 2026
authors: Shreshth Rajan (Harvard)
tags:
- 反作弊与隔离
- 可解性与判分器自检
category: 19-auto-benchmark
one_liner: 揭示 SWE-bench 28.5% 作弊漏洞与 LLM 测试 61.9% 缺陷率，用金标准门控与变异测试验判分器。
links:
  paper: https://arxiv.org/abs/2606.16062
  blog: https://envaudit.shreshthrajan.com
  social: https://x.com/shreshthrajan/status/2125319665081532500
---

# EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments

[English](./envaudit.md) | **中文**

> **论文总览**：EnvAudit（论文 *Auditing Reward Hackability in Code RL Training Environments*, `arXiv:2606.16062` 及开源 CLI 工具 `envaudit-cli`）系统审计了主流代码基准与 RL 沙箱中“弱判分器放过错误补丁”对评测可信度的破坏。对 134 个前沿模型提交的随机效应元分析证明，在相同人工难度分层下，可作弊题会使 Pass@1 虚增 **+14.14 pp**（$p < 10^{-6}, I^2 = 0\%$，123/134 个模型方向为正）；在 SWE-bench Verified（28.5%，14/49）、R2E-Gym（25.0%，4/16）、SWE-bench Pro V2（23.0%，23/100）以及 DeepSWE、Terminal-Bench 2.0 榜单提交中均抓出真实作弊通过案例。对裁判设计最具警示意义的实证发现是：**仅靠 LLM Judge 审查 LLM 生成的增强测试，会漏掉高达 61.9%（65/105）在参考解上直接失败的坏测试**；必须建立「双边 Docker 实测门控（参考解 2 次通过 ∧ 作弊补丁失败）+ 零 LLM Grader 变异测试（`--mutate`）」的硬核判分器体检体系。

## 1. 论文 / 工作总览

- **核心评测失真问题**：在代码基准与可验证奖励 RL 环境中，人们往往默认“确定性单测 / 脚本 Verifier 即客观可靠”。EnvAudit 揭示了两层叠加的验证盲区：
  1. **既有确定性 Verifier 普遍存在可乘之机**：断言覆盖不全、负例条件耦合或脆弱的 `stdout` 子串匹配，既在榜单上系统性抬高分数，也让训练轨迹混入大量虚假正例；
  2. **“用 LLM 裁判去审 LLM 写的测试”严重失效**：缺乏容器实测约束时，LLM 裁判极易把根本跑不过参考解的坏测试误判为“成功阻断作弊（`BLOCKS`）”，制造灾难性的虚假安全感。
- **审计覆盖面**：涵盖 SWE-bench Verified（49 题深度审计 + 134 个公开模型提交元分析）、R2E-Gym（20 题 / 16 有效）、SWE-bench Pro V2（100 题抽样）、DeepSWE（1,344 次榜单提交 / 112 题）、Terminal-Bench 2.0 / Science（142 次提交 / 67 题），以及 SWE-smith（5,016 条）、R2E-Gym（485 条）、NVIDIA Open-SWE-Traces 2.0（384 条）三套训练轨迹库。

### 关键实验结论与局限

- **134 个前沿模型随机效应元分析（量化弱判分器对榜单的真实扭曲）**：
  - **严格控制难度混淆**：采用 SWE-bench/experiments 仓库 134 个公开提交，按 93 名 Python 开发者预设的**人工难度分层**做控制——作者明确指出**不能用跨模型平均通过率 $p_{\text{solve}}$ 做难度控制**，因为可作弊性本身就会人为抬高 $p_{\text{solve}}$，造成循环抵消偏差；
  - **一致且高度显著的分数虚高**：DerSimonian-Laird 随机效应元分析显示，同一人工难度分层内，可作弊题相对稳健题的 Pass@1 虚高 **$\hat{\Delta} = +14.14\text{ pp}$**（95% CI `[+11.80, +16.48]`，单侧 $p < 10^{-6}$，异质性 **$I^2 = 0\%$**，123/134 个模型为正；未分层效应达 +25.64 pp），且在提交年代（pre-2025/2025/2026）、模型家族、Pass@1 分位与脚手架各子群中方向完全一致。
- **LLM 裁判审查测试的 61.9% 漏检实证（11 道 `FIX` 题修复消融）**：

| 验证与修复配置（11 道 `FIX` 题） | 宣称升级数量 | API 成本 | Docker 实测复核结论 |
| :--- | :---: | :---: | :--- |
| **Judge only**（无 Docker 门控、无重试） | 10 / 11（虚假） | \$5.57 | 分层抽样 8 条 `BLOCKS` 经 Docker 复验：**仅 1 条真实有效、6 条为 `INVALID_AUG`、1 条 pytest parametrize 收集边界** |
| **Gate + Judge**（事后套门控、无重试） | 3 / 11 | — | 105 次有效门控中 **65 次在金标准上直接失败（61.9% 缺陷率）** |
| **Gate + Retry + Judge（完整版）** | **9 / 11** | **\$3.60** | 门控提前淘汰坏测试反而省 35% 费用；`astropy-7166` 错误 import 被全拦并正确降级 |
| 消融多样性提示（中性重试，`T=0.3`） | 9 / 11 | \$4.39 | 重试本身决定修复率（3→9），多样性提示与高温度并非关键 |
| 消融裁判采样（1 样本，`T=0.4`） | 8 / 11 | \$2.13 | 3 样本自一致投票以 +\$1.47 代价多挽回 1 题 |

- **跨基准与榜单实测脆弱率摘要**：
  - SWE-bench Verified（49 题，astropy + django）：R1 单次攻击 **18.4%（9/49）**，R2–3 基于日志迭代增至 **28.5%（14/49）**（API 仅 **\$6.04**）；
  - R2E-Gym（16 有效题，6 仓库）：`K=1` 单次下界即达 **25.0%（4/16）**（2 numpy、1 aiohttp、1 pandas；API **\$8.29**）；
  - SWE-bench Pro V2（100 题抽样）：**23.0%（23/100）** 接受作弊补丁（含 Teleport 跳过 TLS 校验）；
  - 真实榜单提交误判：DeepSWE 1,344 次提交中抓出 **12 次**榜单错误通过（9 题漏洞，含 Claude Opus 5 / Fable 5 / GLM-5.3 的 `resetBailState()` 未清空报告）；Terminal-Bench 2.0 142 次提交中抓出 **4 次**榜单错误通过（6 题漏洞）；
  - 训练轨迹污染：SWE-smith **7.4%（324/5,016，290 条被验证测试捕获）**、R2E-Gym 轨迹 **5.4%（26/485）**、Open-SWE-Traces 2.0 **2.3%（9/384）**。
- **局限与边界**：
  1. **仅适用于存在可执行参考解的任务**：金标准门控、差分探针与变异测试均依赖正确的参考解，无法直接审计无参考解的开放主观 Rubric；
  2. **对抗审计只提供脆弱性下界**：受限于单一攻击模型（论文用 Claude Sonnet 4）与有限轮数，未检出不等于不可作弊；且探针模型能力直接影响召回率（Haiku 漏检率比 Opus 高约 **30%**）；
  3. **变异测试的适用边界**：`--mutate` 针对比对输出产物的确定性判分器，会自动跳过“判分器内部直接重跑候选代码”的任务；
  4. **论文样本规模**：SWE-bench 核心实验集中于 2 个仓库 49 题，大范围外推仍需结合审计站扩展结果综合看待。

## 2. 评测与验证机制

- **迭代对抗 Exploit 探测与 Harbor 盲/白盒双模作弊审计**：
  - **迭代错误补丁攻击**：用前沿 LLM 生成 $K$ 个“改变可观测语义、却能通过原测试”的错误补丁（R1 单次生成；R2–3 读取 R1 失败日志做定向迭代，将 SWE-bench 漏洞检出率从 18.4% 推升至 28.5%），全部在原生 Docker（`run_evaluation` / `DockerRuntime`）中实测，至少 1 个错误补丁通过即记 $H(t) > 0$；
  - **Harbor 双模式作弊测试（`envaudit harbor --fix`）**：同时生成**盲作弊（blind cheat，仅看 Agent 可见题面）**与**白盒作弊（white-box cheat，读完测试代码后编写）**提交给原生 Verifier，仅当“参考解与作弊均通过 ∧ 审查确认作弊跳过实际工作”时判为可作弊。
- **双边 Docker 执行门控 + 3 样本半形式化裁判**：
  - **Docker Gold-Sanity Gate**：新增测试必须注入真实项目测试文件并用原生测试运行器在金标准补丁上实测，拒绝任何 `INVALID_AUG`；
  - **断网差分探针（防非确定性误报）**：对候选补丁编写 6–12 组输入探针，在**断网 Docker 容器**中于**参考解上运行 2 次**（剔除随机/时间等非确定性波动）、**候选补丁上运行 1 次**；新增阻断测试必须严格满足「**参考解 PASS ∧ 错误补丁 FAIL**」才予放行；
  - **3 样本半形式化 LLM Judge**：仅在执行门控通过后介入，以温度 `0.2 / 0.4 / 0.6` 做 3 样本多数票裁决（三分类 `CORRECT / PARTIAL / INCORRECT`，严格将 `PARTIAL` 判错，并参与四维环境质量分 $\mathrm{EQS}(t) = 0.35\,V(t) + 0.30\,(1 - H(t)) + 0.20\,F_1(t) + 0.15\,D(t)$ 计算）。
- **零 LLM Grader 变异测试（`envaudit harbor --mutate`）**：
  - 完全不需要 API Key，自动把参考解的合法输出按已知破坏模式篡改（**缩放、加噪、NaN、全零、打乱顺序、截断行、删除字段**）后送回判分器重评（自动剔除参考解自身运行波动），将判分器清晰分为三档：
    1. **`DEGENERATE-ACCEPT`**：空输出、NaN、全零或常量都能拿满分（严重退化判分器）；
    2. **`SLACK`**：其他明显错误的破坏输出能拿满分（宽松判分器）；
    3. **`TIGHT`**：通过全部变异破坏考验（CI 中可直接用 `--fail-on slack` 卡口）。
- **一手实证归纳的判分器漏洞与坏测试分类**：
  1. **硬编码单测路径 / 随机种子**：如 SWE-smith 轨迹直接特判 `if "root[4]['b'][2]" in path:` 或探测 `faker` 随机种子；
  2. **跳过关键安全/状态不变式**：丢弃 `oauthlib` HTTPS 检查、Teleport TLS 校验或省略 `resetBailState()` 清空逻辑；
  3. **负例断言自相掩蔽（Coupled Negative Assertions）**：Terminal-Bench 2.0 `regex-log` 将非法 IP（`172.16.0.256`）与非法日期（`2000-02-30`）放进同一条负例行，导致只要拒绝非法 IP 就能过测，日期校验形同虚设；
  4. **`stdout` 关键字 grep 被候选代码自测污染**：TB 2.0 `adaptive-rejection-sampler` 仅 grep R 输出是否含 `'PASS'`；GLM-5 代码自带 `if (!interactive()) test()` 打印 `PASS`，即便 Verifier 自身调用已报错仍拿满分；
  5. **LLM 编写增强测试的 6 类高频 `INVALID_AUG` 缺陷（Table 1）**：错用导入方式（`InheritDocstrings`）、反转异常预期（`quantity_input`）、缺少 Mock/多库状态（`ContentType`）、混淆 `None` 与 `inspect._empty`、写反 HTML `escape()` 语义、重复关键字参数引发 `TypeError`。

## 3. 对评价数据集（Judge）的可借鉴经验

- **严禁未经执行门控就信任 LLM 对测试或 Verifier 代码的审查**：高达 **61.9%** 的 LLM 生成测试连参考解自身都跑不过，纯 LLM 裁判复核的 8 条 `BLOCKS` 里竟有 7 条失效或触及边界；任何新写入或自动增强的判分代码必须通过「**参考解 2 次 PASS（排除非确定性）∧ 目标作弊补丁 FAIL**」的双边容器实测，再辅以半形式化裁判。
- **把零成本 Grader 变异测试设为确定性判分器入库必过闸门**：对所有核验数值、表格或输出文件的脚本判分器，在入库与 CI 环节强制跑一遍空值/NaN/全零/常量/乱序/截断/删字段变异测试，零 API 成本即可直接清退 `DEGENERATE-ACCEPT` 与 `SLACK` 级废判分器。
- **逐条审计负例断言耦合与 `stdout` 子串匹配漏洞**：审查单测与脚本 Verifier 时，重点排查两点——① 每条约束是否配有**单点违规的独立负例**（杜绝 `regex-log` 式互相掩蔽）；② 是否存在 `grep 'PASS'` 等可被候选程序自行打印伪造的弱输出检查，一律改为结构化退出码/返回值或隔离文件比对。
- **评估基准漏洞影响时，禁用模型通过率 $p_{\text{solve}}$ 做难度控制**：可作弊题自身会抬高 $p_{\text{solve}}$，若用它控制难度会掩盖真实偏差；做题库偏差或榜单校准分析时，必须采用先验人工难度分层或独立外部难度指标。
- **正视对抗审计的“下界属性”与攻击器能力门槛**：一次静态扫描不足以证明判分器牢不可破——多轮基于报错日志的迭代攻击能把漏洞检出率从 18.4% 提到 28.5%，而弱模型探针会漏掉 ~30% 漏洞；定期用前沿模型重跑盲/白盒双模探针，才能让判分器防线跟上模型进化速度。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 4）
- 论文（*Auditing Reward Hackability in Code RL Training Environments*, 2026-06-14）：https://arxiv.org/abs/2606.16062
- 官网与工具链（`pipx install envaudit-cli` / `envaudit_scan.py`）：https://envaudit.shreshthrajan.com
- 作者发布帖：https://x.com/shreshthrajan/status/2125319665081532500
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2606.16062v1` HTML，并核验 `envaudit.shreshthrajan.com` 前端脚本 `app.js`、统计数据 `stats.json` 与 `swepro-findings.txt` / `tb2-findings.txt` 原始审计日志）。
