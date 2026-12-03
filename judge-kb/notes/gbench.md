---
object_type: ReadingNote
kb_type: judge
id: jnote-gbench
source_id: src-gbench
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors_or_org: Google DeepMind (Luciano Martins, Frank Li)
source_type: framework
domains:
- general
- infra
- code
- cowork
- multimodal
- retrieval
raw_categories:
- 19-Auto-Benchmark-相关工作
relevance: 5
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: ''
  code: https://github.com/google-deepmind/gbench
  blog: ''
  dataset: ''
  social: ''
one_liner: Google DeepMind 开源的统一模型能力与服务性能评测基座，以 (subject_id, scaffold_id) 十一字段版本契约、双边断言与 Chat-Template 孪生探针、诚实硬报错机制和进度驱动 EndpointRelay 树立了防评测漂移的工业标杆。
status: active
ingested_at: '2026-12-03'
primary_dimension: rule-based-quality
judge_dimensions:
- rule-based-quality
- calibration
---

# gBench: Performance and Capability Benchmarks for Open Models

> **论文总览**：Google DeepMind 开源（Apache-2.0，2026-10 发布并持续演进）的开放权重 LLM/VLM 综合评测与服务压测基座，通过统一 OpenAI 兼容 `/v1` 接口整合四大支柱——**86 套规范学术/智能体评测（+2 个需显式点名的重型容器套件）**、**16 例确定性 Golden Set 冒烟集（含 Chat-Template 孪生诊断对）**、**60 场景 GemmaClaw 多轮 Agent 质量套件**以及**带 P99 SLO 认证的开环服务压力测试**。其最核心的方法论贡献在于彻底工程化解决“评测可比性与隐性失真”：提出 `(subject_id, scaffold_id)` 双哈希契约、诚实硬报错（绝不输出伪 0 分）、无密钥泄漏中继架构与基于真实吞吐进度而非硬超时的 `EndpointRelay`。

## 1. 论文 / 工作总览

- **核心痛点（`docs/GOSPEL.md`）**：开放权重模型上线前必须同时回答“服务有多快”和“在该服务配置下推理/调用有多准”，但业界现状存在三大割裂：性能工具与能力脚本彼此独立、评测代码紧耦合单一推理框架、缺乏固定硬件资源档位与请求形态导致跨机器数据不可比，更严重的是 Prompt、模板、采样参数或客户端隐式超时稍一漂移便会静默污染分数。
- **统一 `/v1` 架构与三层能力 + 性能支柱**：
  - 统一对接任意 OpenAI 兼容 `/v1` 端点（支持自动拉起/监控/关闭本地 vLLM，或 `--remote-endpoint` 接入 Ollama / vLLM / Cloud Run），自动读取 Hugging Face `config.json` 推算参数量、MoE 拓扑与视觉/音频 Token，并校验 GPU 推荐档位（≤20B 1 GPU / ≤80B 2 GPUs / >80B 8 GPUs，装不下直接拒绝执行）与随模型缩放的启动超时。
  - **Tier 1 — 学术与领域评测（`--evals`）**：`--evals all` 覆盖 **86 套**与上游对齐的规范 Python 套件，横跨 6 大能力支柱（通用知识与科学推理、数学与证明、编程与算法、长上下文与检索、工具调用与 Agent 工作流、多模态视觉与接地，含 SWE-bench Verified/Live/Pro/Multilingual、Terminal-Bench 2.1、SkillsBench、TAU-2/3、BFCL v4、MCP-Atlas、MCP-Bench、MobileGym/++、DeepSearchQA、GDPval、WildClawBench 等）；另注册 2 套重型套件（`ui_control_osworld` 需 `/dev/kvm` 嵌套虚拟化、`swe_lancer` 改宿主机 `DOCKER-USER` iptables 且拉取约 1.3 TB 镜像）仅在显式点名时运行；支持 `--eval-plugins-dir` 动态插件与 `--eval-custom-jsonl` 零代码数据集。
  - **Tier 2 — Golden Set 确定性能力冒烟（`--golden-only`）**：16 项涵盖代码、数学、工具、JSON、安全、视觉、音频与对话模板的确定性检查，专测部署健康度（不可用模态自动记 `not_applicable` 剔除分母）。
  - **Tier 3 — Agentic Quality 套件（`--quality-only`）**：锁定 GemmaClaw / OpenClaw 特定 Commit（如 `d8bc6989` / `gemmaclaw-v2026.8.3`，含 **60 个**多轮工具调用、会话记忆与插件路由场景）在隔离 Docker 镜像 `gbench-quality` 中运行。
  - **Serving Performance & Stress Sweep（`--stress-test`）**：测 TTFT / TPOT / ITL / 吞吐与变异系数重复性（默认 `--max-cv-percent 5.0`）；开环压测按 2 倍速率步进泊松负载至触发失败形成 `[pass, fail]` 区间，再用 P99 SLO 认证队列（≥1,099 请求、实发约 1,400 请求，精度 ±9%，默认 5000 ms TTFT / 200 ms ITL / ≥90% 按时完成 / <2% 错 / 队列不增长）认证最大可持续 QPS。

