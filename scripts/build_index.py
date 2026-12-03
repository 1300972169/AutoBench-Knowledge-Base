#!/usr/bin/env python3
"""Build root index.json and folder README.md indexes for judge-kb/ and builder-kb/."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent

KNOWN_JUDGE_TOPICS: dict[str, str] = {
    "question": "题目真实性与反泄漏",
    "rubric": "Rubric 与评分设计",
    "solvability": "可解性与真值核验",
    "rule-based-quality": "规则质量、隔离与反作弊",
    "calibration": "Judge 校准与人类偏好对齐",
}

KNOWN_BUILDER_TOPICS: dict[str, str] = {
    "task-framing": "任务提炼与规格设计",
    "env-runtime": "沙箱环境与运行时",
    "ground-truth": "参考答案与真值构造",
    "difficulty-scaling": "难度设计与抗饱和",
    "probe-filtering": "行为探针与筛选",
}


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


def format_links(urls: dict[str, Any] | None) -> str:
    if not urls:
        return ""
    parts = []
    for k, label in [("paper", "论文"), ("code", "代码"), ("blog", "博客"), ("dataset", "数据"), ("social", "原帖")]:
        u = str(urls.get(k) or "").strip()
        if u and u.startswith(("http://", "https://")):
            parts.append(f"[{label}]({u})")
    return " · ".join(parts)


def get_primary_topic(meta: dict[str, Any], kb_type: str) -> str:
    key = "primary_dimension" if kb_type == "judge" else "primary_stage"
    val = meta.get("primary_topic") or meta.get(key) or "general"
    return str(val).strip()


def get_all_topics(meta: dict[str, Any], kb_type: str) -> list[str]:
    key = "judge_dimensions" if kb_type == "judge" else "builder_stages"
    pt = get_primary_topic(meta, kb_type)
    raw = list(meta.get("topics") or meta.get(key) or [])
    result = [str(t).strip() for t in raw if str(t).strip()]
    if pt and pt not in result:
        result.insert(0, pt)
    return result


def scan_kb(kb_dir: Path, kb_type: str) -> dict[str, Any]:
    notes = []
    for p in sorted((kb_dir / "notes").glob("*.md")):
        if p.name == "README.md":
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        notes.append(meta)

    ar_notes = []
    for p in sorted((kb_dir / "auto-research").glob("*.md")):
        if p.name in ("README.md", "TEMPLATE.md"):
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        ar_notes.append(meta)
    ar_notes.sort(key=lambda x: (str(x.get("date", "")), x["path"]), reverse=True)

    primary_map: dict[str, list[str]] = defaultdict(list)
    all_map: dict[str, list[str]] = defaultdict(list)
    for n in notes:
        pt = get_primary_topic(n, kb_type)
        primary_map[pt].append(n["id"])
        for t in get_all_topics(n, kb_type):
            all_map[t].append(n["id"])

    return {
        "notes": notes,
        "auto_research": ar_notes,
        "index_by_primary_topic": dict(primary_map),
        "index_by_all_topics": dict(all_map),
    }


def ordered_topics(keys: set[str], known: dict[str, str]) -> list[str]:
    return [k for k in known if k in keys] + sorted(k for k in keys if k not in known)


def render_kb_readme(kb_type: str, kb_data: dict[str, Any]) -> str:
    notes = kb_data["notes"]
    ar_notes = kb_data["auto_research"]
    is_judge = kb_type == "judge"

    title = "Judge KB" if is_judge else "Builder KB"
    subtitle = (
        "评测、核验、反作弊与 Judge 校准相关文献和实战经验。"
        if is_judge
        else "任务设计、环境合成、真值构造与筛选相关文献和实战经验。"
    )
    known = KNOWN_JUDGE_TOPICS if is_judge else KNOWN_BUILDER_TOPICS

    lines = [
        f"# {title}",
        "",
        subtitle,
        "",
        "## Auto-Research 与实战总结",
        "",
    ]
    for a in ar_notes:
        fname = Path(a["path"]).name
        lines.append(f"- `{a.get('date', '')}` · [{a['title']}](./auto-research/{fname})")
    lines.extend([
        "",
        "全部记录见 [auto-research/](./auto-research/README.md)，新增总结参考 [TEMPLATE.md](./auto-research/TEMPLATE.md)。",
        "",
        "---",
        "",
        "## 文献笔记索引",
        "",
        f"共 {len(notes)} 篇，按主题归类；按原始调研方向查看见 [notes/](./notes/README.md)。",
        "",
    ])

    topic_keys = ordered_topics(set(kb_data["index_by_primary_topic"].keys()), known)
    for key in topic_keys:
        matched = [n for n in notes if get_primary_topic(n, kb_type) == key]
        matched.sort(key=lambda x: (-int(x.get("relevance", 0)), x["short_name"].lower()))
        heading = known.get(key, key)
        lines.append(f"### {heading}")
        lines.append("")
        for n in matched:
            fname = Path(n["path"]).name
            short_name = n.get("short_name", n["title"])
            ext = format_links(n.get("primary_urls"))
            ext_part = f"（{ext}）" if ext else ""
            lines.append(f"- **[{short_name}](./notes/{fname})**{ext_part} — {n['one_liner']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_ar_readme(kb_type: str, ar_notes: list[dict[str, Any]]) -> str:
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    lines = [
        f"# {label} · Auto-Research 总结",
        "",
        "按时间倒序记录历次构建与评测复盘，新增文件命名格式为 `<name>_YYYY-MM-DD.md`，模板见 [TEMPLATE.md](./TEMPLATE.md)。",
        "",
    ]
    for a in ar_notes:
        fname = Path(a["path"]).name
        lines.append(f"- `{a.get('date', '')}` · [{a.get('title', fname)}](./{fname})")
    lines.append("")
    return "\n".join(lines)


def render_kb_notes_readme(kb_type: str, notes: list[dict[str, Any]]) -> str:
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        cats = n.get("raw_categories") or ["其他"]
        by_cat[cats[0]].append(n)

    lines = [
        f"# {label} · 文献笔记目录",
        "",
        f"共 {len(notes)} 篇，按原始调研方向排列；按主题浏览见 [上一级索引](../README.md)。",
        "",
    ]
    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: (-int(x.get("relevance", 0)), x["short_name"].lower()))
        cat_md = f"../../Material-Collection/{cat}.md"
        lines.append(f"## [{cat}]({cat_md})")
        lines.append("")
        for n in items:
            fname = Path(n["path"]).name
            short_name = n.get("short_name", n["title"])
            ext = format_links(n.get("primary_urls"))
            ext_part = f"（{ext}）" if ext else ""
            lines.append(f"- **[{short_name}](./{fname})**{ext_part} — {n['one_liner']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build root index.json and folder README.md indexes.")
    parser.add_argument("--write-indexes", action="store_true", help="Regenerate all folder README.md indexes")
    args = parser.parse_args()

    judge_data = scan_kb(REPO_ROOT / "judge-kb", "judge")
    builder_data = scan_kb(REPO_ROOT / "builder-kb", "builder")

    unique_sources = {n["source_id"] for n in judge_data["notes"]} | {n["source_id"] for n in builder_data["notes"]}
    payload = {
        "schema_version": "4.3.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": {
            "unique_works_covered": len(unique_sources),
            "judge_notes": len(judge_data["notes"]),
            "judge_auto_research": len(judge_data["auto_research"]),
            "builder_notes": len(builder_data["notes"]),
            "builder_auto_research": len(builder_data["auto_research"]),
            "judge_topics": {k: len(v) for k, v in judge_data["index_by_primary_topic"].items()},
            "builder_topics": {k: len(v) for k, v in builder_data["index_by_primary_topic"].items()},
        },
        "judge_kb": judge_data,
        "builder_kb": builder_data,
    }

    (REPO_ROOT / "index.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote index.json ({payload['stats']})")

    if args.write_indexes:
        (REPO_ROOT / "judge-kb" / "README.md").write_text(render_kb_readme("judge", judge_data), encoding="utf-8")
        (REPO_ROOT / "judge-kb" / "auto-research" / "README.md").write_text(
            render_ar_readme("judge", judge_data["auto_research"]), encoding="utf-8"
        )
        (REPO_ROOT / "judge-kb" / "notes" / "README.md").write_text(
            render_kb_notes_readme("judge", judge_data["notes"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "README.md").write_text(render_kb_readme("builder", builder_data), encoding="utf-8")
        (REPO_ROOT / "builder-kb" / "auto-research" / "README.md").write_text(
            render_ar_readme("builder", builder_data["auto_research"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "notes" / "README.md").write_text(
            render_kb_notes_readme("builder", builder_data["notes"]), encoding="utf-8"
        )
        print("Wrote folder README.md indexes for judge-kb/ and builder-kb/.")


if __name__ == "__main__":
    main()
