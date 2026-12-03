---
title: 'MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera''s Log Curve?'
short_name: MediaStormBench-CameraLog
year: 2026
authors: MediaStorm, NTU, SJTU, FDU, NJU, UCAS (Ming Ma, Wenhao Hu, Rui Gong et al.)
tags:
- Ground Truth & Reference Solutions
- Difficulty & Anti-Saturation
category: 22-multimodal-media-benchmark
one_liner: MediaStorm's production benchmark deriving positives, graded negatives, synthetic charts, and analytical baselines from one vendor-formula codebase.
links:
  paper: https://arxiv.org/abs/2611.32172
  code: https://github.com/MediaStorm-Tech/MediaStormBench
  blog: https://tech.ysjf.com/mediastormbench
  dataset: https://huggingface.co/datasets/mediatech-tech/MediaStormBench
  social: https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw
---

# MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera's Log Curve?

**English** | [中文](./mediastormbench-cameralog.zh.md)

> **Overview**: MediaStormBench-CameraLog (CameraLogBench), released by MediaStorm in collaboration with university researchers, is the inaugural subset of a multimodal benchmark grounded in real film-production workflows. It targets a recurring pain point in footage ingest and primary color grading: **identifying the camera Log transfer curve and native color gamut solely from video frames once file metadata has been stripped**. Its evaluation design is a textbook study in **anti-shortcut verification and causal disentanglement**: anchored on **330 real professional Log clips** (20 camera bodies, 12 official curves / 13 real encodings), it derives four tightly controlled companions from a **single vendor-whitepaper formula codebase**—77 graded negative clips, three classes of formula-synthesized images, tiered textual specification digests, and a zero-training analytical formula baseline—alongside a **`curve_absent` abstention probe** (removing the true answer) and a **naturally decoupled brand–curve subset** (Nikon bodies recording RED Log3G10 internally). Across 11 frontier multimodal models, raw-frame accuracy peaks at just **0.20** (always guessing the majority class D-Log already scores 0.16); removing the true option leaves 9 models abstaining at ≤0.03 (switching to wrong curves 80–100% of the time); and supplying vendor specs raises synthetic color-chart accuracy to **0.82** while leaving anchorless natural scenes flat (≤0.19)—pinpointing the gap between reading technical specifications and quantitatively measuring raw pixels.

## 1. Overview

Mainstream multimodal benchmarks (MMMU, MMBench, ChartQA, CameraBench, ColorBench, etc.) emphasize high-level scene semantics or geometric reasoning, leaving **low-level quantitative pixel perception** in real industrial pipelines unmeasured. In professional post-production, Log curve identity lives only in container metadata and is routinely lost during proxy transcoding or cross-team handoffs; applying the wrong inverse LUT throws no software error yet systematically warps tone and color across an entire edit (for instance, a mid-range 10-bit code value of 429 differs by **3.2 stops of exposure** when decoded as Apple Log versus ARRI LogC4). Pixel-only identification is intrinsically difficult for two reasons: (1) the 12 major vendor curves pack tightly in code-value space (9 black levels sit within 94–95, and 7 middle-gray 18% reflectance anchors fall within 392–420); and (2) unknown real-world shooting exposure strongly confounds overall brightness with curve choice.

CameraLogBench attaches **three linked multiple-choice questions** to every clip (extracting 3 frames at 25%/50%/75% duration as 1920px 8-bit lossless WebP with zero color conversion, alongside ~276 GB of public 3840×2160 10-bit ProRes originals):
1. **`curve` (17-way curve identification)**: 15 curve/gamut encodings (14 formal encodings derived from 12 published formulas plus the undocumented distractor `DJI D-Log M`), plus `Not a Log encoding` and `Cannot be determined`, requiring structured JSON output (`open_answer`, quantitative `evidence`, `top2`, and final `choice`).
2. **`camera` (11-way brand identification)**: 10 camera brands plus `Cannot be determined`, disentangling camera-brand or aerial-scene recognition from genuine Log-curve perception.
3. **`curve_absent` (16-way answer-removed anti-shortcut probe)**: Keeps frames and prompt identical while **removing the ground-truth option**, making `Cannot be determined` the sole correct answer—any model that switches to another curve exposes prior-driven guessing rather than pixel verification.

### Key Findings & Limitations

