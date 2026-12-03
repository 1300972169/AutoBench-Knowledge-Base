#!/usr/bin/env python3
"""Deterministic Lint for Self-Contained Dual AutoBench Knowledge Base."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_ROOT = REPO_ROOT / "Material-Collection"

ALLOWED_SOURCE_TYPES = {"benchmark", "auto-benchmark", "auto-research", "data-env-synthesis", "framework", "essay"}
ALLOWED_JUDGE_DIMS = {"question", "rubric", "solvability", "rule-based-quality", "calibration"}
ALLOWED_BUILDER_STAGES = {"task-framing", "env-runtime", "ground-truth", "difficulty-scaling", "probe-filtering"}
ALLOWED_VERIF_PARADIGMS = {
    "deterministic-code",
    "execution-sandbox",
    "hybrid-rule-plus-rubric",
    "llm-judge",
    "preference-evolution",
    "theoretical",
}
ALLOWED_EVIDENCE_LEVELS = {"verified-primary", "verified-secondary", "partial-access"}

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
DATE_SUFFIX_RE = re.compile(r"^[a-z0-9-]+_\d{4}-\d{2}-\d{2}(_\d{4})?\.md$")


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
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    resolved: set[Path] = set()
    rel_src = md_path.relative_to(REPO_ROOT)
    in_judge = rel_src.parts[0] == "judge-kb"
    in_builder = rel_src.parts[0] == "builder-kb"

    for match in MD_LINK_RE.finditer(cleaned):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_str = raw_target.split("#", 1)[0].strip()
        if not target_str:
            continue
        target = (md_path.parent / target_str).resolve()
        if not target.exists():
            errors.append(f"[BROKEN LINK] {rel_src} -> {raw_target}")
        else:
            resolved.add(target)
            # Self-containment check: judge-kb and builder-kb must not cross-link each other
            try:
                rel_tgt = target.relative_to(REPO_ROOT)
                if in_judge and rel_tgt.parts[0] == "builder-kb":
                    errors.append(f"[CROSS-KB LEAK] {rel_src} links into builder-kb ({raw_target})")
                if in_builder and rel_tgt.parts[0] == "judge-kb":
                    errors.append(f"[CROSS-KB LEAK] {rel_src} links into judge-kb ({raw_target})")
            except ValueError:
                pass
    return resolved


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    all_ids: dict[str, Path] = {}
    jnote_ids: set[str] = set()
    bnote_ids: set[str] = set()
    unique_source_ids: set[str] = set()
    jar_ids: set[str] = set()
    bar_ids: set[str] = set()
    content_files: list[Path] = []
    parsed: list[tuple[Path, dict[str, Any]]] = []

    scan_specs = [
        ("ReadingNote", "judge", REPO_ROOT / "judge-kb" / "notes", False),
        ("AutoResearchNote", "judge", REPO_ROOT / "judge-kb" / "auto-research", True),
        ("ReadingNote", "builder", REPO_ROOT / "builder-kb" / "notes", False),
        ("AutoResearchNote", "builder", REPO_ROOT / "builder-kb" / "auto-research", True),
    ]

    for expected_type, expected_kb, base, require_date in scan_specs:
        if not base.exists():
            errors.append(f"[MISSING DIR] {base.relative_to(REPO_ROOT)}")
            continue
        for md_path in sorted(base.rglob("*.md")):
            if md_path.name in ("_index.md", "TEMPLATE.md"):
                continue
            content_files.append(md_path)
            rel = md_path.relative_to(REPO_ROOT)

            if require_date and not DATE_SUFFIX_RE.match(md_path.name):
                errors.append(f"[NAMING] {rel}: must end with _YYYY-MM-DD.md (or _YYYY-MM-DD_HHMM.md)")

            meta, _, err = parse_frontmatter(md_path)
            if err or meta is None:
                errors.append(f"[FRONTMATTER] {rel}: {err}")
                continue
            parsed.append((md_path, meta))

            obj_type = meta.get("object_type")
            if obj_type != expected_type:
                errors.append(f"[TYPE] {rel}: expected {expected_type}, got {obj_type!r}")
            if meta.get("kb_type") != expected_kb:
                errors.append(f"[KB_TYPE] {rel}: expected {expected_kb!r}, got {meta.get('kb_type')!r}")

            obj_id = meta.get("id")
            if not obj_id or not isinstance(obj_id, str):
                errors.append(f"[ID] {rel}: missing/invalid id")
            elif obj_id in all_ids:
                errors.append(f"[DUP ID] {obj_id} in {rel} and {all_ids[obj_id].relative_to(REPO_ROOT)}")
            else:
                all_ids[obj_id] = md_path

            if obj_type == "ReadingNote":
                unique_source_ids.add(str(meta.get("source_id", "")))
                (jnote_ids if expected_kb == "judge" else bnote_ids).add(str(obj_id))
                for req in ("source_id", "title", "short_name", "year", "authors_or_org", "source_type", "domains", "raw_categories", "relevance", "verification_paradigm", "evidence_level", "one_liner", "status"):
                    if req not in meta:
                        errors.append(f"[SCHEMA] {rel}: missing key '{req}'")
                if meta.get("source_type") not in ALLOWED_SOURCE_TYPES:
                    errors.append(f"[ENUM] {rel}: invalid source_type {meta.get('source_type')!r}")
                if meta.get("verification_paradigm") not in ALLOWED_VERIF_PARADIGMS:
                    errors.append(f"[ENUM] {rel}: invalid verification_paradigm {meta.get('verification_paradigm')!r}")
                if meta.get("evidence_level") not in ALLOWED_EVIDENCE_LEVELS:
                    errors.append(f"[ENUM] {rel}: invalid evidence_level {meta.get('evidence_level')!r}")
                r_val = meta.get("relevance")
                if not isinstance(r_val, int) or not (1 <= r_val <= 5):
                    errors.append(f"[RANGE] {rel}: relevance={r_val!r} must be 1..5")
                if expected_kb == "judge":
                    if meta.get("primary_dimension") not in ALLOWED_JUDGE_DIMS:
                        errors.append(f"[ENUM] {rel}: invalid primary_dimension {meta.get('primary_dimension')!r}")
                    for d in meta.get("judge_dimensions") or []:
                        if d not in ALLOWED_JUDGE_DIMS:
                            errors.append(f"[ENUM] {rel}: invalid judge_dimension {d!r}")
                else:
                    if meta.get("primary_stage") not in ALLOWED_BUILDER_STAGES:
                        errors.append(f"[ENUM] {rel}: invalid primary_stage {meta.get('primary_stage')!r}")
                    for st in meta.get("builder_stages") or []:
                        if st not in ALLOWED_BUILDER_STAGES:
                            errors.append(f"[ENUM] {rel}: invalid builder_stage {st!r}")

            elif obj_type == "AutoResearchNote":
                (jar_ids if expected_kb == "judge" else bar_ids).add(str(obj_id))
                for req in ("title", "benchmark_or_topic", "date", "domains", "status"):
                    if req not in meta:
                        errors.append(f"[SCHEMA] {rel}: missing key '{req}'")
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(meta.get("date", ""))):
                    errors.append(f"[FORMAT] {rel}: date must be YYYY-MM-DD")

    # Referential integrity inside each self-contained KB
    for md_path, meta in parsed:
        rel = md_path.relative_to(REPO_ROOT)
        if meta.get("object_type") == "AutoResearchNote":
            valid_notes = jnote_ids if meta.get("kb_type") == "judge" else bnote_ids
            for sid in meta.get("sources") or []:
                if sid not in valid_notes:
                    errors.append(f"[REF] {rel}: source '{sid}' not found in {meta.get('kb_type')}-kb/notes/")

    # Link & orphan checks
    index_targets: set[Path] = set()
    docs = [REPO_ROOT / "README.md", REPO_ROOT / "INDEX.md", REPO_ROOT / "AGENTS.md"]
    for folder in ("Material-Collection", "judge-kb", "builder-kb"):
        p = REPO_ROOT / folder
        if p.exists():
            docs.extend(sorted(p.rglob("*.md")))

    for doc in docs:
        if not doc.exists() or doc.name == "TEMPLATE.md":
            continue
        targets = lint_links(doc, errors)
        if doc.name in ("INDEX.md", "_index.md"):
            index_targets.update(targets)

    for cf in content_files:
        if cf.resolve() not in index_targets:
            errors.append(f"[ORPHAN] {cf.relative_to(REPO_ROOT)} not linked from any INDEX.md or _index.md")

    # Material-Collection union coverage check
    raw_unique: set[str] = set()
    if RAW_ROOT.exists():
        for raw_md in sorted(RAW_ROOT.glob("[0-9][0-9]-*.md")):
            lines = [l for l in raw_md.read_text(encoding="utf-8").splitlines() if l.strip().startswith("|")]
            for l in lines[2:]:
                cells = [c.strip() for c in l.strip().strip("|").split("|")]
                if len(cells) >= 2 and cells[1]:
                    raw_unique.add(cells[1].split(":")[0].strip().lower())
    if len(unique_source_ids) < len(raw_unique):
        warnings.append(f"[COVERAGE] {len(unique_source_ids)} unique covered works vs {len(raw_unique)} in Material-Collection/")

    # index.json sync check
    idx_json = REPO_ROOT / "index.json"
    if not idx_json.exists():
        errors.append("[MISSING] index.json missing — run scripts/build_index.py")
    else:
        stats = json.loads(idx_json.read_text(encoding="utf-8")).get("stats", {})
        if stats.get("judge_notes") != len(jnote_ids) or stats.get("builder_notes") != len(bnote_ids):
            errors.append("[STALE INDEX] notes count mismatch")
        if stats.get("judge_auto_research") != len(jar_ids) or stats.get("builder_auto_research") != len(bar_ids):
            errors.append("[STALE INDEX] auto_research count mismatch")

    print("=== AutoBench Dual-KB Lint Report ===")
    print(f"Unique Works Covered: {len(unique_source_ids)} / {len(raw_unique)} (Material-Collection)")
    print(f"Judge KB:             {len(jnote_ids)} notes | {len(jar_ids)} auto-research notes")
    print(f"Builder KB:           {len(bnote_ids)} notes | {len(bar_ids)} auto-research notes")
    print(f"Warnings:             {len(warnings)}")
    print(f"Errors:               {len(errors)}")
    for w in warnings:
        print("  WARN:", w)
    for e in errors:
        print("  ERR: ", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
