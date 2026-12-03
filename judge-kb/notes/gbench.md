---
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors: Google DeepMind (Luciano Martins, Frank Li)
tags:
- Statistical Robustness & Anti-Drift
- Anti-Cheating & Isolation
category: 19-auto-benchmark
one_liner: DeepMind's unified evaluation harness securing leaderboard trustworthiness via dual-hash anti-drift, hard-error separation, and chat-template twin probes.
links:
  code: https://github.com/google-deepmind/gbench
---

# gBench: Performance and Capability Benchmarks for Open Models

**English** | [中文](./gbench.zh.md)

> **Overview**: Released under Apache-2.0 by Google DeepMind (launched October 2026 and actively evolving), `gBench` is an end-to-end capability evaluation and serving-stress harness for open-weight LLMs and VLMs. Behind a single OpenAI-compatible `/v1` interface, it unifies four pillars: **86 canonical academic and agentic benchmarks (plus 2 heavy containerized suites invoked explicitly)**, a **16-case deterministic Golden Set smoke suite (including chat-template diagnostic twins)**, a **60-scenario GemmaClaw multi-turn agent quality suite**, and an **open-loop serving stress sweep with P99 SLO certification**. Its defining engineering contribution is systematically eliminating hidden evaluation distortion and comparability drift through a `(subject_id, scaffold_id)` dual-hash contract, honest hard errors (never emitting silent zeros), leak-free credential-isolation relays, and `EndpointRelay`—which tracks real throughput progress rather than blind fixed timeouts.

## 1. Overview

- **Core Pain Points (`docs/GOSPEL.md`)**: Before shipping an open-weight model, teams must answer both "how fast does it serve?" and "how accurately does it reason and call tools under that exact serving setup?" Existing tooling is fractured: performance load generators and capability scripts live apart, evaluation code tightly couples to a single inference engine, hardware tiers and load shapes vary silently across machines, and small drifts in prompts, chat templates, sampling settings, or hidden client timeouts quietly corrupt scores.
- **Unified `/v1` Architecture & Four Capability + Performance Pillars**:
  - Connects uniformly to any OpenAI-compatible `/v1` endpoint (automatically launching, monitoring, and tearing down local vLLM, or targeting Ollama / vLLM / Cloud Run via `--remote-endpoint`). It reads Hugging Face `config.json` automatically to infer parameter count, MoE topology, and vision/audio tokens, enforcing recommended GPU tiers (≤20B: 1 GPU; ≤80B: 2 GPUs; >80B: 8 GPUs—refusing to run if the model does not fit) and model-size-scaled startup timeouts.
  - **Tier 1 — Academic & Domain Evals (`--evals`)**: `--evals all` covers **86 canonical Python suites** aligned with upstream benchmarks across 6 capability pillars (general knowledge & scientific reasoning, math & proofs, coding & algorithms, long context & retrieval, tool calling & agentic workflows, multimodal vision & grounding—including SWE-bench Verified/Live/Pro/Multilingual, Terminal-Bench 2.1, SkillsBench, TAU-2/3, BFCL v4, MCP-Atlas, MCP-Bench, MobileGym/++, DeepSearchQA, GDPval, and WildClawBench). Two additional heavyweight suites (`ui_control_osworld`, requiring nested `/dev/kvm` virtualization, and `swe_lancer`, which modifies host `DOCKER-USER` iptables and pulls ~1.3 TB of images) run only when explicitly requested. Also supports dynamic `--eval-plugins-dir` plugins and zero-code `--eval-custom-jsonl` datasets.
  - **Tier 2 — Golden Set Deterministic Smoke Checks (`--golden-only`)**: 16 deterministic checks covering coding, math, tool use, JSON, safety, vision, audio, and chat templates to verify deployment health (unavailable modalities are automatically marked `not_applicable` and excluded from the denominator).
  - **Tier 3 — Agentic Quality Suite (`--quality-only`)**: Pins GemmaClaw / OpenClaw to specific commits (e.g., `d8bc6989` / `gemmaclaw-v2026.8.3`, comprising **60 scenarios** spanning multi-turn tool calling, session memory, and plugin routing) executed inside an isolated `gbench-quality` Docker image.
  - **Serving Performance & Stress Sweep (`--stress-test`)**: Measures TTFT, TPOT, ITL, throughput, and coefficient-of-variation repeatability (default `--max-cv-percent 5.0`). Open-loop stress testing doubles Poisson arrival rates until failure to bracket `[pass, fail]`, then certifies maximum sustainable QPS with a P99 SLO certification queue (≥1,099 requests, ~1,400 actually dispatched, ±9% precision; default SLO: 5000 ms TTFT, 200 ms ITL, ≥90% on-time completion, <2% errors, and non-growing queue).

