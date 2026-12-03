#!/usr/bin/env python3
"""Lightweight structural lint for AutoBench Dual Knowledge Base."""

from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_ROOT = REPO_ROOT / "Material-Collection"

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
NOTE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9.-]*\.md$")
EXP_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*_(\d{4}-\d{2}-\d{2})_[a-z0-9]{4}\.md$")
VALID_LINK_KEYS = {"paper", "code", "blog", "dataset", "social"}
ALLOWED_NOTE_KEYS = {"title", "short_name", "year", "authors", "tags", "category", "one_liner", "links"}
ALLOWED_EXP_KEYS = {"title", "date"}


def parse_frontmatter(path: Path) -> tuple[dict[str, Any] | None, str, str | None]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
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
    text = md_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"<!--.*?-->", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    resolved: set[Path] = set()
    rel_src = md_path.relative_to(REPO_ROOT)
    in_judge = rel_src.parts[0] == "judge-kb"
    in_builder = rel_src.parts[0] == "builder-kb"

    for match in MD_LINK_RE.finditer(cleaned):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_str = unquote(raw_target.split("#", 1)[0].strip())
        if not target_str:
            continue
        target = (md_path.parent / target_str).resolve()
        if not target.exists():
            errors.append(f"[BROKEN LINK] {rel_src} -> {raw_target}")
            continue
        try:
            rel_tgt = target.relative_to(REPO_ROOT)
        except ValueError:
            errors.append(f"[EXTERNAL RELATIVE LINK] {rel_src} -> {raw_target} resolves outside repo")
            continue
        resolved.add(target)
        if in_judge and rel_tgt.parts[0] == "builder-kb":
            errors.append(f"[CROSS-KB LEAK] {rel_src} links into builder-kb ({raw_target})")
        if in_builder and rel_tgt.parts[0] == "judge-kb":
            errors.append(f"[CROSS-KB LEAK] {rel_src} links into judge-kb ({raw_target})")
    return resolved


