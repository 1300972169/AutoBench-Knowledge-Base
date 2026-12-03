---
title: 'ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios'
short_name: ViDoRe V3
year: 2026
authors: António Loison, Quentin Macé, Antoine Edy, Manuel Faysse, Gautier Viaud et al. (Illuin Technology, NVIDIA, CentraleSupélec Paris-Saclay)
tags:
- Retrieval Corpus Construction
- Difficulty & Anti-Saturation
category: 12-knowledge-retrieval-benchmark
one_liner: 10-domain, 26k-page, 6-language multimodal RAG benchmark pioneering blind-context summary query generation to eliminate extractive bias.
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

## 2. Task, Environment & Data Construction

ViDoRe V3's three-stage human-in-the-loop construction pipeline (Figure 2) sets a high bar for multimodal and enterprise document benchmarks:

1. **10 Commercially Licensed Domain Corpora + 8 Public / 2 Private Blind Split**:
   - Curated 7 English and 3 French corpora totaling **26,000 pages**. The 8 public domains are **Finance-EN** (6 major US bank 2024 10-K filings, 2,942 pages / 309 queries), **Computer Science** (OpenStax textbooks, 1,360 pages / 215 queries), **Pharmaceuticals** (FDA decks and Springer books, 2,313 pages / 364 queries), **HR** (EU labor reports, 1,110 pages / 318 queries), **Industrial Maintenance** (USAF aircraft technical manuals, 5,244 pages / 283 queries), **Physics-FR** (1,674 pages / 302 queries), **Finance-FR** (Dior/Hermès/Kering/L'Oréal/LVMH annual reports, 2,384 pages / 320 queries), and **Energy-FR** (2,229 pages / 308 queries). Two additional domains—**Nuclear** and **Telecom**—are held out as **private blind test sets** hosted by the MTEB team to prevent overfitting and contamination.
2. **Three-Channel Query Generation + "Blind Contextual" Anti-Extractive-Bias Mechanism (Section 3.2)**:
   - Showing raw PDF pages directly to annotators naturally biases them toward surface-level extractive questions anchored to visible text (empirically confirmed in Table 14, where `Human+Img` queries are far easier for ColEmbed-3B-v2 at 0.726 NDCG@10).
   - **Context Preparation**: PDFs are parsed via Docling (including image descriptions) and summarized per section by Qwen3-235B-Instruct. Sections are clustered using `Qwen3-Embedding-0.6B + UMAP + HDBSCAN`, and 2–3 sections from the same cluster are randomly combined into **cross-section summaries**, strictly balanced across single- vs. cross-section contexts and text/image/table modalities.
   - **Three-Track Hybrid Generation** (spanning 7 Query Types—open-ended, extractive, numerical, multi-hop, compare-contrast, boolean, enumerative—× 3 Query Formats—question, keyword, instruction):
     1. **Synthetic Blind Context (`SDG+Summary`)**: Generated in NVIDIA **NeMo Data Designer** with Qwen3-235B by sampling query type, format, length, and difficulty; filtered by the same model along 4 dimensions (informativeness, domain relevance, clarity, type/format adherence); and paraphrased on 50% of retained queries to reduce lexical overlap (ColEmbed score: 0.521).
     2. **Human Blind Context (`Human+Summary`)**: Annotators see only summaries—never raw source pages—mirroring real users unaware of exact document wording, authoring both assigned-type and free-choice queries (ColEmbed score: 0.565, just 0.044 away from synthetic blind queries!).
     3. **Human Native Page (`Human+Image`)**: Annotators view page $i$ alongside neighboring context pages $i-1, i+1$ to ground fine-grained chart and numerical queries.
3. **High-Recall VLM Pre-Filtering + Tiered Human Verification + VLM Answer Fusion (Section 3.3 & Appendix G)**:
   - **Recall-First Filter Selection (Table 16)**: Evaluated on 697 ViDoRe V2 human-labeled pairs, Gemini-2.5-Flash achieved high precision (81%) but only 78% recall (missing ~22% of relevant pages), whereas **Qwen2.5-VL-32B-Instruct achieved 98% recall** (32% precision). The authors therefore selected Qwen2.5-VL-32B-Instruct as the high-recall pre-filter while reserving final authority for humans, discarding overly broad queries matching >30 pages. Appendix G (Tables 17–19) verifies that pre-filtering did not systematically distort query type, format, or visual modality distributions (removing only -5.4% overly generic open-ended queries).
   - **Tiered Multi-Annotator Admission**: 76 native-speaking annotators (undergraduate degree + domain background) plus 13 senior reviewers calibrated via a 100%-audited pilot of several hundred queries per domain. Simple extractive queries require "≥1 annotator + 1 reviewer"; complex non-extractive queries require "≥2 annotators + 1 reviewer"; pages are kept as relevant only when endorsed by "1 annotator + 1 reviewer" or "≥2 annotators."
   - **VLM Fusion & Audit of Multi-Annotator Answers**: Qwen2.5-VL-32B-Instruct synthesizes slightly differing annotator answers into a single gold reference grounded in the relevant page images. An audit using GPT-5.2 shows **86.3%** of fused references are strictly equivalent to at least one annotator's answer (acting as a "best-answer selector"), and manual review of the remaining 13.7% confirms the fused version is usually superior (merging complementary details or fixing single-annotator slips).
4. **Cross-Lingual Expansion**: Keeping English and French source documents unchanged, Qwen3-235B-Instruct translates all 3,099 queries into 6 Western European languages while preserving domain acronyms (Figure 26), creating a demanding cross-lingual retrieval suite.

## 3. Takeaways for Benchmark Construction (Builder)

- **Eliminate Extractive Bias via "Blind-Context Summary Querying"**: Letting humans or LLMs author questions directly from raw source pages locks outputs into shallow lexical extraction (+0.16–0.20 inflated retrieval scores). Clustering sections into balanced single- and cross-section summaries and authoring queries **blind to raw pages** over a 7-type × 3-format grid produces realistic multi-hop/open-ended queries—and synthetic blind generation closely matches human blind difficulty (0.521 vs. 0.565).
- **Build a "High-Recall Filter (98% Recall) + Human Final Review" Funnel**: When full human exhaustion over massive corpora is infeasible, select the pre-filter strictly for **Recall over Precision/F1** (choosing 98%-recall Qwen2.5-VL-32B over 78%-recall Gemini-Flash), and run a pre-/post-filter distribution-drift audit across query types, formats, and modalities (Tables 17–19) to verify tough visual pages are not silently pruned.
- **Adopt an 80/20 Public + Private Blind Release with Pipeline-DAG Reporting**: Hold back 20% (2 of 10) identically constructed domains as private blind tests to block leaderboard overfitting, and standardize submission of pipeline topology JSONs plus indexing/retrieval latency.
- **Fuse Multi-Annotator Answers with a Grounded VLM & Independent Judge Audit**: When domain experts write complementary answers to open-ended questions, consolidate them into a single authoritative gold answer using an evidence-grounded VLM, then audit faithfulness with a stronger independent judge (GPT-5.2 confirming 86.3% strict equivalence) and manually review divergences.

### Extended Implications for Closed Loops & Evolution

- **High-Leverage Search Targets for Multimodal RAG Evolution**: ViDoRe V3 sharply exposes three high-ROI research gaps: (1) **multilingual visual rerankers** (currently `+0.2` vs. `+13.2` for text rerankers); (2) **cross-page dispersed evidence retrieval** (~0.024 NDCG@10 drop per additional relevant page); and (3) **end-to-end intra-page bounding-box grounding** (0.089 model vs. 0.602 human ceiling). For Auto-Research pipelines evolving multimodal RAG architectures, these three bottlenecks offer clear hypothesis targets and ratchet verification criteria.

## 4. Primary Sources & Provenance

- Collection index: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 5, ViDoRe V3)
- Paper (ACL 2026 Long Papers): <https://aclanthology.org/2026.acl-long.755/>
- Launch blog & MTEB leaderboard: <https://huggingface.co/blog/QuentinJG/introducing-vidore-v3> · <https://leaderboard.mteb.org/benchmark/ViDoRe%28v3%29>
- Dataset collection & evaluation code: <https://huggingface.co/collections/vidore/vidore-benchmark-v3> · <https://github.com/illuin-tech/vidore-benchmark>