### 关键实验结论与局限

- **注**：`gBench` 定位为工程化评测与压测基座仓库而非模型榜单论文，仓库内不主打单一模型静态排名，而是通过实测工程案例验证其反失真机制的有效性：
  - **2026-10-10 全量 84 套件 `--eval-limit 5` 冒烟实证**：直接暴露 `litellm 1.87` 600 s 隐藏客户端超时截断 12+ 次合法长解码、3600 s 非流式 Socket 封顶长上下文回复等真实评测失真，并据此固化为 `EndpointRelay` 五大防线；
  - **2026-10-11 vLLM 0.26.1rc1（`gemma-4-26B-A4B-it`，DP=2，T=0）实证**：① 验证 182K/254K-token Prefill 期间 Token 计数器分别静止 7.3 s / 12.5 s，引入 `vllm:kv_cache_usage_perc` 后误报 `stalled_no_tokens` 从失败转为 2/2 成功；② 在 13 组对照请求中抓出流式转非流式重组存在 2 类不可忽视的输出语义偏差；
  - **跨套件复用生态**：除服务 Google DeepMind 自身 Gemma 4 等开放模型发布准备度评测外，其 `docs/evals/deepsearch_qa.md` 等规范文档已被社区作为官方评分参考。
- **局限与边界**：
  1. **Chat-Template 孪生隔离属结构性论证而非实证注入测试**：文档坦承尚未在真实权重上故意注入损坏模板做定量误报/漏报率测量，且该子集仅能告警“模板坏了”，不能指出模板哪一行出错；
  2. **部分 Agent 套件使用 Gemini 替代上游闭源服务**：如 `bfcl` / `mcp_atlas` 的搜索、`tau3` 的检索嵌入与 `quality` 的辅助模型改走 Gemini API（虽忠实标为 `leaderboard_comparable = false`，但若要对齐原榜仍需上游原服务）；
  3. **远程端点的 `serving_environment` 仅能哈希 URL 无法穿透黑盒**：当通过 `--remote-endpoint` 测外部服务时，无法锁定服务端真实的量化、引擎版本或软 Token 预算，存在不可见漂移风险；`subject_id` 亦不解析底层权重 SHA，仅哈希模型名与格式。

## 2. 评测与验证机制

- **`(subject_id, scaffold_id)` 十一字段防漂移契约（`docs/scaffold-versioning.md`）**：
  - 将实验条件拆分为 **Subject 轴**（2 字段：`model_checkpoint`, `quantization`）与 **Scaffold 轴**（9 字段：`prompt_version`, `schema_version`, `scoring_version`, `tool_permissions`, `attempts`, `decode`, `dataset_snapshot`, `serving_environment`, `load_shape`），分别哈希成 `subject_id` 与 `scaffold_id`。
  - **严格可比性法则**：仅当 `scaffold_id` 固定、移动 `subject_id` 时构成合法的同条件模型对比；两者同时变动则结构上宣告不可比。
  - **诚实覆盖披露与反遗漏单测**：`unpinned` 字段由 `covers` 自动派生，绝不虚报覆盖；任何代码/容器读取的 `GBENCH_*` 环境变量必须显式登记在 `RUN_SHAPING_*`（影响 `scaffold_id` 与 `--skip-existing` 复用校验）或 `NON_RUN_SHAPING_ENV`（说明不影响测量原因），否则单元测试直接失败！
  - **版本锚定与人工晋升**：`canonical_sync.py` 为每套学术评测记录上游对齐日期、锁定 Commit/包版本、数据集修订与 SHA256；Golden Set 用人工维护的 `SCORING_VERSION`（当前 v5）配合 `GOLDEN_SCORING_FP` 指纹单测提醒变更；GemmaClaw 强制锁死具体 Commit SHA（严禁绑 `main` 分支名且禁止脚本自动升级）。
  - **可比性显式标定（`leaderboard_comparable`）**：凡出现子集采样、部分分片、自裁判、替代搜索/嵌入服务（如用 Gemini Google Search 替代 BFCL 的 SerpAPI 或替代 MCP-Atlas 的 4 个搜索工具）或偏离官方采样参数，结果自动标 `leaderboard_comparable = false` 并在 `leaderboard_comparable_reason` 逐条列明原因。
