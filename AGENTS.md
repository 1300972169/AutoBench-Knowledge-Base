# AGENTS.md — AutoBench Knowledge Base Operating Contract (Layer 0)

> **Token-minimal entrypoint for all AutoBench Agents (`Creator`, `Builder`, `Judge`, `Editor`, and `Auto-Research`).**
> Do **NOT** bulk-load `Benchmark-Collection/` or all files under `kb/sources/` at startup. Always navigate **top-down (L0 → L1 → L2 → L3)** via progressive disclosure.

---

## 1. Knowledge Base Layer Map

```text
AutoBench-Knowledge-Base/
├── AGENTS.md                  # [L0] You are here: routing rules & read/write boundaries
├── SCHEMA.md                  # [L0] Object schemas, Judge vs Builder boundary, Ingest/Evolve/Lint ops
├── kb/
│   ├── INDEX.md               # [L1] Master navigation map & coverage stats
│   ├── index.json             # [L1] Machine-queryable catalog (auto-built from YAML frontmatter)
│   ├── log.md                 # [L1] Append-only chronological ledger of KB operations
│   ├── sources/               # [L2] Per-work Agent-readable summaries (SourceCard, 1 file per work)
│   ├── judge-kb/              # [L2] Dual KB #1 — Evaluation, rubric, anti-hack & calibration patterns
│   ├── builder-kb/            # [L2] Dual KB #2 — Task, environment, oracle & probe synthesis recipes
│   └── research/              # [L2] Cross-paper Auto-Research syntheses, audits & open hypotheses
├── Benchmark-Collection/      # [L3] IMMUTABLE raw human-contributed survey tables (source of truth)
└── scripts/                   # Deterministic index builder & schema/link linter
```

---

## 2. Role-Based Progressive Disclosure Routing

Follow the strict read/write boundary for your active agent role:

| Agent Role | Start Here (L1) | Drill Down On Demand (L2) | Write Scope |
| :--- | :--- | :--- | :--- |
| **`Judge Agent`** | [`kb/judge-kb/_index.md`](kb/judge-kb/_index.md) or filter `kb/index.json` by `object_type == "JudgePattern"` | Only load `kb/judge-kb/<dimension>/*.md` matching active evaluation dimensions & high `weight`; check `kb/sources/` only for concrete rubric/verifier precedents. | **Read-only** (stateless per evaluation run; never mutate KB directly). |
| **`Builder Agent`** | [`kb/builder-kb/_index.md`](kb/builder-kb/_index.md) or filter `kb/index.json` by `object_type == "BuilderPattern"` | Only load `kb/builder-kb/<stage>/*.md` matching target synthesis phase & domain; consult `kb/research/03-benchmark-dianping-audit.md` and relevant `kb/sources/` for domain templates. | **Read-only** on KB (writes synthesized benchmark artifacts outside KB). |
| **`Editor Agent`** | [`kb/INDEX.md`](kb/INDEX.md) + [`kb/log.md`](kb/log.md) | Load specific `JudgePattern` (Phase-1 calibration) or `BuilderPattern` (Phase-2 production) cards implicated by Judge reports & execution traces. | **Calibration phase (`1 < t ≤ N`)**: `kb/judge-kb/` + `kb/log.md`.<br>**Production phase (`t > N`)**: `kb/builder-kb/` + `kb/log.md` (`kb/judge-kb/` is **FROZEN**). |
| **`Creator / Auto-Research Agent`** | [`kb/INDEX.md`](kb/INDEX.md) + [`kb/sources/_index.md`](kb/sources/_index.md) + [`kb/research/_index.md`](kb/research/_index.md) | Diff `Benchmark-Collection/` against `kb/sources/`; read primary papers/repos; compile `SourceCard`, distill `JudgePattern`/`BuilderPattern`, update `kb/research/`. | Full write on `kb/` (never overwrite `Benchmark-Collection/`). Must run `scripts/build_index.py` and `scripts/lint_kb.py`. |

---

## 3. Non-Negotiable Rules

1. **Raw Layer Immutability**: `Benchmark-Collection/` is the human-contributed raw collection layer. Agents may read and cite it, but **never overwrite or delete** human rows in `Benchmark-Collection/`.
2. **Strict Judge vs. Builder Separation**:
   - **`Judge KB`** answers: *"How do we evaluate, verify, audit, and align whether a benchmark/task/verifier is valid, realistic, solvable, and un-hackable?"*
   - **`Builder KB`** answers: *"How do we construct, synthesize, containerize, scale difficulty, and filter high-signal tasks and environments from raw data and requirements?"*
   - Full boundary rules and cross-link conventions live in [`SCHEMA.md`](SCHEMA.md).
3. **Evidence Grounding**: Every claim, metric, or mechanism written into `kb/` must cite a concrete `SourceCard` (`src-*`) or primary URL. When a source is partially inaccessible (e.g. paywalled or login-gated social post), explicitly tag `evidence_level: partial-access` and never fabricate details.
4. **Git Ratchet & Diagnostic Preservation**: Every meaningful KB evolution must append a structured entry to `kb/log.md` and pass `python3 scripts/lint_kb.py`. When rolling back an ineffective rule edit (following `EvalOpt` / `autoresearch` principles), **preserve the diagnostic failure note** in the card's `演化与校准笔记` section so future iterations do not repeat failed edits.
5. **Standard Relative Links**: Always use standard relative Markdown links (e.g. `[EvalOpt](../sources/evalopt.md)`) rather than unresolvable wiki-links so both GitHub Web UI and automated link checkers validate 100% of graph edges.
