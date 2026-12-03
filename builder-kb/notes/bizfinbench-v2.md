---
title: "BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation"
short_name: BizFinBench.v2
year: 2026
authors: HiThink Research & Shanghai University of Finance and Economics
tags:
  - Real-Trajectory Mining
  - Ground Truth & Reference Solutions
  - Sandbox & Runtime
category: 01-finance-benchmark
one_liner: "Bilingual US/China stock benchmark mined from real user queries, spanning 8 offline QA tasks and 2 online market-decision tasks."
links:
  paper: https://arxiv.org/abs/2601.06401
  code: https://github.com/HiThink-Research/BizFinBench.v2
  blog: https://hithink-research.github.io/BizFinBench.v2/
  dataset: https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2
---

# BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation

**English** | [中文](./bizfinbench-v2.zh.md)

> **Overview**: Accepted at ICML 2026. Addressing two persistent shortcomings of existing financial benchmarks—detachment from real production workflows and exclusive reliance on static offline Q&A—BizFinBench.v2 builds a dual-track benchmark of **28,860 tasks** across 4 scenarios (8 offline + 2 online tasks) mined from real user queries on China and US equity platforms. Offline tasks and stock price prediction use **strictly rule-based deterministic grading (no Judge Model)**, while portfolio asset allocation runs in a real-time simulated trading environment modeling dynamic slippage, bid-ask spreads, and transaction fees. Key findings: the strongest zero-shot model (`GPT-5`) reaches only 61.5% (well below the 84.8% financial-expert practical threshold); domain-fine-tuned financial LLMs trail general-purpose models of the same size; and Chain-of-Thought (CoT) prompting broadly degrades performance in realistic long-context workflows (e.g., `Claude-Sonnet-4` drops from 39.5% to 13.7%).

## 1. Overview

Existing financial benchmarks (such as FinEval, CFLUE, FinQA, FinBen, and FinanceReasoning) suffer from two distortions: (1) reliance on manually rewritten or synthetic questions that lack the noise perturbations, long contexts, and intricate logic of real financial workflows; and (2) purely static offline Q&A that cannot evaluate live market decision-making or online risk control.

BizFinBench.v2 introduces a **dual-track evaluation framework combining "Core Business Capability (Offline)" and "Online Performance (Live Market)"** across real users in China's A-share and US equity markets (retail novices, short-term traders, high-net-worth investors, and banking/brokerage institutions), clustering high-frequency queries into **4 major business scenarios and 10 tasks**:

| Business Scenario | Task Name | Abbr. | Mode | Tasks | Avg. Input Tokens | Market / Task Characteristics |
| :--- | :--- | :---: | :---: | ---: | ---: | :--- |
| **Business Information Provenance (BIP)** | Anomaly Information Tracing | AIT | Offline | 3,963 | 8,679 | Trace root causes of stock-price anomalies from heterogeneous multi-source news (forward/inverse retrieval) |
| | Financial Multi-turn Perception | FMP | Offline | 4,497 | 10,361 | Historical memory tracking and semantic alignment across multi-turn dialogues |
| | Financial Data Description | FDD | Offline | 3,803 | 3,577 | Verify factual accuracy and detect erroneous items between textual summaries and raw data tables |
| **Financial Logic Reasoning (FLR)** | Financial Quantitative Computation | FQC | Offline | 2,000 | 1,984 | High-precision multi-step calculation with distractor formulas/numbers (including unanswerable cases) |
| | Event Logic Reasoning | ELR | Offline | 3,944 | 437 | Temporal and causal ordering across 4–8 macro/micro financial events |
| | Counterfactual Inference | CI | Offline | 604 | 2,267 | Expert-level logical deduction and calculation under policy/industry counterfactual premises |
| **Stakeholder Feature Perception (SFP)** | User Sentiment Analysis | SA | Offline | 4,000 | 3,326 | Quantify user sentiment scores from user profiles, holdings, trade history, and broad market news |
| | Financial Report Analysis | FRA | Offline | 2,000 | 19,681 | Compare 2–5 full financial reports (technicals, fundamentals, news) for industry ranking (Chinese market only) |
| **Real-time Market Discernment (RMD)** | Stock Price Prediction | SPP | Online (cutoff eval) | 4,049 | 5,510 | Predict same-day closing prices for 100 active China/US stocks (2025.11.05–12.24) using prior 1-month multimodal data |
| | Portfolio Asset Allocation | PAA | Online simulated trading | Unlimited (by cadence) | — | Hourly trading-day decisions from 2025.11.19–2026.03.30 with \$10,000 initial capital |

