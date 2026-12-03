---
title: 'ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios'
short_name: ViDoRe V3
year: 2026
authors: António Loison, Quentin Macé, Antoine Edy, Manuel Faysse, Gautier Viaud et al. (Illuin Technology, NVIDIA, CentraleSupélec Paris-Saclay)
tags:
- Task Authenticity & Anti-Leakage
- Judge Calibration & Alignment
category: 12-knowledge-retrieval-benchmark
one_liner: Enterprise multimodal RAG benchmark calibrating evaluation via 6-LLM closed-book stratification, high-recall pre-filtering, and 5-run stability checks.
links:
  paper: https://aclanthology.org/2026.acl-long.755/
  code: https://github.com/illuin-tech/vidore-benchmark
  blog: https://huggingface.co/blog/QuentinJG/introducing-vidore-v3
  dataset: https://huggingface.co/collections/vidore/vidore-benchmark-v3
---

# ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios

**English** | [中文](./vidore-v3.zh.md)

> **Overview**: Addressing the divide between single-page visual document QA (DocVQA) and retrieval-only visual benchmarks (ViDoRe V1/V2, Jina-VDR) that omit generation and grounding, Illuin Technology and NVIDIA released **ViDoRe V3** (ACL 2026 Long Papers). Investing **12,000 human hours** (76 domain experts + 13 senior QC reviewers) and **3,000 H100 GPU hours**, the benchmark spans **10 specialized document corpora (8 public + 2 private blind test sets against overfitting)**, **26,000 pages in PDF/image/text-transcript formats**, and **3,099 human-verified queries (translated across 6 languages: EN/FR/ES/DE/IT/PT)** for end-to-end multimodal RAG evaluation. It introduces "blind-context summary query generation" to eliminate extractive bias, defines an orthogonal **7 query types × 3 query formats** matrix, and supplies three-level page relevance, **pixel-level free-form bounding boxes + modality tags**, and VLM-fused gold answers from multiple annotators. Experiments reveal that visual multi-vector (late-interaction) retrievers outperform text retrievers at matched scale, yet text rerankers (`zerank-2`, +13.2 NDCG@10) leapfrog current visual rerankers (`jina-reranker-m0`, +0.2); after isolating a **Hard subset** via a 6-model closed-book panel, image and hybrid contexts significantly boost answer accuracy; and on **visual bounding-box grounding**, frontier VLMs (Qwen3-VL 0.089, Gemini 3 Pro 0.065) trail the human inter-annotator ceiling (F1 = 0.602) by a dramatic margin.

## 1. Overview

Enterprise document RAG faces three real-world complexities that academic benchmarks have long sidestepped:
1. **Visually Rich Documents & Cross-Modal Coupling**: Critical facts reside inside dense tables, charts, infographics, and technical schematics (e.g., USAF aircraft maintenance manuals, financial 10-K filings, FDA regulatory decks) where pure OCR/text pipelines discard essential layout and visual semantics.
2. **Multi-Page Non-Extractive Information Needs**: Real queries span not only full questions but also keyword fragments and imperative instructions, routinely demanding open-ended synthesis, cross-entity comparison, multi-hop reasoning, numerical computation, and exhaustive enumeration across dozens of pages.
3. **Trustworthy Fine-Grained Visual Grounding**: Production RAG must trace claims back to exact source-page regions (bounding boxes) rather than coarse document- or page-level citations.

**Core Positioning**: A pipeline-agnostic, commercially licensed end-to-end multimodal RAG testbed releasing every document in three parallel representations (**PDF, page images, and text transcripts**), paired with the `vidore-benchmark` harness supporting arbitrary multi-stage/hybrid/OCR pipeline DAG submissions alongside standalone MTEB leaderboards.

