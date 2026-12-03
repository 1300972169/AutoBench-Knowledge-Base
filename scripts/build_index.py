#!/usr/bin/env python3
"""Build root index.json (with backlinks) and auto-generated _index.md files
for notes/, judge-kb/experiences/, and builder-kb/experiences/.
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
        "ReadingNote": [],
        "JudgePattern": [],
        "BuilderPattern": [],
        "ExperienceSummary": [],
        "ResearchSynthesis": [],
    }
    scan_dirs = [
        REPO_ROOT / "notes",
        REPO_ROOT / "judge-kb" / "core",
        REPO_ROOT / "judge-kb" / "experiences",
        REPO_ROOT / "builder-kb" / "core",
        REPO_ROOT / "builder-kb" / "experiences",
        REPO_ROOT / "research",
    ]
    for base in scan_dirs:
        if not base.exists():
            continue
        for md_path in sorted(base.rglob("*.md")):
            if md_path.name in ("_index.md", "TEMPLATE.md"):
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
    notes = sorted(buckets["ReadingNote"], key=lambda x: x["id"])
    judge_patterns = sorted(
        buckets["JudgePattern"],
        key=lambda x: (x.get("dimension", ""), -float(x.get("weight", 0.0)), x["id"]),
    )
    builder_patterns = sorted(
        buckets["BuilderPattern"],
        key=lambda x: (x.get("stage", ""), -float(x.get("weight", 0.0)), x["id"]),
    )
    experiences = sorted(
        buckets["ExperienceSummary"],
        key=lambda x: (str(x.get("date", "")), x["path"]),
        reverse=True,
    )
    research = sorted(buckets["ResearchSynthesis"], key=lambda x: x["path"])

    backlinks: dict[str, dict[str, list[str]]] = defaultdict(
        lambda: {"judge_patterns": [], "builder_patterns": [], "experiences": []}
    )
    for jp in judge_patterns:
        for src_id in jp.get("sources", []) or []:
            backlinks[src_id]["judge_patterns"].append(jp["id"])
    for bp in builder_patterns:
        for src_id in bp.get("sources", []) or []:
            backlinks[src_id]["builder_patterns"].append(bp["id"])
    for exp in experiences:
        for src_id in exp.get("sources", []) or []:
            backlinks[src_id]["experiences"].append(exp["id"])

    domain_counts = Counter()
    evidence_counts = Counter()
    target_counts = Counter()
    for n in notes:
        for d in n.get("domains", []) or []:
            domain_counts[d] += 1
        evidence_counts[n.get("evidence_level", "unknown")] += 1
        for t in n.get("kb_target", []) or []:
            target_counts[t] += 1

    return {
        "schema_version": "2.0.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": {
            "total_notes": len(notes),
            "total_judge_patterns": len(judge_patterns),
            "total_builder_patterns": len(builder_patterns),
            "total_judge_experiences": sum(1 for e in experiences if e.get("kb_type") == "judge"),
            "total_builder_experiences": sum(1 for e in experiences if e.get("kb_type") == "builder"),
            "total_research_syntheses": len(research),
            "notes_by_kb_target": dict(sorted(target_counts.items())),
            "notes_by_domain": dict(sorted(domain_counts.items())),
            "notes_by_evidence_level": dict(sorted(evidence_counts.items())),
            "judge_patterns_by_dimension": dict(sorted(Counter(jp.get("dimension", "") for jp in judge_patterns).items())),
            "builder_patterns_by_stage": dict(sorted(Counter(bp.get("stage", "") for bp in builder_patterns).items())),
        },
        "notes": notes,
        "judge_patterns": judge_patterns,
        "builder_patterns": builder_patterns,
        "experiences": experiences,
        "research_syntheses": research,
        "backlinks": {k: v for k, v in sorted(backlinks.items())},
    }


def render_notes_index(notes: list[dict[str, Any]], backlinks: dict[str, dict[str, list[str]]]) -> str:
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        cats = n.get("raw_categories") or ["uncategorized"]
        by_cat[cats[0]].append(n)

    lines: list[str] = [
        "# Reading Notes Index（逐篇阅读笔记索引 · Layer 2）",
        "",
        "> 本目录汇总 [`Material-Collection/`](../Material-Collection/README.md) 中全部去重工作的结构化阅读笔记。可先按 `KB 定向（Judge / Builder / Meta）`、相关性评分 `(J/B/R)` 与一行摘要筛选，再进入单篇笔记精读。",
        "",
        f"- **总计已整理笔记**：**{len(notes)} 篇**",
        f"- **对 Judge KB 有参考价值**：**{sum(1 for n in notes if 'judge' in (n.get('kb_target') or []))} 篇**",
        f"- **对 Builder KB 有参考价值**：**{sum(1 for n in notes if 'builder' in (n.get('kb_target') or []))} 篇**",
        f"- **涉及 Auto-Research 元方法**：**{sum(1 for n in notes if 'meta' in (n.get('kb_target') or []))} 篇**",
        "",
        "---",
        "",
        "## 一、高优先级核心读物速查（Relevance ≥ 4）",
        "",
        "### Judge 评测与校准高相关（`judge ≥ 4`）",
        "",
    ]
    for n in sorted(
        [x for x in notes if (x.get("relevance_scores") or {}).get("judge", 0) >= 4],
        key=lambda x: (-x["relevance_scores"]["judge"], -x["relevance_scores"].get("builder", 0), x["id"]),
    ):
        fname = Path(n["path"]).name
        sc = n["relevance_scores"]
        lines.append(f"- [**{n['short_name']}**](./{fname}) (`J:{sc['judge']} B:{sc['builder']} R:{sc['autoresearch']}`) — {n['one_liner']}")

    lines.extend(["", "### Builder 造题与环境合成高相关（`builder ≥ 4`）", ""])
    for n in sorted(
        [x for x in notes if (x.get("relevance_scores") or {}).get("builder", 0) >= 4],
        key=lambda x: (-x["relevance_scores"]["builder"], -x["relevance_scores"].get("judge", 0), x["id"]),
    ):
        fname = Path(n["path"]).name
        sc = n["relevance_scores"]
        lines.append(f"- [**{n['short_name']}**](./{fname}) (`J:{sc['judge']} B:{sc['builder']} R:{sc['autoresearch']}`) — {n['one_liner']}")

    lines.extend(["", "### Auto-Research 与闭环演进高相关（`autoresearch ≥ 4`）", ""])
    for n in sorted(
        [x for x in notes if (x.get("relevance_scores") or {}).get("autoresearch", 0) >= 4],
        key=lambda x: (-x["relevance_scores"]["autoresearch"], x["id"]),
    ):
        fname = Path(n["path"]).name
        sc = n["relevance_scores"]
        lines.append(f"- [**{n['short_name']}**](./{fname}) (`J:{sc['judge']} B:{sc['builder']} R:{sc['autoresearch']}`) — {n['one_liner']}")

    lines.extend(["", "---", "", "## 二、按原始材料分类全量目录", ""])
    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: x["id"])
        lines.append(f"### {cat}")
        lines.append("")
        lines.append("| 笔记入口 | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要 |")
        lines.append("| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |")
        for n in items:
            fname = Path(n["path"]).name
            sc = n.get("relevance_scores") or {}
            jbr = f"{sc.get('judge','-')}/{sc.get('builder','-')}/{sc.get('autoresearch','-')}"
            targets = ", ".join(n.get("kb_target") or [])
            bl = backlinks.get(n["id"], {"judge_patterns": [], "builder_patterns": [], "experiences": []})
            bl_str = f"J:{len(bl['judge_patterns'])} B:{len(bl['builder_patterns'])}"
            one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
            short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
            lines.append(
                f"| [{short_name}](./{fname}) | `{n.get('source_type','')}` | `{targets}` | {jbr} | `{n.get('verification_paradigm','')}` | `{n.get('evidence_level','')}` | {bl_str} | {one_liner} |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_experiences_index(kb_type: str, experiences: list[dict[str, Any]]) -> str:
    subset = [e for e in experiences if e.get("kb_type") == kb_type]
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    action_desc = "完成评测、校准或防作弊审计" if kb_type == "judge" else "完成一个新 Benchmark 的构造与验证"
    lines = [
        f"# {label} 实战经验总结时间线（`experiences/`）",
        "",
        f"> 每次{action_desc}后，在此目录新增一篇**以日期为后缀**的经验总结（`<benchmark-or-topic>_YYYY-MM-DD.md`），模板见 [`TEMPLATE.md`](./TEMPLATE.md)。新增后运行 `python3 scripts/build_index.py --write-indexes` 自动刷新本表。",
        "",
        "| 日期 | 经验总结 | 主题 / Benchmark | 适用领域 | 关联核心模式数 |",
        "| :---: | :--- | :--- | :--- | :---: |",
    ]
    for e in subset:
        fname = Path(e["path"]).name
        title_safe = str(e.get("title", fname)).replace("|", "\\|")
        domains = ", ".join(e.get("domains") or [])
        rel_cnt = len(e.get("related_patterns") or [])
        lines.append(
            f"| `{e.get('date', '')}` | [{title_safe}](./{fname}) | `{e.get('benchmark_or_topic', '')}` | `{domains}` | {rel_cnt} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build AutoBench KB index.json and layer _index.md files.")
    parser.add_argument("--write-indexes", action="store_true", help="Regenerate notes/_index.md and experiences/_index.md")
    args = parser.parse_args()

    buckets = collect_kb_objects()
    payload = build_index_payload(buckets)

    index_json_path = REPO_ROOT / "index.json"
    index_json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote index.json ({payload['stats']})")

    if args.write_indexes:
        (REPO_ROOT / "notes" / "_index.md").write_text(
            render_notes_index(payload["notes"], payload["backlinks"]), encoding="utf-8"
        )
        (REPO_ROOT / "judge-kb" / "experiences" / "_index.md").write_text(
            render_experiences_index("judge", payload["experiences"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "experiences" / "_index.md").write_text(
            render_experiences_index("builder", payload["experiences"]), encoding="utf-8"
        )
        print("Wrote notes/_index.md, judge-kb/experiences/_index.md, builder-kb/experiences/_index.md")


if __name__ == "__main__":
    main()