### Key Findings & Limitations

- **Note**: `gBench` is an engineering evaluation and load-testing platform rather than a static leaderboard paper; instead of headline model rankings, it validates its anti-distortion defenses through empirical engineering runs:
  - **2026-10-10 Full 84-Suite `--eval-limit 5` Smoke Run**: Directly uncovered `litellm 1.87`'s hidden 600 s client timeout silently truncating 12+ valid long-decode turns and a 3600 s non-streaming socket cap cutting off long-context replies, motivating the five safeguards built into `EndpointRelay`.
  - **2026-10-11 vLLM 0.26.1rc1 Empirical Validation (`gemma-4-26B-A4B-it`, DP=2, T=0)**: (1) Confirmed that token counters stay frozen for 7.3 s and 12.5 s during 182K- and 254K-token prefills; adding `vllm:kv_cache_usage_perc` eliminated false `stalled_no_tokens` trips (flipping 0/2 failures to 2/2 passes); (2) Across 13 paired control requests, identified 2 non-trivial semantic output divergences introduced by reassembling streamed responses into non-streaming payloads.
  - **Ecosystem Reuse**: Beyond gating Google DeepMind's own open-model releases such as Gemma 4, canonical specification docs like `docs/evals/deepsearch_qa.md` have been adopted by the community as official scoring references.
- **Limitations & Scope**:
  1. **Chat-template twin isolation rests on structural argumentation rather than fault-injection benchmarks**: The documentation candidly notes that no quantitative false-positive/false-negative study has been run by deliberately injecting broken templates on live weights, and the twin checks flag *that* a template is broken rather than *which line* is buggy.
  2. **Selected agentic suites substitute Gemini for upstream closed services**: Search in `bfcl` and `mcp_atlas`, retrieval embeddings in `tau3`, and helper models in `quality` route through the Gemini API (faithfully tagged `leaderboard_comparable = false`, though matching upstream leaderboards still requires the original services).
  3. **Remote endpoints are opaque to `serving_environment` hashing**: When evaluating external services via `--remote-endpoint`, `gBench` can only hash the endpoint URL and cannot pin server-side quantization, engine versions, or soft token budgets; likewise, `subject_id` hashes the model name and format rather than resolving underlying weight SHAs.

## 2. Evaluation & Verification Mechanisms

- **Eleven-Field `(subject_id, scaffold_id)` Anti-Drift Contract (`docs/scaffold-versioning.md`)**:
  - Splits experimental configuration into a **Subject axis** (2 fields: `model_checkpoint`, `quantization`) and a **Scaffold axis** (9 fields: `prompt_version`, `schema_version`, `scoring_version`, `tool_permissions`, `attempts`, `decode`, `dataset_snapshot`, `serving_environment`, `load_shape`), hashing them separately into `subject_id` and `scaffold_id`.
  - **Strict comparability rule**: Only runs holding `scaffold_id` constant while varying `subject_id` constitute valid apples-to-apples model comparisons; changing both simultaneously marks the runs structurally incomparable.
  - **Honest coverage disclosure & anti-omission unit tests**: An `unpinned` field is derived automatically from `covers` so coverage can never be overstated. Every `GBENCH_*` environment variable read anywhere in code or containers must be registered explicitly in either `RUN_SHAPING_*` (folded into `scaffold_id` and `--skip-existing` cache checks) or `NON_RUN_SHAPING_ENV` (with documented justification)—otherwise unit tests fail outright.
  - **Version pinning & manual promotion**: `canonical_sync.py` tracks upstream alignment dates, pinned commits/package versions, dataset revisions, and SHA256 hashes for every academic suite; Golden Set pairs a manually bumped `SCORING_VERSION` (currently v5) with a `GOLDEN_SCORING_FP` fingerprint test that alerts on changes; GemmaClaw pins exact commit SHAs (forbidding floating `main` references and automated script bumps).
  - **Explicit comparability tagging (`leaderboard_comparable`)**: Any subset sampling, partial sharding, self-judging, substituted search/embedding service (e.g., replacing BFCL's SerpAPI or MCP-Atlas's 4 search tools with Gemini Google Search), or deviation from official decoding parameters automatically sets `leaderboard_comparable = false` and enumerates every deviation in `leaderboard_comparable_reason`.
- **Hard-Error over Silent-Zero Contract & Three-State Exit Codes**:
  - Whenever infrastructure is missing, containers are unavailable, API keys fail, or zero valid gradable scenarios remain, suites emit a hard `infra_required` error or record `null` pass rates (`withheld`)—**never silently returning 0 or substituting a proxy metric** (earlier text-proxy `cybergym` and unfinished `lmarena_web_agent` were removed accordingly).
  - Exit codes strictly separate fault attribution: `0` = all pillars passed; `1` = **model verdict failure** (at least one Golden Set check failed); `2` = **harness/infrastructure failure** (takes precedence over `1`, preventing infra crashes from being blamed on the model).
- **Two-Sided Presence Assertions & Chat-Template Diagnostic Twins (`docs/golden-set.md`)**:
  - All Golden Set string checks enforce **two-sided assertions** (requiring hits on `expected_outputs` while forbidding `expected_not_contains`, normalized across curly quotes `U+2018/2019`). Code tasks execute unit-test assertions in isolated `python_exec` namespaces; custom JSONL strictly validates `eval_type` (`contains` enforces full word boundaries so `4` cannot match `14`; `numeric` applies `1e-4` tolerance and parses thousands-separator commas).
  - **Chat-Template Sensitive Twin Pairs**: `template_tool_response` (replaying `tool_calls` and `tool` roles) and `template_multi_turn` (5 alternating turns) each pair with a single-turn plain-text `*_twin` control. If the template-sensitive case fails while its twin passes, the fault is isolated directly to server-side chat-template serialization rather than weak model weights. At runtime, `gBench` also extracts all special tokens and template delimiters directly from the model's tokenizer into `forbid_chat_template_tokens` and `template_literal_delimiters` to catch leaked template scaffolding (treating tokenizer load failure as a harness error rather than skipping the check). Offline template unit tests in `tools/template_checks/` (29 mandatory passes + 19 `xfail(strict=True)` cases for Gemma 4) provide pre-release gating without requiring GPUs.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Attach `(subject_id, scaffold_id)` Dual Hashes and Honest `leaderboard_comparable` Flags to Every Score**: Across both AutoBench calibration and production runs, every reported metric should carry hashes covering all live prompts, configs, graders, and run-shaping environment variables—blocking phantom gains from hidden hyperparameter or environment drift—while automatically flagging non-canonical runs with itemized reasons.
- **Enforce Hard-Error / Withheld Semantics and Three-State Exit Codes**: Infrastructure, sandbox, API, or judge failures must never silently degrade into 0 scores that poison model or item statistics; encode "infra failure (exit 2) overrides model failure (exit 1)" at the harness contract level.
- **Adopt Two-Sided Assertions, Diagnostic Twins, and Runtime Template-Leak Checks**: For deterministic regex/keyword graders, default to "must contain + must not contain + punctuation normalization." Before running expensive multi-turn or tool-use benchmarks, run an inexpensive "multi-turn/tool vs. single-turn plain-text twin" probe to rule out serving-layer chat-template bugs so deployment defects are not misattributed to weak models or unsolvable tasks.
- **Audit Hidden Client Timeouts and Streaming Divergences**: Whenever evaluating long-horizon or high-thinking-budget pipelines, audit underlying SDK layers (e.g., `litellm`, OpenAI clients) for hidden 600 s timeouts and stream-reassembly semantic shifts.

### Extended Implications for Closed Loops & Calibration

- **Pin Grader Versions to Prevent Silent Drift**: `gBench` demonstrates that tracking a moving `main` branch or silently updating default graders invalidates longitudinal comparisons. Every grading-logic upgrade should be an explicit, human-reviewed version bump guarded by unit tests over scoring-relevant environment variables and grader function fingerprints.

## 4. Primary Sources & Provenance

- Official repository: [google-deepmind/gbench](https://github.com/google-deepmind/gbench)
- Primary architecture documentation:
  - [`docs/GOSPEL.md`](https://github.com/google-deepmind/gbench/blob/main/docs/GOSPEL.md)
  - [`docs/scaffold-versioning.md`](https://github.com/google-deepmind/gbench/blob/main/docs/scaffold-versioning.md)
  - [`docs/golden-set.md`](https://github.com/google-deepmind/gbench/blob/main/docs/golden-set.md)
  - [`docs/relay.md`](https://github.com/google-deepmind/gbench/blob/main/docs/relay.md)
  - [`docs/eval-suites.md`](https://github.com/google-deepmind/gbench/blob/main/docs/eval-suites.md)
  - [`docs/results.md`](https://github.com/google-deepmind/gbench/blob/main/docs/results.md)
- Collection provenance:
  - [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