### Key Experimental Findings (Tables 1–4, Figures 5–7, 15)
1. **Visual Multi-Vector Retrievers Beat Text First-Stage, but Text Rerankers Stage a Reversal (Tables 1–2)**:
   - First-stage retrieval (10-domain macro-average NDCG@10): visual multi-vector **ColEmbed-3B-v2 reaches 59.8** (3B parameters), decisively outperforming the strongest 8B text single-vector encoder **Qwen3-Embedding-8B (51.0)** and pure-text BM25S (20.3); within the same backbone family, visual Jina-v4 (57.6) beats textual Jina-v4 (50.4).
   - **Sharp Modality Divergence After Reranking (Table 2)**: The text pipeline `Jina-v4_textual + zerank-2` surges **+13.2** (50.4 → **63.6**), overtaking every pure-visual pipeline for #1 overall; by contrast, the visual reranker `Jina-v4_visual + jina-reranker-m0` gains only **+0.2** on average (57.6 → 57.8) and regresses on 4 datasets (e.g., -6.3 on French finance).
2. **Fine-Grained Failure Diagnostics: Complexity, Mixed Modalities, Multi-Page Dispersion & Cross-Lingual Gaps (Figures 5–7, Tables 12–13)**:
   - **Query-Type Difficulty Ladder**: ColEmbed-3B-v2 peaks on Boolean (70.3) and Numerical (65.8) queries while bottoming out on Multi-hop (53.9) and Open-ended (48.1); across formats, Question (61.7) > Keyword (60.1) > Instruction (57.1).
   - **Modality Difficulty Ladder**: Text (59.3) > Chart (56.3) > Infographic (55.2) > Table (53.9) > Image (49.3) > **Mixed multimodal pages (45.1, lowest)**. Additive regression residual analysis (Figure 14) shows query-type difficulty and modality difficulty combine roughly additively with minimal interaction confounding.
   - **Multi-Page Evidence Decay**: As relevant page count grows from 1 to 20+, NDCG@10 plunges from **76.4 to 39.0**, with type-stratified linear regression slopes clustering around $-0.024/\text{page}$ (Table 13)—confirming cross-page evidence aggregation as an independent bottleneck.
   - **Cross-Lingual Penalty**: Cross-lingual queries trail same-language queries by 2–3 percentage points.
3. **End-to-End Generation: Image Context Wins, Hybrid Leads, and 10 pp Retrieval Headroom Remains on Hard Queries (Table 3)**:
   - Holding the Gemini 3 Pro generator fixed on the **Hard subset**, image context consistently outperforms text context (Oracle images **64.7%** vs. text 62.3%, +2.4 pp; ColEmbed-3B-v2 images **54.5%** vs. text 51.7%, +2.8 pp).
   - A **hybrid pipeline** (`Jina-v4_text + zerank-2` Top-5 text + `ColEmbed-3B-v2` Top-5 images) achieves the top non-oracle Hard score of **54.7%** (vs. 52.1% best text-only and 54.5% best visual-only), yet still leaves **10 percentage points** of retrieval headroom below image Oracle (64.7%). Even under Oracle context, Hard queries trail Easy queries by 10+ points; moreover, GPT-5.2 leads on Easy (78.1% vs. Gemini 3 Pro 74.1%) but slightly trails on Hard (54.1% vs. 54.5%), underscoring how critical **Easy/Hard stratification** is to prevent parametric memory from distorting rankings.
4. **Severe Deficit in Visual Bounding-Box Grounding (Section 4.3, Tables 4 & 21)**:
   - On the full benchmark, human inter-annotator agreement sets a ceiling of **F1 = 0.602**, whereas **Qwen3-VL-30B-A3B scores just 0.089 and Gemini 3 Pro scores 0.065**. Even on the high-agreement human subset (IoU $\ge 0.7$), the two models reach only 0.311 and 0.208 F1.
   - Page-level alignment (Table 4) pinpoints **Recall as the primary bottleneck**: 26%–27% of human-annotated pages receive zero predicted boxes. Qualitative inspection (Appendix J) further shows Gemini 3 Pro frequently suffers from an "off-by-one" page index shift and draws overly tight boxes, whereas Qwen3-VL draws broader paragraph-level boxes closer to human granularity.