- **Main Results Across 11 Frontier Multimodal Models (Paper Table 3, 330 Real Log Clips; note: the GitHub README leaderboard later added `Gemini 4 Carbon` at 0.259 and `Qwen4-Max` at 0.192)**:
  - **Raw-frame performance nears floor**: `frames_only` accuracy spans just **0.06–0.20** (co-leaders `Gemini 3.8 Flash` and `Kimi K3.1 Pro` tie at **0.20**), while **blindly guessing the majority class D-Log achieves 0.16**—putting **7 of 11 models below the majority baseline**. Brand identification sits at only 0.14–0.22 (always DJI = 0.16). Aside from DJI (0.71) and Sony (0.58), the remaining 8 brands combine for ≤0.07 accuracy; across the 8 lower-frequency encodings (188 clips), per-encoding accuracy never exceeds 0.11 (across 30 Apple Log 2 clips, all 11 models combined answered correctly exactly once).
  - **Strong frequency priors and near-zero abstention (Table 4 diagnostics)**:
    - 10 of 11 models predict `S-Log3` most frequently (27–60% of predictions vs. 9% actual share).
    - On `curve_absent`, aside from `GPT-6 Astra` (0.46) and `GPT-6.1 Sol` (0.33), the remaining **9 models abstain at ≤0.03** (most at **0.00**). Worse, on samples each model got right originally, removing the true answer causes **80–83% of GPT-family predictions and 95–100% of the other 9 models' predictions to switch to another incorrect curve** (most often pivoting to the same-brand high-contrast distractor `D-Log M`).
    - On the **35-clip Nikon-recording-RED-Log3G10 decoupled subset**, combined accuracy across all 11 models plunges to **0.03** for curves and **0.01** for camera brand.
    - On the **`reencode` content-invariant re-encoding set**, accuracy drops to **0.02–0.08** while Same-Answer Share across different curves reaches **0.55–0.89** (compared to 0.45 accuracy / 0.36 Same-Answer Share for a lightweight classifier).
  - **Cleanly separating specification reading from photometric anchoring (Table 5)**:
    - **Graded negatives are well separated**: Strong models identify `not_log` at **0.97** (GPT-6 Astra) and **0.94** (GPT-6.1 Sol), matching the small classifier at **0.96**.
    - **Specifications unlock large gains when a calibrated chart is present**: The analytical formula baseline achieves **1.00** on synthetic charts and **0.83** on real charts (28/30, stable across all 15 EI stops on the ALEXA 35). Adding `spec + guide` boosts `GPT-6 Astra` from 0.39 to **0.82** on synthetic charts, from 0.30 to **0.56** on real charts, and from 0.14 to **0.27** on real clips (the only two models gaining meaningfully are GPT-6 Astra at 0.27 and GPT-6.1 Sol at 0.25).
    - **Natural scenes without photometric anchors remain nearly unsolved**: On `synth_scene` (scene priors removed and exposure pinned to 18% gray), the blind analytical formula baseline hits **0.71**, whereas all 11 multimodal models score just **0.03–0.12** on raw frames and peak at **0.19** (`GPT-6.1 Sol`) even with full formulas and a 6-step measurement guide—proving models can parse whitepaper math yet cannot extract quantitative pixel readings from natural imagery.
  - **Synthetic-trained vision models fail to transfer to real footage**: A lightweight CNN + histogram classifier drops from 0.46 on validation panoramas to 0.26 on synthetic natural scenes to **0.14** on real clips (scaling data or 4× training steps remains stuck at 0.14–0.15).
- **Limitations & Scope**:
  1. **Class imbalance and single-body coverage**: Six official curves rely on footage from a single camera body recorded in a dedicated shoot, and clip counts vary across curves (D-Log has 54 clips vs. KineLOG3 with 5).
  2. **Tool-free pure-perception setting**: Models are barred from invoking eyedroppers, waveform monitors, vectorscopes, or Python scripts, isolating raw visual perception; real colorists rely on measurement tools (the authors explicitly designate agentic tool-use evaluation as the next phase).
  3. **Input bit-depth compromise**: API evaluation feeds 8-bit frames of ungraded Log footage only, deferring native 10-bit inputs and reverse-identifying Log curves from already-graded video.

## 2. Task, Environment & Data Construction