def main() -> int:
    errors: list[str] = []

    bnote_count = 0
    jnote_count = 0
    bexp_count = 0
    jexp_count = 0
    unique_works: set[str] = set()
    content_files: list[Path] = []

    scan_specs = [
        ("note", "builder", REPO_ROOT / "builder-kb" / "notes"),
        ("exp", "builder", REPO_ROOT / "builder-kb" / "experiences"),
        ("note", "judge", REPO_ROOT / "judge-kb" / "notes"),
        ("exp", "judge", REPO_ROOT / "judge-kb" / "experiences"),
    ]

    for kind, kb, base in scan_specs:
        if not base.exists():
            errors.append(f"[MISSING DIR] {base.relative_to(REPO_ROOT)}")
            continue
        for sub in sorted(base.iterdir()):
            if sub.is_dir():
                errors.append(f"[UNEXPECTED SUBDIR] {sub.relative_to(REPO_ROOT)}: subdirectories are not indexed")
        for md_path in sorted(base.glob("*.md")):
            if md_path.name in ("README.md", "TEMPLATE.md"):
                continue
            content_files.append(md_path)
            rel = md_path.relative_to(REPO_ROOT)

            meta, _, err = parse_frontmatter(md_path)
            if err or meta is None:
                errors.append(f"[FRONTMATTER] {rel}: {err}")
                continue

            if kind == "note":
                unique_works.add(md_path.stem)
                if kb == "builder":
                    bnote_count += 1
                else:
                    jnote_count += 1

                if not NOTE_NAME_RE.match(md_path.name):
                    errors.append(f"[NAMING] {rel}: note filename must use lowercase letters, digits, hyphens, or dots")

                unknown_keys = set(meta.keys()) - ALLOWED_NOTE_KEYS
                if unknown_keys:
                    errors.append(f"[SCHEMA] {rel}: unknown frontmatter keys {sorted(unknown_keys)}")

                for req in ("title", "short_name", "authors", "category", "one_liner"):
                    val = meta.get(req)
                    if not isinstance(val, str) or not val.strip():
                        errors.append(f"[SCHEMA] {rel}: missing non-empty '{req}'")

                year = meta.get("year")
                if not re.match(r"^\d{4}$", str(year or "").strip()):
                    errors.append(f"[SCHEMA] {rel}: missing/invalid 4-digit 'year'")

                tags = meta.get("tags")
                if not isinstance(tags, list) or not tags or not all(isinstance(t, str) and t.strip() for t in tags):
                    errors.append(f"[SCHEMA] {rel}: 'tags' must be a non-empty list of strings")
                elif len({t.strip().lower() for t in tags}) != len(tags):
                    errors.append(f"[SCHEMA] {rel}: duplicate entries in 'tags'")

                cat = str(meta.get("category") or "").strip()
                if cat and not (RAW_ROOT / f"{cat}.md").exists():
                    errors.append(f"[CATEGORY] {rel}: Material-Collection/{cat}.md does not exist")

                links = meta.get("links")
                if links is not None:
                    if not isinstance(links, dict):
                        errors.append(f"[SCHEMA] {rel}: 'links' must be a mapping")
                    else:
                        for lk, lv in links.items():
                            if lk not in VALID_LINK_KEYS:
                                errors.append(f"[SCHEMA] {rel}: unsupported links key '{lk}' (allowed: {', '.join(sorted(VALID_LINK_KEYS))})")
                            if not isinstance(lv, str) or not lv.strip().startswith(("http://", "https://")):
                                errors.append(f"[SCHEMA] {rel}: invalid URL in links.{lk}")

            else:
                if kb == "builder":
                    bexp_count += 1
                else:
                    jexp_count += 1

                unknown_keys = set(meta.keys()) - ALLOWED_EXP_KEYS
                if unknown_keys:
                    errors.append(f"[SCHEMA] {rel}: unknown frontmatter keys {sorted(unknown_keys)}")

                m = EXP_NAME_RE.match(md_path.name)
                if not m:
                    errors.append(f"[NAMING] {rel}: must match <benchmark>_YYYY-MM-DD_<uid4>.md (e.g. infra-bench_2026-12-10_a3f9.md)")

                for req in ("title", "date"):
                    if not str(meta.get(req) or "").strip():
                        errors.append(f"[SCHEMA] {rel}: missing required key '{req}'")

                date_val = str(meta.get("date") or "").strip()
                try:
                    datetime.date.fromisoformat(date_val)
                except ValueError:
                    errors.append(f"[FORMAT] {rel}: date must be a valid calendar YYYY-MM-DD")
                else:
                    if m and m.group(1) != date_val:
                        errors.append(f"[DATE MISMATCH] {rel}: filename date ({m.group(1)}) != frontmatter date ({date_val})")

    # Check required generated ranking files exist
    for rfile in (REPO_ROOT / "builder-kb" / "RANKING.md", REPO_ROOT / "judge-kb" / "RANKING.md"):
        if not rfile.exists():
            errors.append(f"[MISSING FILE] {rfile.relative_to(REPO_ROOT)}")

    # Link & orphan checks
    index_targets: set[Path] = set()
    mc_index_targets: set[Path] = set()
    docs = [REPO_ROOT / "README.md", REPO_ROOT / "CONTRIBUTING.md", REPO_ROOT / "AGENTS.md"]
    for folder in ("Material-Collection", "builder-kb", "judge-kb"):
        p = REPO_ROOT / folder
        if p.exists():
            docs.extend(sorted(p.rglob("*.md")))

    for doc in docs:
        if not doc.exists() or doc.name == "TEMPLATE.md":
            continue
        targets = lint_links(doc, errors)
        if doc.name == "README.md":
            index_targets.update(targets)
            if doc.parent == RAW_ROOT:
                mc_index_targets.update(targets)

    for cf in content_files:
        if cf.resolve() not in index_targets:
            errors.append(f"[ORPHAN] {cf.relative_to(REPO_ROOT)} not linked from any README.md")

    if RAW_ROOT.exists():
        for raw_md in sorted(RAW_ROOT.glob("[0-9][0-9]-*.md")):
            if raw_md.resolve() not in mc_index_targets:
                errors.append(f"[ORPHAN] {raw_md.relative_to(REPO_ROOT)} not linked from Material-Collection/README.md")

    print("=== AutoBench Dual-KB Lint Report ===")
    print(f"Unique Works in KBs:  {len(unique_works)}")
    print(f"Builder KB:           {bnote_count} notes | {bexp_count} experiences")
    print(f"Judge KB:             {jnote_count} notes | {jexp_count} experiences")
    print(f"Errors:               {len(errors)}")
    for e in errors:
        print("  ERR: ", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