- **诚实硬报错契约（Hard-Error over Silent-Zero）与三态退出码**：
  - 凡基建缺失、容器未备、API Key 失效或无有效可评场景，套件一律硬报错 `infra_required` 或将通过率记为 `null`（输出 `withheld`），**绝不静默返回 0 分或退化用伪替代分数糊弄**（已下架曾作为文本替代的 `cybergym` 与未建完的 `lmarena_web_agent`）。
  - 严格区分退出码：`0` = 全支柱完成；`1` = **模型裁决失败**（Golden Set 有未过用例）；`2` = **Harness/基建故障**（优先级高于 `1`，绝不把基建错误归咎于模型）。
- **双边存在断言 + Chat-Template 孪生诊断对（`docs/golden-set.md`）**：
  - 所有 Golden Set 字符串匹配采用**双边断言**（既要求命中 `expected_outputs`，又要求不含 `expected_not_contains`，且跨弯引号 `U+2018/2019` 归一化）；代码题采用独立命名空间 `python_exec` 跑单测断言；自定义 JSONL 强检 `eval_type`（`contains` 要求完整词边界防 `4` 匹配 `14`、`numeric` 容差 `1e-4` 且兼容千分位逗号）。
  - **Chat-Template 敏感孪生对**：`template_tool_response`（含 `tool_calls` 与 `tool` 回放）与 `template_multi_turn`（5 轮交替）各自配对单轮纯文本 `*_twin` 对照题——若敏感题败而孪生题过，即精准定位是服务端的 Chat Template 序列化故障而非模型权重弱！同时在运行时从该模型 Tokenizer 自动提取全部特殊 Token 与模板定界符写入 `forbid_chat_template_tokens` / `template_literal_delimiters`，实时捕获模板脚手架泄漏；若 Tokenizer 加载失败则判为 Harness 错而非跳过放行。另在 `tools/template_checks/` 提供离线模板单测（对 Gemma 4 含 29 项必过 + 19 项 `xfail(strict=True)`，无 GPU 即可在发版前卡点）。

## 3. 对评价数据集（Judge）的可借鉴经验

- **`(subject_id, scaffold_id)` 双哈希与 `leaderboard_comparable` 诚实标签（`calibration` / `rule-based-quality`）**：在 AutoBench 校准期与生产期，任何评测分必须伴随“所有运行期实际生效的配置/提示/判分器/环境变量哈希”——防止因隐藏超参或环境漂移制造假提升；且非严格协议运行自动打不可比标签并列举原因。
- **Hard-Error / Withheld 原则与三态退出码（`rule-based-quality`）**：基建、沙箱、API 或裁判故障绝不可静默记作 0 分污染模型/题目得分，必须在系统契约层面强制“基建错（exit 2）优先级高于模型错（exit 1）”。
- **双边存在断言 + 孪生对照探针 + 运行时模板泄漏自检（`rule-based-quality`）**：面向任何确定性正则/关键词判分规则，强推“正例必含 + 禁词必无 + 标点归一化”双边写法；在多轮/工具类基准开跑前，先跑一套极低成本的“多轮/工具 vs 单轮纯文本孪生对”排除推理服务端模板故障，避免把部署 Bug 误判成模型能力差或题目不可解。
- **防隐式客户端超时与流式偏差审计（`rule-based-quality`）**：Judge 评估任何长程/高思考预算评测流水线时，必须审计底层 SDK（litellm / OpenAI client）是否存在 600 s 等隐藏超时截断以及流式重组偏差。

### 对闭环与校准的延伸启示

- **用“不可自动漂移的锚定纪律”护航棘轮（Ratchet）**：`gBench` 强调“自动追踪最新 `main` 或自动更新默认判分器会悄悄毁掉一切历史对比——晋升版本必须是一次人工可见的显式决定”，同时用单测锁定未分类环境变量与判分函数指纹。这与 AutoBench “校准期收敛后**冻结 `Judge KB`**、每次演化写 `log.md` 留痕并跑 `lint_kb.py`”的治理哲学高度共振，应直接吸收为 Auto-Research 实验复现与防静默漂移的铁律。

## 4. 原始资料与溯源

- 官方仓库：[google-deepmind/gbench](https://github.com/google-deepmind/gbench)
- 核心一手架构文档：
  - [`docs/GOSPEL.md`](https://github.com/google-deepmind/gbench/blob/main/docs/GOSPEL.md)
  - [`docs/scaffold-versioning.md`](https://github.com/google-deepmind/gbench/blob/main/docs/scaffold-versioning.md)
  - [`docs/golden-set.md`](https://github.com/google-deepmind/gbench/blob/main/docs/golden-set.md)
  - [`docs/relay.md`](https://github.com/google-deepmind/gbench/blob/main/docs/relay.md)
  - [`docs/eval-suites.md`](https://github.com/google-deepmind/gbench/blob/main/docs/eval-suites.md)
  - [`docs/results.md`](https://github.com/google-deepmind/gbench/blob/main/docs/results.md)
- 原始收集表溯源：
  - [`Material-Collection/19-Auto-Benchmark-相关工作.md`](../../Material-Collection/19-Auto-Benchmark-相关工作.md)
