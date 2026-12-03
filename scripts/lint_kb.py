#!/usr/bin/env python3
"""Deterministic Lint for AutoBench Knowledge Base (Karpathy LLM Wiki Lint Pass).

Checks:
1. Valid YAML frontmatter & required fields/enums for all L2 objects.
2. Global ID uniqueness and referential integrity (sources & cross-pattern links).
3. All relative Markdown links across root docs and kb/**/*.md resolve cleanly.
4. Coverage check: every unique work in Benchmark-Collection/ maps to a SourceCard.
5. Orphan check: every L2 card is referenced from its layer's _index.md or kb/INDEX.md.
6. kb/index.json validity and sync check.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
KB_ROOT = REPO_ROOT / "kb"
RAW_ROOT = REPO_ROOT / "Benchmark-Collection"

ALLOWED_SOURCE_TYPES = {
    "benchmark",
    "auto-benchmark",
    "auto-research",
    "data-env-synthesis",
    "framework",
    "essay",
}
ALLOWED_KB_TARGETS = {"judge", "builder", "meta"}
ALLOWED_JUDGE_DIMS = {"question", "rubric", "solvability", "rule-based-quality", "calibration"}
ALLOWED_BUILDER_STAGES = {
    "task-framing",
    "env-runtime",
    "ground-truth",
    "difficulty-scaling",
    "probe-filtering",
}
ALLOWED_VERIF_PARADIGMS = {
    "deterministic-code",
    "execution-sandbox",
    "hybrid-rule-plus-rubric",
    "llm-judge",
    "preference-evolution",
    "theoretical",
}
ALLOWED_EVIDENCE_LEVELS = {"verified-primary", "verified-secondary", "partial-access"}
ALLOWED_PRIORITIES = {"P0", "P1", "P2"}
ALLOWED_CONFIDENCES = {"high", "medium", "exploratory"}
ALLOWED_STATUSES = {"active", "frozen", "experimental", "deprecated"}
ALLOWED_RESEARCH_TYPES = {"landscape", "taxonomy", "benchmark-audit", "hypotheses"}

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(path: Path) -> tuple[dict[str, Any] | None, str, str | None]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None, text, "missing leading '---'"
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return None, text, "unclosed frontmatter '---'"
    try:
        meta = yaml.safe_load(parts[0][4:])
    except Exception as exc:
        return None, text, f"YAML parse error: {exc}"
    if not isinstance(meta, dict):
        return None, text, "frontmatter is not a YAML mapping"
    return meta, parts[1], None


def lint_links(md_path: Path, errors: list[str]) -> set[Path]:
    text = md_path.read_text(encoding="utf-8")
    # Strip fenced code blocks and inline code spans to avoid false positives on example links
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    resolved_targets: set[Path] = set()
    for match in MD_LINK_RE.finditer(cleaned):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path_str = raw_target.split("#", 1)[0].strip()
        if not target_path_str:
            continue
        target = (md_path.parent / target_path_str).resolve()
        if not target.exists():
            errors.append(
                f"[BROKEN LINK] {md_path.relative_to(REPO_ROOT)} -> {raw_target}"
            )
        else:
            resolved_targets.add(target)
    return resolved_targets


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    all_ids: dict[str, Path] = {}
    source_ids: set[str] = set()
    judge_ids: set[str] = set()
    builder_ids: set[str] = set()

    l2_files: list[Path] = []
    parsed_cards: list[tuple[Path, dict[str, Any]]] = []

    scan_dirs = [
        ("SourceCard", KB_ROOT / "sources"),
        ("JudgePattern", KB_ROOT / "judge-kb"),
        ("BuilderPattern", KB_ROOT / "builder-kb"),
        ("ResearchSynthesis", KB_ROOT / "research"),
    ]

    for expected_type, base in scan_dirs:
        if not base.exists():
            errors.append(f"[MISSING DIR] {base.relative_to(REPO_ROOT)}")
            continue
        for md_path in sorted(base.rglob("*.md")):
            if md_path.name == "_index.md":
                continue
            l2_files.append(md_path)
            rel = md_path.relative_to(REPO_ROOT)
            meta, body, err = parse_frontmatter(md_path)
            if err or meta is None:
                errors.append(f"[FRONTMATTER] {rel}: {err}")
                continue
            parsed_cards.append((md_path, meta))

            obj_type = meta.get("object_type")
            if obj_type != expected_type:
                errors.append(f"[TYPE] {rel}: expected {expected_type}, got {obj_type!r}")

            obj_id = meta.get("id")
            if not obj_id or not isinstance(obj_id, str):
                errors.append(f"[ID] {rel}: missing/invalid id")
            elif obj_id in all_ids:
                errors.append(f"[DUP ID] {obj_id} duplicated in {rel} and {all_ids[obj_id].relative_to(REPO_ROOT)}")
            else:
                all_ids[obj_id] = md_path

            if obj_type == "SourceCard":
                source_ids.add(str(obj_id))
                for req in ("title", "short_name", "year", "authors_or_org", "source_type", "domains", "raw_categories", "kb_target", "relevance_scores", "verification_paradigm", "evidence_level", "one_liner", "status"):
                    if req not in meta:
                        errors.append(f"[SCHEMA] {rel}: missing required key '{req}'")
                if meta.get("source_type") not in ALLOWED_SOURCE_TYPES:
                    errors.append(f"[ENUM] {rel}: invalid source_type {meta.get('source_type')!r}")
                for t in meta.get("kb_target") or []:
                    if t not in ALLOWED_KB_TARGETS:
                        errors.append(f"[ENUM] {rel}: invalid kb_target {t!r}")
                for d in meta.get("judge_dimensions") or []:
                    if d not in ALLOWED_JUDGE_DIMS:
                        errors.append(f"[ENUM] {rel}: invalid judge_dimension {d!r}")
                for st in meta.get("builder_stages") or []:
                    if st not in ALLOWED_BUILDER_STAGES:
                        errors.append(f"[ENUM] {rel}: invalid builder_stage {st!r}")
                if meta.get("verification_paradigm") not in ALLOWED_VERIF_PARADIGMS:
                    errors.append(f"[ENUM] {rel}: invalid verification_paradigm {meta.get('verification_paradigm')!r}")
                if meta.get("evidence_level") not in ALLOWED_EVIDENCE_LEVELS:
                    errors.append(f"[ENUM] {rel}: invalid evidence_level {meta.get('evidence_level')!r}")
                scores = meta.get("relevance_scores") or {}
                for k in ("judge", "builder", "autoresearch"):
                    v = scores.get(k)
                    if not isinstance(v, int) or not (1 <= v <= 5):
                        errors.append(f"[RANGE] {rel}: relevance_scores.{k}={v!r} must be int 1..5")

            elif obj_type == "JudgePattern":
                judge_ids.add(str(obj_id))
                for req in ("title", "dimension", "priority", "weight", "confidence", "status", "applicable_domains", "trigger_conditions", "sources"):
                    if req not in meta:
                        errors.append(f"[SCHEMA] {rel}: missing required key '{req}'")
                if meta.get("dimension") not in ALLOWED_JUDGE_DIMS:
                    errors.append(f"[ENUM] {rel}: invalid dimension {meta.get('dimension')!r}")
                if meta.get("priority") not in ALLOWED_PRIORITIES:
                    errors.append(f"[ENUM] {rel}: invalid priority {meta.get('priority')!r}")
                w = meta.get("weight")
                if not isinstance(w, (int, float)) or not (0.0 <= float(w) <= 1.0):
                    errors.append(f"[RANGE] {rel}: weight={w!r} must be in [0.0, 1.0]")
                if meta.get("confidence") not in ALLOWED_CONFIDENCES:
                    errors.append(f"[ENUM] {rel}: invalid confidence {meta.get('confidence')!r}")
                if meta.get("status") not in ALLOWED_STATUSES:
                    errors.append(f"[ENUM] {rel}: invalid status {meta.get('status')!r}")
                if not (meta.get("sources") or []):
                    errors.append(f"[EVIDENCE] {rel}: JudgePattern must cite at least one source")

            elif obj_type == "BuilderPattern":
                builder_ids.add(str(obj_id))
                for req in ("title", "stage", "priority", "weight", "confidence", "status", "applicable_domains", "trigger_conditions", "sources"):
                    if req not in meta:
                        errors.append(f"[SCHEMA] {rel}: missing required key '{req}'")
                if meta.get("stage") not in ALLOWED_BUILDER_STAGES:
                    errors.append(f"[ENUM] {rel}: invalid stage {meta.get('stage')!r}")
                if meta.get("priority") not in ALLOWED_PRIORITIES:
                    errors.append(f"[ENUM] {rel}: invalid priority {meta.get('priority')!r}")
                w = meta.get("weight")
                if not isinstance(w, (int, float)) or not (0.0 <= float(w) <= 1.0):
                    errors.append(f"[RANGE] {rel}: weight={w!r} must be in [0.0, 1.0]")
                if meta.get("confidence") not in ALLOWED_CONFIDENCES:
                    errors.append(f"[ENUM] {rel}: invalid confidence {meta.get('confidence')!r}")
                if meta.get("status") not in ALLOWED_STATUSES:
                    errors.append(f"[ENUM] {rel}: invalid status {meta.get('status')!r}")
                if not (meta.get("sources") or []):
                    errors.append(f"[EVIDENCE] {rel}: BuilderPattern must cite at least one source")

            elif obj_type == "ResearchSynthesis":
                for req in ("title", "research_type", "kb_target", "sources_covered", "status"):
                    if req not in meta:
                        errors.append(f"[SCHEMA] {rel}: missing required key '{req}'")
                if meta.get("research_type") not in ALLOWED_RESEARCH_TYPES:
                    errors.append(f"[ENUM] {rel}: invalid research_type {meta.get('research_type')!r}")

    # Referential integrity check
    for md_path, meta in parsed_cards:
        rel = md_path.relative_to(REPO_ROOT)
        if meta.get("object_type") in ("JudgePattern", "BuilderPattern"):
            for sid in meta.get("sources") or []:
                if sid not in source_ids:
                    errors.append(f"[REF] {rel}: unknown source id '{sid}'")
        if meta.get("object_type") == "JudgePattern":
            for bid in meta.get("related_builder_patterns") or []:
                if bid not in builder_ids:
                    errors.append(f"[REF] {rel}: unknown related_builder_pattern '{bid}'")
        if meta.get("object_type") == "BuilderPattern":
            for jid in meta.get("related_judge_patterns") or []:
                if jid not in judge_ids:
                    errors.append(f"[REF] {rel}: unknown related_judge_pattern '{jid}'")

    # Link validation & orphan detection
    index_linked_targets: set[Path] = set()
    docs_to_link_check = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "SCHEMA.md",
    ] + sorted(KB_ROOT.rglob("*.md"))

    for doc in docs_to_link_check:
        if not doc.exists():
            continue
        targets = lint_links(doc, errors)
        if doc.name in ("INDEX.md", "_index.md"):
            index_linked_targets.update(targets)

    for l2 in l2_files:
        if l2.resolve() not in index_linked_targets:
            errors.append(f"[ORPHAN] {l2.relative_to(REPO_ROOT)} is not linked from any INDEX.md or _index.md")

    # Raw coverage check
    raw_unique: set[str] = set()
    for raw_md in sorted(RAW_ROOT.glob("[0-9][0-9]-*.md")):
        lines = [l for l in raw_md.read_text(encoding="utf-8").splitlines() if l.strip().startswith("|")]
        for l in lines[2:]:
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[1]:
                raw_unique.add(cells[1].split(":")[0].strip().lower())
    if len(source_ids) < len(raw_unique):
        warnings.append(
            f"[COVERAGE] {len(source_ids)} SourceCards vs {len(raw_unique)} unique raw entries in Benchmark-Collection/"
        )

    # Check kb/index.json exists & matches count
    idx_json = KB_ROOT / "index.json"
    if not idx_json.exists():
        errors.append("[MISSING] kb/index.json does not exist — run scripts/build_index.py")
    else:
        data = json.loads(idx_json.read_text(encoding="utf-8"))
        stats = data.get("stats", {})
        if stats.get("total_sources") != len(source_ids):
            errors.append(f"[STALE INDEX] kb/index.json has {stats.get('total_sources')} sources, disk has {len(source_ids)}")
        if stats.get("total_judge_patterns") != len(judge_ids):
            errors.append(f"[STALE INDEX] kb/index.json has {stats.get('total_judge_patterns')} judge patterns, disk has {len(judge_ids)}")
        if stats.get("total_builder_patterns") != len(builder_ids):
            errors.append(f"[STALE INDEX] kb/index.json has {stats.get('total_builder_patterns')} builder patterns, disk has {len(builder_ids)}")

    print("=== AutoBench KB Lint Report ===")
    print(f"SourceCards:       {len(source_ids)} (raw unique works: {len(raw_unique)})")
    print(f"JudgePatterns:     {len(judge_ids)}")
    print(f"BuilderPatterns:   {len(builder_ids)}")
    print(f"ResearchSyntheses: {sum(1 for _, m in parsed_cards if m.get('object_type') == 'ResearchSynthesis')}")
    print(f"Warnings:          {len(warnings)}")
    print(f"Errors:            {len(errors)}")
    for w in warnings:
        print("  WARN:", w)
    for e in errors:
        print("  ERR: ", e)

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
