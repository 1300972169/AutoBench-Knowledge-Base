#!/usr/bin/env python3
"""Build Markdown README.md indexes for builder-kb/ and judge-kb/ from YAML frontmatter."""

from __future__ import annotations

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


def scan_kb(kb_dir: Path, kb_type: str) -> dict[str, Any]:
    notes = []
    for p in sorted((kb_dir / "notes").glob("*.md")):
        if p.name == "README.md":
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        notes.append(meta)

    exp_notes = []
    for p in sorted((kb_dir / "experiences").glob("*.md")):
        if p.name in ("README.md", "TEMPLATE.md"):
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        exp_notes.append(meta)
    exp_notes.sort(key=lambda x: (str(x.get("date", "")), x["path"]), reverse=True)

    topics: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        topics[get_primary_topic(n, kb_type)].append(n)

    return {"notes": notes, "experiences": exp_notes, "topics": dict(topics)}


def ordered_topics(keys: set[str], known: dict[str, str]) -> list[str]:
    return [k for k in known if k in keys] + sorted(k for k in keys if k not in known)


def render_kb_readme(kb_type: str, kb_data: dict[str, Any]) -> str:
    notes = kb_data["notes"]
    exp_notes = kb_data["experiences"]
    is_judge = kb_type == "judge"

    title = "Judge KB" if is_judge else "Builder KB"
    subtitle = (
        "评测、核验、反作弊与 Judge 校准相关文献和实验经验。"
        if is_judge
        else "任务设计、环境合成、真值构造与筛选相关文献和实验经验。"
    )
    known = KNOWN_JUDGE_TOPICS if is_judge else KNOWN_BUILDER_TOPICS

    lines = [
        f"# {title}",
        "",
        subtitle,
        "",
        "## 实验经验",
        "",
    ]
    for e in exp_notes:
        fname = Path(e["path"]).name
        lines.append(f"- `{e.get('date', '')}` · [{e['title']}](./experiences/{fname})")
    lines.extend([
        "",
        "全部记录与更新说明见 [experiences/](./experiences/README.md)，新增经验参考 [TEMPLATE.md](./experiences/TEMPLATE.md)。",
        "",
        "---",
        "",
        "## 文献笔记索引",
        "",
        f"共 {len(notes)} 篇，按主题归类；按原始调研方向查看见 [notes/](./notes/README.md)。",
        "",
    ])

    for key in ordered_topics(set(kb_data["topics"].keys()), known):
        matched = sorted(kb_data["topics"][key], key=lambda x: (-int(x.get("relevance", 0)), x["short_name"].lower()))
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


def render_experiences_readme(kb_type: str, exp_notes: list[dict[str, Any]]) -> str:
    if kb_type == "builder":
        title = "Builder KB · 实验经验"
        intro = "每次完成一次 Benchmark 构建流程后，都在本目录新增一篇经验总结，记录本次有效策略、废题与环境踩坑及可复用要点。"
    else:
        title = "Judge KB · 实验经验"
        intro = "每次完成一次 Benchmark 评测或 Judge 校准流程后，都在本目录新增一篇经验总结，记录本次有效判准、拦截的作弊/误判案例及校准教训。"

    lines = [
        f"# {title}",
        "",
        intro,
        "",
        "- **命名规范**：`<benchmark-name>_YYYY-MM-DD_<4位UID>.md`（4 位小写字母或数字，如 `infra-bench_2026-12-10_a3f9.md`）",
        "- **撰写模板**：[TEMPLATE.md](./TEMPLATE.md)",
        "- **更新索引**：新增后在仓库根目录运行 `python3 scripts/build_index.py`",
        "",
        "## 经验列表",
        "",
    ]
    for e in exp_notes:
        fname = Path(e["path"]).name
        lines.append(f"- `{e.get('date', '')}` · [{e.get('title', fname)}](./{fname})")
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
    builder_data = scan_kb(REPO_ROOT / "builder-kb", "builder")
    judge_data = scan_kb(REPO_ROOT / "judge-kb", "judge")

    (REPO_ROOT / "builder-kb" / "README.md").write_text(render_kb_readme("builder", builder_data), encoding="utf-8")
    (REPO_ROOT / "builder-kb" / "experiences" / "README.md").write_text(
        render_experiences_readme("builder", builder_data["experiences"]), encoding="utf-8"
    )
    (REPO_ROOT / "builder-kb" / "notes" / "README.md").write_text(
        render_kb_notes_readme("builder", builder_data["notes"]), encoding="utf-8"
    )

    (REPO_ROOT / "judge-kb" / "README.md").write_text(render_kb_readme("judge", judge_data), encoding="utf-8")
    (REPO_ROOT / "judge-kb" / "experiences" / "README.md").write_text(
        render_experiences_readme("judge", judge_data["experiences"]), encoding="utf-8"
    )
    (REPO_ROOT / "judge-kb" / "notes" / "README.md").write_text(
        render_kb_notes_readme("judge", judge_data["notes"]), encoding="utf-8"
    )

    print(
        f"Updated Markdown indexes: builder-kb ({len(builder_data['notes'])} notes, {len(builder_data['experiences'])} experiences), "
        f"judge-kb ({len(judge_data['notes'])} notes, {len(judge_data['experiences'])} experiences)."
    )


if __name__ == "__main__":
    main()
