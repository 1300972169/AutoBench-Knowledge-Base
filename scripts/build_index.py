#!/usr/bin/env python3
"""Build Markdown README.md indexes (by tag and category) and RANKING.md citation leaderboards."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent

LINK_LABELS: list[tuple[str, str]] = [
    ("paper", "论文"),
    ("code", "代码"),
    ("blog", "博客"),
    ("dataset", "数据"),
    ("social", "原帖"),
]

CITE_SECTION_RE = re.compile(r"^#{2,3}\s+(?:\d+[.、]\s*)?引用文献(?:\s*[（(][^）)]*[）)])?\s*$", re.M)
NEXT_H2_RE = re.compile(r"^##\s+", re.M)
NOTE_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\((?:\./)?\.\./notes/([a-zA-Z0-9._-]+\.md)(?:#[^)]*)?\)")


def parse_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError(f"Missing YAML frontmatter in {path.relative_to(REPO_ROOT)}")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError(f"Unclosed YAML frontmatter in {path.relative_to(REPO_ROOT)}")
    meta = yaml.safe_load(parts[0][4:])
    if not isinstance(meta, dict):
        raise ValueError(f"Invalid YAML frontmatter object in {path.relative_to(REPO_ROOT)}")
    return meta, parts[1]


def github_anchor(heading: str) -> str:
    """Compute GitHub-compatible Markdown heading anchor (matching github-slugger)."""
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    return slug.replace(" ", "-")


def clean_inline(text: Any) -> str:
    return " ".join(str(text or "").split())


def escape_cell(text: Any) -> str:
    return clean_inline(text).replace("|", "\\|")


def extract_cited_notes(body: str) -> set[str]:
    """Extract unique note filenames linked inside the bottom '## 引用文献' section."""
    m = CITE_SECTION_RE.search(body)
    if not m:
        return set()
    section = body[m.end():]
    nxt = NEXT_H2_RE.search(section)
    if nxt:
        section = section[:nxt.start()]
    cleaned = re.sub(r"```.*?```", "", section, flags=re.DOTALL)
    cleaned = re.sub(r"<!--.*?-->", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    return {match.group(1) for match in NOTE_LINK_RE.finditer(cleaned)}


def format_links(links: dict[str, Any] | None) -> str:
    if not links:
        return ""
    parts = []
    for k, label in LINK_LABELS:
        u = str(links.get(k) or "").strip()
        if u and u.startswith(("http://", "https://")):
            parts.append(f"[{label}]({u})")
    return " · ".join(parts)


def get_tags(meta: dict[str, Any]) -> list[str]:
    raw = meta.get("tags")
    if isinstance(raw, list):
        return [str(t).strip() for t in raw if str(t).strip()]
    if isinstance(raw, str) and raw.strip():
        return [raw.strip()]
    return ["未分类"]


def get_category(meta: dict[str, Any]) -> str:
    return str(meta.get("category") or "其他").strip()


def scan_kb(kb_dir: Path) -> dict[str, Any]:
    notes = []
    notes_by_fname: dict[str, dict[str, Any]] = {}
    for p in sorted((kb_dir / "notes").glob("*.md")):
        if p.name == "README.md":
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        meta["filename"] = p.name
        meta["tags"] = get_tags(meta)
        notes.append(meta)
        notes_by_fname[p.name] = meta

    exp_notes = []
    citations: dict[str, list[dict[str, Any]]] = defaultdict(list)
    counted_exps = 0
    for p in sorted((kb_dir / "experiences").glob("*.md")):
        if p.name in ("README.md", "TEMPLATE.md"):
            continue
        meta, body = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        meta["filename"] = p.name
        exp_notes.append(meta)

        if p.name.startswith("kb-bootstrap_"):
            continue
        counted_exps += 1
        for note_fname in sorted(extract_cited_notes(body)):
            if note_fname in notes_by_fname:
                citations[note_fname].append(meta)

    exp_notes.sort(key=lambda x: (str(x.get("date", "")), x["path"]), reverse=True)
    for cite_list in citations.values():
        cite_list.sort(key=lambda x: (str(x.get("date", "")), x["filename"]), reverse=True)

    by_tag: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        n["citation_count"] = len(citations.get(n["filename"], []))
        for tag in n["tags"]:
            by_tag[tag].append(n)

    return {
        "notes": notes,
        "notes_by_fname": notes_by_fname,
        "experiences": exp_notes,
        "by_tag": dict(by_tag),
        "citations": dict(citations),
        "counted_exps": counted_exps,
    }


def render_kb_readme(kb_type: str, kb_data: dict[str, Any]) -> str:
    notes = kb_data["notes"]
    exp_notes = kb_data["experiences"]
    by_tag: dict[str, list[dict[str, Any]]] = kb_data["by_tag"]
    is_judge = kb_type == "judge"

    title = "Judge KB" if is_judge else "Builder KB"
    subtitle = (
        "评测、核验、反作弊与 Judge 校准相关文献和实验经验。"
        if is_judge
        else "任务设计、环境合成、真值构造与筛选相关文献和实验经验。"
    )

    ordered_tags = sorted(by_tag.keys(), key=lambda t: (-len(by_tag[t]), t))
    nav_parts = [f"[{t}](#{github_anchor(t)}) ({len(by_tag[t])})" for t in ordered_tags]

    lines = [
        f"# {title}",
        "",
        subtitle,
        "",
        "## 实验经验",
        "",
    ]
    for e in exp_notes:
        fname = e["filename"]
        exp_title = clean_inline(e.get("title") or fname)
        lines.append(f"- `{e.get('date', '')}` · [{exp_title}](./experiences/{fname})")
    lines.extend([
        "",
        "全部记录与更新说明见 [experiences/](./experiences/README.md)，新增经验参考 [TEMPLATE.md](./experiences/TEMPLATE.md)。",
        "",
        "---",
        "",
        "## 文献笔记索引（按标签）",
        "",
        f"共 {len(notes)} 篇（同一篇笔记可挂多个标签）；按原始调研方向查看见 [notes/](./notes/README.md)，按实战引用查看见 [RANKING.md](./RANKING.md)。",
        "",
        "**标签导航**：" + " · ".join(nav_parts),
        "",
    ])

    for tag in ordered_tags:
        matched = sorted(
            by_tag[tag],
            key=lambda x: (-int(x.get("citation_count", 0)), str(x.get("short_name") or x.get("title") or x["filename"]).lower()),
        )
        lines.append(f"### {tag}")
        lines.append("")
        for n in matched:
            fname = n["filename"]
            short_name = clean_inline(n.get("short_name") or n.get("title") or fname)
            one_liner = clean_inline(n.get("one_liner"))
            ext = format_links(n.get("links"))
            ext_part = f"（{ext}）" if ext else ""
            c = int(n.get("citation_count", 0))
            cite_part = f" `[被引 {c} 次]`" if c > 0 else ""
            lines.append(f"- **[{short_name}](./notes/{fname})**{ext_part}{cite_part} — {one_liner}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_ranking_md(kb_type: str, kb_data: dict[str, Any]) -> str:
    is_judge = kb_type == "judge"
    label = "Judge KB" if is_judge else "Builder KB"
    citations: dict[str, list[dict[str, Any]]] = kb_data["citations"]
    notes_by_fname: dict[str, dict[str, Any]] = kb_data["notes_by_fname"]
    counted_exps: int = kb_data["counted_exps"]

    ranked = sorted(
        [(fname, exps) for fname, exps in citations.items() if exps],
        key=lambda item: (-len(item[1]), str(notes_by_fname[item[0]].get("short_name") or "").lower()),
    )

    lines = [
        f"# {label} · 文献引用排行",
        "",
        "按实战实验经验（`experiences/`）中底部 `## 引用文献` 列表的引用次数自动统计，同一篇实验记录对同一篇文献计 1 次（初期文献调研综述 `kb-bootstrap_*` 不计入）。返回总索引见 [README.md](./README.md)。",
        "",
    ]

    if not ranked:
        example = "- [EvalOpt](../notes/evalopt.md)" if is_judge else "- [EnvOpt](../notes/envopt.md)"
        lines.extend([
            "暂无实战引用记录。",
            "",
            f"在 `experiences/` 新增实验经验时，在文末 `## 引用文献` 下列出本次参考的笔记链接（如 `{example}`），运行 `python3 scripts/build_index.py` 即可自动生成并更新排行。",
            "",
        ])
        return "\n".join(lines)

    lines.extend([
        f"已统计 **{counted_exps}** 篇实战实验记录，共引用 **{len(ranked)}** 篇文献：",
        "",
        "| 排名 | 文献 | 标签 | 引用次数 | 引用来源 |",
        "| :---: | :--- | :--- | :---: | :--- |",
    ])

    for idx, (fname, exps) in enumerate(ranked, 1):
        note = notes_by_fname[fname]
        short_name = escape_cell(note.get("short_name") or note.get("title") or fname)
        tag_str = escape_cell("、".join(note.get("tags") or []))
        exp_links = "、".join(
            f"[{escape_cell(e.get('title') or e['filename'])} (`{e.get('date', '')}`)](./experiences/{e['filename']})"
            for e in exps
        )
        lines.append(f"| {idx} | **[{short_name}](./notes/{fname})** | {tag_str} | {len(exps)} | {exp_links} |")

    lines.append("")
    return "\n".join(lines)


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
        "- **命名规范**：`<benchmark>_YYYY-MM-DD_<uid4>.md`（`<uid4>` 为 4 位随机小写字母或数字，如 `infra-bench_2026-12-10_a3f9.md`）",
        "- **撰写模板**：[TEMPLATE.md](./TEMPLATE.md)（文末 `## 引用文献` 列出本次参考的笔记，会自动计入 [RANKING.md](../RANKING.md)；初期调研综述 `kb-bootstrap_*` 不计入实战引用榜）",
        "- **更新索引**：新增后在仓库根目录运行 `python3 scripts/build_index.py`",
        "",
        "## 经验列表",
        "",
    ]
    for e in exp_notes:
        fname = e["filename"]
        exp_title = clean_inline(e.get("title") or fname)
        lines.append(f"- `{e.get('date', '')}` · [{exp_title}](./{fname})")
    lines.append("")
    return "\n".join(lines)


def render_kb_notes_readme(kb_type: str, notes: list[dict[str, Any]]) -> str:
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        by_cat[get_category(n)].append(n)

    lines = [
        f"# {label} · 文献笔记目录",
        "",
        f"共 {len(notes)} 篇，按原始调研方向排列；按标签浏览见 [上一级索引](../README.md)。",
        "",
    ]
    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: str(x.get("short_name") or x.get("title") or x["filename"]).lower())
        cat_md = f"../../Material-Collection/{cat}.md"
        lines.append(f"## [{cat}]({cat_md})")
        lines.append("")
        for n in items:
            fname = n["filename"]
            short_name = clean_inline(n.get("short_name") or n.get("title") or fname)
            one_liner = clean_inline(n.get("one_liner"))
            ext = format_links(n.get("links"))
            ext_part = f"（{ext}）" if ext else ""
            lines.append(f"- **[{short_name}](./{fname})**{ext_part} — {one_liner}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    builder_data = scan_kb(REPO_ROOT / "builder-kb")
    judge_data = scan_kb(REPO_ROOT / "judge-kb")

    (REPO_ROOT / "builder-kb" / "README.md").write_text(render_kb_readme("builder", builder_data), encoding="utf-8")
    (REPO_ROOT / "builder-kb" / "RANKING.md").write_text(render_ranking_md("builder", builder_data), encoding="utf-8")
    (REPO_ROOT / "builder-kb" / "experiences" / "README.md").write_text(
        render_experiences_readme("builder", builder_data["experiences"]), encoding="utf-8"
    )
    (REPO_ROOT / "builder-kb" / "notes" / "README.md").write_text(
        render_kb_notes_readme("builder", builder_data["notes"]), encoding="utf-8"
    )

    (REPO_ROOT / "judge-kb" / "README.md").write_text(render_kb_readme("judge", judge_data), encoding="utf-8")
    (REPO_ROOT / "judge-kb" / "RANKING.md").write_text(render_ranking_md("judge", judge_data), encoding="utf-8")
    (REPO_ROOT / "judge-kb" / "experiences" / "README.md").write_text(
        render_experiences_readme("judge", judge_data["experiences"]), encoding="utf-8"
    )
    (REPO_ROOT / "judge-kb" / "notes" / "README.md").write_text(
        render_kb_notes_readme("judge", judge_data["notes"]), encoding="utf-8"
    )

    print(
        f"Updated Markdown indexes & rankings: builder-kb ({len(builder_data['notes'])} notes, {len(builder_data['by_tag'])} tags, {len(builder_data['experiences'])} experiences), "
        f"judge-kb ({len(judge_data['notes'])} notes, {len(judge_data['by_tag'])} tags, {len(judge_data['experiences'])} experiences)."
    )


if __name__ == "__main__":
    main()
