#!/usr/bin/env python3
"""Build machine-readable kb/index.json (with backlinks) and kb/sources/_index.md
from YAML frontmatter across the compiled AutoBench Knowledge Base.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
KB_ROOT = REPO_ROOT / "kb"


def parse_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"Missing YAML frontmatter in {path.relative_to(REPO_ROOT)}")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError(f"Unclosed YAML frontmatter in {path.relative_to(REPO_ROOT)}")
    meta = yaml.safe_load(parts[0][4:])
    if not isinstance(meta, dict):
        raise ValueError(f"Invalid YAML frontmatter object in {path.relative_to(REPO_ROOT)}")
    return meta, parts[1]


def collect_kb_objects() -> dict[str, list[dict[str, Any]]]:
    buckets: dict[str, list[dict[str, Any]]] = {
        "SourceCard": [],
        "JudgePattern": [],
        "BuilderPattern": [],
        "ResearchSynthesis": [],
    }
    scan_dirs = [
        KB_ROOT / "sources",
        KB_ROOT / "judge-kb",
        KB_ROOT / "builder-kb",
        KB_ROOT / "research",
    ]
    for base in scan_dirs:
        if not base.exists():
            continue
        for md_path in sorted(base.rglob("*.md")):
            if md_path.name == "_index.md":
                continue
            meta, _ = parse_frontmatter(md_path)
            obj_type = meta.get("object_type")
            if obj_type not in buckets:
                raise ValueError(f"Unknown object_type {obj_type!r} in {md_path.relative_to(REPO_ROOT)}")
            entry = dict(meta)
            entry["path"] = md_path.relative_to(REPO_ROOT).as_posix()
            buckets[obj_type].append(entry)
    return buckets


def build_index_payload(buckets: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    sources = sorted(buckets["SourceCard"], key=lambda x: x["id"])
    judge_patterns = sorted(
        buckets["JudgePattern"],
        key=lambda x: (x.get("dimension", ""), -float(x.get("weight", 0.0)), x["id"]),
    )
    builder_patterns = sorted(
        buckets["BuilderPattern"],
        key=lambda x: (x.get("stage", ""), -float(x.get("weight", 0.0)), x["id"]),
    )
    research = sorted(buckets["ResearchSynthesis"], key=lambda x: x["path"])

    backlinks: dict[str, dict[str, list[str]]] = defaultdict(lambda: {"judge_patterns": [], "builder_patterns": []})
    for jp in judge_patterns:
        for src_id in jp.get("sources", []) or []:
            backlinks[src_id]["judge_patterns"].append(jp["id"])
    for bp in builder_patterns:
        for src_id in bp.get("sources", []) or []:
            backlinks[src_id]["builder_patterns"].append(bp["id"])

    domain_counts = Counter()
    evidence_counts = Counter()
    target_counts = Counter()
    for s in sources:
        for d in s.get("domains", []) or []:
            domain_counts[d] += 1
        evidence_counts[s.get("evidence_level", "unknown")] += 1
        for t in s.get("kb_target", []) or []:
            target_counts[t] += 1

    judge_dim_counts = Counter(jp.get("dimension", "unknown") for jp in judge_patterns)
    builder_stage_counts = Counter(bp.get("stage", "unknown") for bp in builder_patterns)

    return {
        "schema_version": "1.0.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": {
            "total_sources": len(sources),
            "total_judge_patterns": len(judge_patterns),
            "total_builder_patterns": len(builder_patterns),
            "total_research_syntheses": len(research),
            "sources_by_kb_target": dict(sorted(target_counts.items())),
            "sources_by_domain": dict(sorted(domain_counts.items())),
            "sources_by_evidence_level": dict(sorted(evidence_counts.items())),
            "judge_patterns_by_dimension": dict(sorted(judge_dim_counts.items())),
            "builder_patterns_by_stage": dict(sorted(builder_stage_counts.items())),
        },
        "sources": sources,
        "judge_patterns": judge_patterns,
        "builder_patterns": builder_patterns,
        "research_syntheses": research,
        "backlinks": {k: v for k, v in sorted(backlinks.items())},
    }


def render_sources_index(sources: list[dict[str, Any]], backlinks: dict[str, dict[str, list[str]]]) -> str:
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in sources:
        cats = s.get("raw_categories") or ["uncategorized"]
        # Use primary (first) raw category for grouped listing; note multi-category tags inline
        by_cat[cats[0]].append(s)

    lines: list[str] = [
        "# Sources Index（36 项文献与基准分层索引 · Layer 1）",
        "",
        "> **给 Agent 的导航说明**：本页汇总全部已编译的 `SourceCard`（覆盖 `Benchmark-Collection/` 全部 36 项独立工作）。请先根据 `KB 定向（Judge / Builder / Meta）`、`相关性评分 (J/B/R)` 与一行摘要筛选目标文献，再按需打开对应 `kb/sources/<slug>.md` 精读。",
        "",
        f"- **总计已编译文献**：**{len(sources)} 篇**",
        f"- **面向 Judge KB（含交叉）**：**{sum(1 for s in sources if 'judge' in (s.get('kb_target') or []))} 篇**",
        f"- **面向 Builder KB（含交叉）**：**{sum(1 for s in sources if 'builder' in (s.get('kb_target') or []))} 篇**",
        f"- **面向 Auto-Research 元方法（含交叉）**：**{sum(1 for s in sources if 'meta' in (s.get('kb_target') or []))} 篇**",
        "",
        "---",
        "",
        "## 一、高优先级核心读物速查（Relevance ≥ 4）",
        "",
        "### Judge 校准与评测核验核心（`judge ≥ 4`）",
        "",
    ]

    top_judge = sorted(
        [s for s in sources if (s.get("relevance_scores") or {}).get("judge", 0) >= 4],
        key=lambda x: (-x["relevance_scores"]["judge"], -x["relevance_scores"].get("builder", 0), x["id"]),
    )
    for s in top_judge:
        fname = Path(s["path"]).name
        scores = s["relevance_scores"]
        lines.append(
            f"- [**{s['short_name']}**](./{fname}) (`J:{scores['judge']} B:{scores['builder']} R:{scores['autoresearch']}`) — {s['one_liner']}"
        )

    lines.extend([
        "",
        "### Builder 造题与环境合成核心（`builder ≥ 4`）",
        "",
    ])
    top_builder = sorted(
        [s for s in sources if (s.get("relevance_scores") or {}).get("builder", 0) >= 4],
        key=lambda x: (-x["relevance_scores"]["builder"], -x["relevance_scores"].get("judge", 0), x["id"]),
    )
    for s in top_builder:
        fname = Path(s["path"]).name
        scores = s["relevance_scores"]
        lines.append(
            f"- [**{s['short_name']}**](./{fname}) (`J:{scores['judge']} B:{scores['builder']} R:{scores['autoresearch']}`) — {s['one_liner']}"
        )

    lines.extend([
        "",
        "### Auto-Research 与闭环演进核心（`autoresearch ≥ 4`）",
        "",
    ])
    top_ar = sorted(
        [s for s in sources if (s.get("relevance_scores") or {}).get("autoresearch", 0) >= 4],
        key=lambda x: (-x["relevance_scores"]["autoresearch"], x["id"]),
    )
    for s in top_ar:
        fname = Path(s["path"]).name
        scores = s["relevance_scores"]
        lines.append(
            f"- [**{s['short_name']}**](./{fname}) (`J:{scores['judge']} B:{scores['builder']} R:{scores['autoresearch']}`) — {s['one_liner']}"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 二、按原始调研方向全量目录",
        "",
    ])

    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: x["id"])
        lines.append(f"### {cat}")
        lines.append("")
        lines.append("| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |")
        lines.append("| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |")
        for s in items:
            fname = Path(s["path"]).name
            scores = s.get("relevance_scores") or {}
            jbr = f"{scores.get('judge','-')}/{scores.get('builder','-')}/{scores.get('autoresearch','-')}"
            targets = ", ".join(s.get("kb_target") or [])
            bl = backlinks.get(s["id"], {"judge_patterns": [], "builder_patterns": []})
            bl_str = f"J:{len(bl['judge_patterns'])} B:{len(bl['builder_patterns'])}"
            one_liner = str(s.get("one_liner", "")).replace("|", "\\|")
            short_name = str(s.get("short_name", s["title"])).replace("|", "\\|")
            lines.append(
                f"| [{short_name}](./{fname}) | `{s.get('source_type','')}` | `{targets}` | {jbr} | `{s.get('verification_paradigm','')}` | `{s.get('evidence_level','')}` | {bl_str} | {one_liner} |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build AutoBench KB machine index and sources index.")
    parser.add_argument("--write-sources-index", action="store_true", help="Also regenerate kb/sources/_index.md")
    args = parser.parse_args()

    buckets = collect_kb_objects()
    payload = build_index_payload(buckets)

    index_json_path = KB_ROOT / "index.json"
    index_json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {index_json_path.relative_to(REPO_ROOT)} ({payload['stats']})")

    if args.write_sources_index:
        sources_idx_path = KB_ROOT / "sources" / "_index.md"
        sources_idx_path.write_text(
            render_sources_index(payload["sources"], payload["backlinks"]),
            encoding="utf-8",
        )
        print(f"Wrote {sources_idx_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