### Key Empirical Findings & Limitations

- **Zero-Shot Evaluation of 21 Models (Table 2; 6 Closed-Source + 11 Open-Source General + 4 Financial-Domain Models)**:
  - **Closed models lead but remain far from production readiness**: `GPT-5` ranks first at only **61.5%**, followed by `Gemini-3` (**61.3%**) and `Doubao-Seed-1.6` (**59.4%**) — all trailing the **84.8%** financial-expert baseline by over 23 percentage points. The top open-source general model is `Qwen3-235B-A22B-Thinking-2507` (**53.3%**), followed by `DeepSeek-R1` (**41.5%**) and `Qwen3-32B` (**41.3%**).
  - **Domain-specific financial models are overtaken by general-purpose models**: The strongest financial model, `Dianjin-R1 (32B)`, reaches only **35.7%**, trailing the identically sized `Qwen3-32B` by 5.6 percentage points (`FinX1-70B` 27.9%, `Fino1-14B` 21.8%, `Fin-R1-7B` 11.5%). The root cause is overfitting to static open-source financial benchmarks and narrow customer-service QA rather than generalizing to volatile, long-context production data.
  - **Hardest bottleneck tasks**: SA (highest model `DeepSeek-R1` at 23.9% vs. experts at 57.9%) and SPP (highest `Qwen3-235B` at 36.9% vs. experts at 32.3%) remain severely challenging.
- **CoT Causes Widespread Degradation (Table 3)**: Most models suffer sharp drops under CoT prompting (`GPT-5` 61.5%→54.6%, `Gemini-3` 61.3%→56.5%, `Claude-Sonnet-4` 39.5%→13.7%), with `DeepSeek-R1` standing out as an exception jumping from 41.5%→50.4%. Auditing 500 error cases per model, domain experts categorize **5 production failure modes**: Financial Semantic Deviation (FSD), Long-Horizon Business Logic Breakdown, Multi-Dimensional Integrative Analysis Deviation (MIAD), High-Precision Computation Distortion (HCD), and Financial Temporal Logic Disorder. Lengthening reasoning chains via CoT shifts the dominant error profile from MIAD/HCD toward FSD and content fabrication.
- **Online PAA Simulated Trading (Table 4; 2025.11.19–2026.03.30)**: `DeepSeek-R1` achieves **+47.34%** total return (PF 1.80, SR 1.25), yet suffers a **-53%** maximum drawdown, exposing an imbalance between return chasing and risk control. The other 5 commercial models (`Claude-Sonnet-4` -2.11%, `Qwen3-Max` -3.79%, `Gemini-3` -6.61%, `Grok-4` -10.15%, `GPT-5` -13.80%) all underperform SPY and all 6 classical quantitative baselines (e.g., `M_Top5` +101.71%, `EW_quarter` +32.98% with -9.20% MD). *(Note: the `13.46% / -8% MD` figure for DeepSeek-R1 in an earlier GitHub README press note comes from the shorter v1 window; the longer-horizon arXiv v2 Table 4 values are authoritative.)*
- **Limitations & Boundaries**:
  1. **Broad business coverage ≠ end-to-end multi-step workflows**: Apart from PAA, the 8 offline tasks remain single-step Q&A or single-turn structured outputs and do not evaluate cross-tool invocation or multi-file deliverable authoring.
  2. **Private offline QA rubrics**: Citing financial privacy and compliance constraints, the authors withhold the detailed rubrics and quantitative thresholds of the three-stage offline review, open-sourcing only online configurations and prompts.
  3. **Format fragility in rule-based extraction**: Some models (such as `Grok-4` in Appendix D.1) compute the right numerical answer yet receive zero credit for output-formatting violations. The dataset uses a CC BY-NC 4.0 (non-commercial research) license, and FRA covers only the Chinese market.

