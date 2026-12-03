# AGENTS.md

**English** | [中文](./AGENTS.zh.md)

## Lookup Workflow

- **Benchmark construction & environment synthesis tasks**: start from [`builder-kb/README.md`](builder-kb/README.md), review recent logs in `builder-kb/experiences/` and top-cited works in [`builder-kb/RANKING.md`](builder-kb/RANKING.md), then pick relevant notes under `builder-kb/notes/` by tag.
- **Evaluation, verification & judge calibration tasks**: start from [`judge-kb/README.md`](judge-kb/README.md), review recent logs in `judge-kb/experiences/` and top-cited works in [`judge-kb/RANKING.md`](judge-kb/RANKING.md), then pick relevant notes under `judge-kb/notes/` by tag.

## Maintenance Workflow

### 1. Ingesting New Materials from `Material-Collection/`

When adding a paper, benchmark, repository, or write-up to `Material-Collection/` (a cross-domain work may be listed in multiple domain tables; pick its primary table as `category` in notes):

1. **Determine KB placement**: assess whether the work is useful for benchmark construction (**Builder**) and/or evaluation (**Judge**). Create notes in both KBs if relevant to both, or only in the applicable KB.
2. **Write perspective-tailored reading notes**:
   - **Language policy**: English (`<paper_name>.md`) is the **required primary version**. You may optionally add a Chinese companion (`<paper_name>.zh.md`) in the same directory; Chinese indexes automatically fall back to the English entry with `[EN]` if no `.zh.md` exists.
   - Filenames use lowercase letters, digits, and hyphens (e.g., `frontiercode-2.md`), matching across both KBs:
     - **Builder side** (`builder-kb/notes/<paper_name>.md`): recommended 4-section layout (`1. Overview`, `2. Task, Environment & Data Construction`, `3. Takeaways for Benchmark Construction (Builder)`, `4. Primary Sources & Provenance`, linking back to `../../Material-Collection/<category>.md`).
     - **Judge side** (`judge-kb/notes/<paper_name>.md`): recommended 4-section layout (`1. Overview`, `2. Evaluation & Verification Mechanisms`, `3. Takeaways for Benchmark Evaluation (Judge)`, `4. Primary Sources & Provenance`, linking back to `../../Material-Collection/<category>.md`).
   - Place a language-switch line right below `# <Title>` whenever a `.zh.md` companion exists (`**English** | [中文](./<paper_name>.zh.md)` in `.md`, and `[English](./<paper_name>.md) | **中文**` in `.zh.md`).
   - YAML frontmatter schema (strictly these 8 fields):
     ```yaml
     ---
     title: "Full Paper or Project Title"
     short_name: Short Name
     year: 2026
     authors: Authors or Organization
     tags:
       - Sandbox & Runtime
       - Behavioral Probing & Filtering
     category: 21-data-synthesis
     one_liner: Concise single-sentence summary (~12-24 words).
     links:
       paper: https://...
       code: https://...
       blog: https://...
       site: https://...
       dataset: https://...
       social: https://...
     ---
     ```
   - Field notes:
     - `tags`: assign 1–3 core tags. Check the "Browse by Tag" bar at the top of the target KB's `README.md` first and reuse existing tags when they fit; create new concise tags in the note's language (English in `.md`, Chinese in `.zh.md`) when needed.
     - `category`: the primary `Material-Collection/` table filename without `.md` (must match between `.md` and `.zh.md`).
     - `links`: include only URLs that exist. Supported keys: `paper`, `code`, `blog`, `site`, `dataset`, `social`.
   - Escape literal currency `$` in prose/tables as `\$` (never inside backticks) so GitHub MathJax does not misparse prices as inline math.
3. **Strict KB isolation**: never add relative links between `builder-kb/` and `judge-kb/`.
4. **Rebuild indexes and run lint**: run the scripts below before committing.

### 2. Logging Hands-On Experiment Experiences

- After a benchmark construction run, add `<benchmark>_YYYY-MM-DD_<uid4>.md` to `builder-kb/experiences/` (template: [`builder-kb/experiences/TEMPLATE.md`](builder-kb/experiences/TEMPLATE.md)).
- After an evaluation or judge calibration run, add `<benchmark>_YYYY-MM-DD_<uid4>.md` to `judge-kb/experiences/` (template: [`judge-kb/experiences/TEMPLATE.md`](judge-kb/experiences/TEMPLATE.md)).
- `<uid4>` is 4 random lowercase alphanumeric characters (e.g., `a3f9`) to avoid filename collisions across parallel or same-day runs. Frontmatter only takes `title` and `date`.
- Include a bottom `## 5. Cited Notes` (or `## Cited Notes` / `## References`) section listing each consulted note via relative link (e.g., `- [EnvOpt](../notes/envopt.md)`). Running `build_index.py` counts unique citations from English experience logs and updates both `RANKING.md` and `RANKING.zh.md`.

### 3. Index Sync & Validation

Run before every commit:

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```