### Limitations & Boundaries
- **Language & Script Coverage**: Source documents are limited to English (7 domains) and French (3 domains), and all 6 query languages belong to high-resource Western European Latin scripts, omitting Chinese, Japanese, Arabic, and other non-Latin scripts.
- **Document-Style Skew**: All corpora are publicly licensed, well-formatted long PDFs (annual reports, textbooks, government reports, technical manuals), excluding noisy short-form enterprise artifacts such as emails, tickets, and handwritten scans.
- **Annotation Subjectivity & High Cost**: Open-ended reasoning and free-form bounding boxes inherently exhibit granularity subjectivity (pairwise human IoU is 0.50), and replicating the pipeline demands 12,000 human hours plus 3,000 H100 GPU hours (~200 kg $\text{CO}_2\text{e}$).

## 2. Evaluation & Verification Mechanisms

ViDoRe V3 decomposes end-to-end RAG into three distinct yet coupled evaluation planes—**Retrieval**, **Answer Generation**, and **Visual Grounding**—backed by rigorous reliability and anti-memorization audits:

1. **Plane 1: Cross-Lingual & Multi-Stage Page Retrieval Evaluation**:
   - Primary metric is **NDCG@10** (following MTEB conventions, macro-averaged across all 10 datasets using three-tier human relevance grades: `0=Not Relevant / 1=Critically Relevant / 2=Fully Relevant`).
   - For hybrid retrieval taking the deduplicated union of visual Top-5 ∪ textual Top-5 (which lacks a single canonical rank order), evaluation switches to the order-invariant set metric **F1@10** (Table 11).
   - Supports both **single-model MTEB evaluation** and **`vidore-benchmark` end-to-end pipeline evaluation**, requiring a module DAG specification (`description.json`), hardware profile, and indexing/retrieval latency to quantify accuracy–latency trade-offs.
2. **Plane 2: Final Answer Generation + Closed-Book Easy/Hard Stratification**:
   - **6-LLM Closed-Book Probe Against Parametric Memorization (Section 4.2 & Appendix I, Table 22)**: Every public query is presented **with zero document context** to a cross-family panel of 6 models (GPT-5-nano, GPT-5-mini, GPT-5, Qwen3-VL-30B-A3B, Gemini 2.5 Flash, Gemini 2.5 Pro). **If even a single model answers correctly closed-book, the query is labeled `Easy` (48.6% overall, e.g., CS 86.5%, Physics 86.4%); only queries missed by all 6 models are labeled `Hard` (e.g., Finance-FR 70.0%, Finance-EN 68.3%, Energy 67.5% Hard).** This cleanly isolates genuine RAG retrieval-and-reading gains from pure parametric recall.
   - **Dual Stability Stress Tests for LLM-as-a-Judge (Appendix I)**: Uses **GPT-5.2 (medium reasoning effort)** to grade responses against gold references into three levels (`Correct` / `Partially Correct` / `Incorrect`, prompt in Figure 24, reported as Pass@1 accuracy).
     - **Intrinsic Judge Variance Test**: Re-judging fixed Gemini 3 Pro outputs 5 independent times yields a mean score of 72.09%, standard deviation of just **$\sigma = 0.22\%$**, and internal reliability **Krippendorff's $\alpha = 0.91$**.
     - **Joint End-to-End Generation + Judging Test**: Re-running the full pipeline 5 times on the two hardest English/French domains (Industrial Maintenance and Finance-FR) yields a mean of 65.74%, **$\sigma = 0.94\%$**, and **$\alpha = 0.80$**, confirming evaluation signal far exceeds sampling noise.