- **Real Production-Pipeline Sampling + Dual Metadata Cross-Verification**:
  - Of the 330 real Log clips, 170 come from 12 authentic film productions (covering D-Log, Log3G10, S-Log3, N-Log, Film Gen5, and KineLOG3) and 160 from dedicated reference shoots (covering LogC3/C4, C-Log2/3, Apple Log/Log 2, and F-Log2 C)—all 4K 10-bit ProRes (durations 0.67–52.4 s, median 6.2 s). Ground-truth labels are cross-verified between production camera logs and raw container headers/sidecars.
  - **Natural Decoupling via Cross-Brand Internal Recording**: Real production footage includes **35 Nikon-body clips (17 ZR, 18 Z8) recording RED Log3G10 internally** alongside 12 Nikon clips recording native N-Log, naturally breaking the tight "camera brand ↔ Log curve" correlation in real video without synthetic artifacts.
- **Single Source of Truth (One Formula Codebase Deriving the Entire Pipeline)**:
  - A standout engineering choice: exact mathematical transfer functions and gamut matrices from all 12 vendor whitepapers live in one canonical implementation (`cameralogbench/curves.py`), which programmatically generates **graded negatives (`graded.py`)**, **synthetic scenes/charts/re-encodings (`synth/`)**, **in-context specification digests (`reference/digest_*.md`)**, and the **analytical formula baseline (`evidence.py`)**—eliminating any possibility of formula drift across datasets, prompts, and reference baselines.
- **Quantitative Input-Fidelity Audit (Appendices B & F)**: Pixel-level auditing verifies that 2×2 area-average downsampling from 10-bit 4K ProRes to 8-bit lossless WebP introduces an RMS error of only 1.4 (≤1 8-bit quantization step), causing zero drop for the formula baseline between 16-bit originals (0.71) and 8-bit lossless frames (0.71); combining three frames is markedly more stable than single-frame evaluation (where agreement across the three frame timestamps ranges only 0.17–0.62).

## 3. Takeaways for Benchmark Construction (Builder)

- **Single-Formula-Codebase Multi-Artifact Derivation**: Encode domain specifications or physical laws into one executable reference codebase and derive **positive synthetic sets, hard adversarial negatives (e.g., low-contrast fake-Log grades), in-context spec documents, and zero-training analytical upper-bound baselines** simultaneously—guaranteeing exact consistency across ground truth, controlled ablations, and capability ceilings.
- **Natural Decoupled Subsets + Progressive Scaffolding Diagnostic Matrices**: Exploit real-world cross-brand or cross-paradigm exceptions (like Nikon bodies shooting RED Log) to construct zero-synthesis decorrelated challenge subsets; pair a 2D control matrix (`Frames → +Spec → +Guide` × `Synthetic Chart → Real Chart → Natural Scene`) to cleanly separate knowledge gaps, missing reference anchors, and raw perceptual measurement deficits instead of obscuring root causes behind a single scalar score.
- **Anchor Theoretical Solvability with Analytical & Lightweight Baselines**: Pairing a training-free formula solver and a synthetic-only compact classifier establishes the information-theoretic solvability envelope of the task (e.g., 28/30 on real charts proves pixel information is sufficient, whereas 0.09 on natural scenes demarcates the physically ill-posed boundary without exposure references).

### Extended Implications for Closed Loops & Evolution

- **Upgrade from Single-Score Leaderboards to Causal Diagnostic Testbeds**: When an AutoBench pipeline constructs a benchmark in a new domain, it should not emit only a headline test split. Mirroring CameraLogBench, it should auto-derive **graded/hard negatives, counterfactual re-encodings, answer-absent probes, and tiered knowledge contexts** from the same formal domain rules so evaluation outputs directly tell downstream research agents whether to add knowledge, attach tools, or redesign perception.

## 4. Primary Sources & Provenance

- Collection entry: [22-multimodal-media-benchmark.md](../../Material-Collection/22-multimodal-media-benchmark.md) (Item 1)
- Paper (arXiv v3): https://arxiv.org/abs/2611.32172
- Code, formula library & control generators: https://github.com/MediaStorm-Tech/MediaStormBench
- Official project page & live leaderboard: https://tech.ysjf.com/mediastormbench
- Hugging Face dataset (3 GB frames + 276 GB ProRes originals): https://huggingface.co/datasets/mediatech-tech/MediaStormBench
- Original WeChat announcement (collection source link): https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw
