---
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors: Google DeepMind (Luciano Martins, Frank Li)
tags:
- Sandbox & Runtime
category: 19-auto-benchmark
one_liner: Engineered evaluation runtime for multi-suite and long-horizon agents featuring progress-heartbeat relays and leak-free credential sandboxes.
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

## 2. Task, Environment & Data Construction

- **`EndpointRelay` Anti-Distortion Proxy Layer (`docs/relay.md`)**: Placed uniformly in front of 15+ agentic suites that cannot talk directly to `/v1` (including SWE-bench, Terminal-Bench, SkillsBench, TAU-2/3, ToolBench, and GAIA2), eliminating five silent sources of evaluation corruption:
  1. **Progress-Driven Liveness Over Blind Hard Timeouts**: Monitors streaming `data:` frames (filtering out vLLM `: keep-alive` empty comments) or, after 300 s of idle time, takes two vLLM `/metrics` readings 30 s apart—combining `generation/prompt/iteration/prefix_cache` counters with **`vllm:kv_cache_usage_perc` to cover ultra-long prefills where token counters stall** (empirically, a 254K-token prefill holds token counts flat for 12.5 s while KV-cache usage updates every 0.5 s). Truly wedged servers trip cleanly to `stalled_no_tokens` (classified as an endpoint fault) in ~330 s, while slow but healthy long generations run safely to completion.
  2. **Removing Hidden Client Timeout Ceilings**: The 2026-10-10 smoke run revealed that `litellm 1.87` inside SWE-agent enforced a hidden 600 s client timeout with 3 retries, silently dropping at least 12 valid >600 s decoding turns. `gBench` uniformly raises client timeouts to match the relay and records a `client_close_ages` histogram that automatically flags suspected hidden timeouts (600 s / 1800 s / 3660 s ±10 s).
  3. **Request-Shape Auditing (`shape_check`)**: Without blocking traffic, audits every outbound request's `temperature`, `enable_thinking`, and `max_tokens` against the experiment contract and logs violations. Having empirically demonstrated byte-level discrepancies between reassembled streaming and non-streaming responses on vLLM 0.26.1rc1 (trailing newlines before tool calls and `finish_reason` under `tool_choice=required`), the relay defaults to raw byte passthrough rather than rewriting streams.
  4. **Single-Turn Follow-Up Smoke Mode (`smoke_replies=N`)**: To verify environment wiring without multi-hour episodes, the relay forwards the first $N$ model replies in each conversation, intercepts the next request with `GBENCH_SMOKE_STOP`, and verifies that the message list actually grew (`follow_up_arrived`)—confirming the agent parsed the model output, executed an action, and fed an observation back.
- **Defense-in-Depth Secret Isolation & Least-Privilege Containerization (`quality`, `mcp_atlas`, `mcp_bench`)**:
  - The `gbench-quality` container runs with no external network, blocked cloud metadata endpoints, read-only code mounts, non-root user, and dropped Linux capabilities, talking only through a Unix-socket forwarder to the host relay—**all `GEMINI_API_KEY` credentials remain strictly on the host relay and never enter the model's execution container**.
  - In `mcp_atlas` (35/36 local MCP servers) and `mcp_bench` (28 live MCP servers, gated on 28/28 connectivity checks before launch), external API credentials reside in separate shell-less, code-less Credentialed-Servers containers completely isolated from containers where the model executes shell or code tools.
- **Deterministic Concurrency Locking & Shard Merging**: Each run writes to a dedicated timestamped directory protected by an exclusive `.gbench-run.lock` file to prevent cluster write corruption, supports `--shard` multi-node partitioning and `--merge` aggregation (hard-exiting with code 2 on incomplete shards), and enables safe `--skip-existing` resumption validated by `run_shape` equality.

## 3. Takeaways for Benchmark Construction (Builder)

- **Defense-in-Depth Credential Isolation (Unix-Socket Relay + Tool-Free Credential Containers)**: Whenever synthesized tasks rely on external API keys or judge credentials, never inject them as environment variables into model-accessible containers. Route calls from an offline, unprivileged execution container through a Unix socket or dedicated shell-less service container to a host-side credentialed relay, structurally eliminating credential exfiltration.
- **Fast End-to-End Liveness Probing via `smoke_replies=N`**: After batch-generating new environments or tasks—and before committing to expensive full rollouts—use a relay that allows just the first model turn and checks `follow_up_arrived` on turn two. This smoke-tests environment boot, tool-call parsing, action execution, and observation return across an entire suite in minutes.
- **Progress-Driven Timeout Detection**: For long-context, heavy-compilation, or heavy-rendering sandbox tasks, replace blunt fixed timeouts (which kill slow valid runs) with liveness checks driven by real engine throughput, memory, or KV-cache progress signals.

### Extended Implications for Closed Loops & Evolution

- **Pin Versions to Prevent Silent Drift**: `gBench` underscores that tracking floating `main` branches or silently updating default graders destroys historical comparability. Every environment, dependency, or grading-logic change should be versioned explicitly and guarded by unit tests locking run-shaping environment variables and function fingerprints so batches generated over time remain reproducible and directly comparable.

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