3. **Plane 3: Intra-Page Visual Bounding-Box Grounding (Section 4.3 & Appendix H)**:
   - Given candidate page images, VLMs emit inline XML tags `<bboxes image="N">[[x_min, y_min, x_max, y_max], ...]</bboxes>` highlighting supporting regions (capped at 5 boxes per page, merging adjacent logical blocks).
   - **Zone Merging + Multi-Annotator Best-Match F1**: All boxes drawn by an annotator on a page are unioned into a single pixel zone; pixel-level **IoU and F1 (Dice coefficient)** are computed between the predicted zone and each annotator's zone, taking the **maximum F1** across the 1–3 annotators. This accommodates legitimate granularity variation while anchoring performance against pairwise human inter-annotator agreement (**mean IoU = 0.497, F1 = 0.602**) and validating conclusions on the **high-agreement subset (pairwise mean IoU $\ge 0.7$)** to rule out annotation noise.
4. **Preventing Agreement-Metric Collapse Under Skewed Pre-Filtered Pools (Appendix D, Table 7)**:
   - Because candidate pages pass through a high-recall VLM pre-filter before human review, class prevalence becomes heavily skewed, causing classic chance-corrected Krippendorff's $\alpha$ to suffer from a paradoxical collapse ($\alpha = 0.469$) due to inflated expected chance agreement. The paper explicitly pairs it with prevalence-robust **Gwet's AC2 = 0.760** and reports a per-dataset breakdown (only Physics is low at 0.334; all other 9 domains range from 0.714 to 0.809).

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Use a Multi-Model Closed-Book Panel to Stratify Easy vs. Hard Queries**: For RAG and tool-retrieval benchmarks, probe queries zero-context across a cross-family 6-model panel to separate parametric-memory queries (`Easy`) from retrieval-essential queries (`Hard`). Without this split, GPT-5.2's parametric edge on Easy queries masks its lag on genuine Hard RAG tasks.
- **Certify Judge Reliability via Two-Tier Variance Stress Tests**: Measure both intrinsic judge stability over 5 runs on fixed outputs ($\sigma = 0.22\%$, $\alpha = 0.91$) and end-to-end generation+judging variance over 5 full runs on the hardest domains ($\sigma = 0.94\%$, $\alpha = 0.80$) to verify signal-to-noise ratio.
- **Report Gwet's AC2 Alongside Krippendorff's $\alpha$ on Pre-Filtered Skewed Pools**: Whenever human QC operates on a model-pre-filtered pool with skewed class prevalence, chance-corrected metrics like Krippendorff's $\alpha$ can paradoxically collapse; Judge specifications should mandate reporting `Gwet's AC2` in such pipelines.
- **Evaluate Subjective Localization with "Human Ceiling + Best-Match Multi-Annotator + High-Agreement Audit"**: For bounding boxes or evidence-span highlighting where multiple granularities are valid, score Best-Match F1 against multiple annotators, report human inter-annotator agreement as an explicit upper bound, and re-verify model gaps on the high-agreement subset (IoU $\ge 0.7$).

### Extended Implications for Closed Loops & Calibration

- **High-Leverage Search Targets for Multimodal RAG Evolution**: ViDoRe V3 sharply exposes three high-ROI research gaps: (1) **multilingual visual rerankers** (currently `+0.2` vs. `+13.2` for text rerankers); (2) **cross-page dispersed evidence retrieval** (~0.024 NDCG@10 drop per additional relevant page); and (3) **end-to-end intra-page bounding-box grounding** (0.089 model vs. 0.602 human ceiling). For Auto-Research pipelines evolving multimodal RAG architectures, these three bottlenecks offer clear hypothesis targets and ratchet verification criteria.

## 4. Primary Sources & Provenance

- Collection index: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 5, ViDoRe V3)
- Paper (ACL 2026 Long Papers): <https://aclanthology.org/2026.acl-long.755/>
- Launch blog & MTEB leaderboard: <https://huggingface.co/blog/QuentinJG/introducing-vidore-v3> · <https://leaderboard.mteb.org/benchmark/ViDoRe%28v3%29>
- Dataset collection & evaluation code: <https://huggingface.co/collections/vidore/vidore-benchmark-v3> · <https://github.com/illuin-tech/vidore-benchmark>