## 2. Task, Environment & Data Construction

- **Three-Stage Real-Platform Quality Funnel (Offline Tasks)**:
  1. **Multi-dimensional clustering and PII redaction**: Cluster massive real user queries from China and US financial platforms, automatically scrub PII and sensitive corporate data, and apply initial financial compliance filtering.
  2. **Item-by-item filtering by frontline practitioners**: 10 frontline practitioners (5+ years of experience) remove invalid Q&As, duplicates, and malformed entries while **deliberately preserving realistic production noise** (typos, flawed inputs, and irrelevant distractor context).
  3. **Three-group cross-validation by senior experts**: 6 senior financial research experts (10+ years of experience) split into three groups to cross-verify ground-truth correctness and business consistency.
- **Controllable Difficulty Ladders and Negative Task Designs**:
  - **Forward / inverse mirror pairs**: AIT, FMP, and FDD each pair "locate relevant/correct items" with "identify erroneous/irrelevant items."
  - **Distractor and unanswerable injection**: FQC mixes irrelevant formulas and unrelated financial-statement numbers into context and designates a subset of tasks as **unanswerable**, forcing models to check condition completeness rather than blindly plugging numbers into templates.
  - **Combinatorial scale ladders**: ELR scales difficulty across 4/5/6/7/8 events, while FRA scales across 2/3/4/5 full financial reports (averaging 19,681 input tokens).
- **High-Fidelity Online Trading Simulation Environment (PAA)**:
  - Connects to live market feeds and structured system prompts requiring an hourly "buy / sell / hold" decision loop on every trading day.
  - Explicitly models market microstructure frictions in the matching engine (Appendix E): Volatility, Liquidity, dynamic Bid-Ask Spread, Dynamic Slippage, Fill Rate, buy/sell execution prices, and Transaction Fees—preventing the inflated returns typical of frictionless zero-cost backtesting sandboxes.

## 3. Takeaways for Benchmark Construction (Builder)

- **Demand Clustering + Dual-Track Modeling**: For finance and real-time decision domains, pair "offline verification of core business competencies" with "online live-market execution," and parameterize difficulty ladders via entity counts (e.g., 4–8 events or 2–5 full reports).
- **Distractor and Unanswerable Task Authoring**: Deliberately inject **irrelevant formulas, noisy data, and unanswerable items** into quantitative and provenance tasks to stop models from scoring via blind template matching or guesswork, sharpening discrimination.
- **Microstructure Friction Simulation**: Whenever constructing trading or economic-decision environments, bake in bid-ask spreads, dynamic slippage, fill rates, and transaction fees so frictionless toy sandboxes do not distort strategy rankings.

### Implications for Closed-Loop Evolution

- **Unbounded Online Evaluation as an Anti-Contamination Paradigm**: Anchoring evaluation to advancing live time windows (such as SPP cutoff dates and rolling PAA live paper trading) yields a theoretically unbounded stream of fresh test instances—offering AutoBench a natural temporal ratchet against static benchmark overfitting and data contamination.

## 4. Primary Sources & Provenance

- Collection Provenance: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 1)
- Paper (ICML 2026 / arXiv v2): https://arxiv.org/abs/2601.06401
- Code & Rule-Based Evaluation Scripts: https://github.com/HiThink-Research/BizFinBench.v2
- Project Page: https://hithink-research.github.io/BizFinBench.v2/
- Hugging Face Dataset: https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2
