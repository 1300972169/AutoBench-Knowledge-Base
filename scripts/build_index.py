#!/usr/bin/env python3
"""Build root index.json and self-contained hierarchical indexes for judge-kb/ and builder-kb/.

Topics/categories are discovered dynamically from note frontmatter — no closed taxonomy required.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent

# Optional display titles/descriptions for existing slugs; any new slug is rendered automatically.
KNOWN_JUDGE_TOPICS: dict[str, tuple[str, str]] = {
    "question": ("题目真实性与反泄漏（`question`）", "题目是否源自真实工作流、是否存在提示/答案泄漏或闭卷记忆捷径。"),
    "rubric": ("Rubric 细则与评分设计（`rubric`）", "原子评分项、硬熔断、返工负权、价值加权以及代码/Agent/模型混合判分路由。"),
    "solvability": ("可解性与真值核验（`solvability`）", "参考解准入、证据/要点完备性以及等价解防误杀。"),
    "rule-based-quality": ("规则质量、沙箱隔离与反作弊（`rule-based-quality`）", "测试变异检测、容器物理隔离、计时反作弊、防漂移与基建异常分离。"),
    "calibration": ("Judge 校准与人类偏好对齐（`calibration`）", "分歧主动采样、实现/效果双检验、双序一致率、冻结隔离与去偏治理。"),
}

KNOWN_BUILDER_TOPICS: dict[str, tuple[str, str]] = {
    "task-framing": ("任务提炼与规格建模（`task-framing`）", "从真实轨迹/工单挖题、蓝图配额、Grounding 语料与结构化造题流程。"),
    "env-runtime": ("沙箱环境、运行时与快照（`env-runtime`）", "单一真值源派生、Harbor/Docker/OCI 封装、上下文隔离与静态快照。"),
    "ground-truth": ("参考答案与真值构造（`ground-truth`）", "公式/程序 Oracle 逆向设题、多源信息差与交叉池化核验。"),
    "difficulty-scaling": ("难度爬坡与抗饱和设计（`difficulty-scaling`）", "连续物理上界、预算差、旧基准重铸与效率/严格全对指标。"),
    "probe-filtering": ("行为探针与筛选防过拟合（`probe-filtering`）", "多基线行为探针分桶、对抗排雷、IRT 稀疏选点与 Held-Out 防过拟合。"),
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


def format_primary_links(urls: dict[str, Any] | None) -> str:
    if not urls:
        return "-"
    parts = []
    for k, label in [("paper", "论文"), ("code", "代码"), ("blog", "博客"), ("dataset", "数据"), ("social", "帖子")]:
        u = str(urls.get(k) or "").strip()
        if u and u.startswith(("http://", "https://")):
            parts.append(f"[{label}]({u})")
    return " · ".join(parts) if parts else "-"


def scan_kb(kb_dir: Path, kb_type: str) -> dict[str, Any]:
    notes = []
    for p in sorted((kb_dir / "notes").glob("*.md")):
        if p.name == "_index.md":
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        notes.append(meta)

    ar_notes = []
    for p in sorted((kb_dir / "auto-research").glob("*.md")):
        if p.name in ("_index.md", "TEMPLATE.md"):
            continue
        meta, _ = parse_frontmatter(p)
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        ar_notes.append(meta)
    ar_notes.sort(key=lambda x: (str(x.get("date", "")), x["path"]), reverse=True)

    primary_key = "primary_dimension" if kb_type == "judge" else "primary_stage"
    all_key = "judge_dimensions" if kb_type == "judge" else "builder_stages"

    primary_map: dict[str, list[str]] = defaultdict(list)
    all_map: dict[str, list[str]] = defaultdict(list)
    for n in notes:
        pt = str(n.get(primary_key) or "general").strip()
        primary_map[pt].append(n["id"])
        tags = list(n.get(all_key) or [])
        if pt not in tags:
            tags.insert(0, pt)
        for t in tags:
            t_str = str(t).strip()
            if t_str:
                all_map[t_str].append(n["id"])

    return {
        "notes": notes,
        "auto_research": ar_notes,
        "index_by_primary_topic": dict(primary_map),
        "index_by_all_topics": dict(all_map),
    }


def ordered_topics(keys: set[str], known: dict[str, tuple[str, str]]) -> list[str]:
    ordered = [k for k in known if k in keys]
    extras = sorted(k for k in keys if k not in known)
    return ordered + extras


def render_kb_index(kb_type: str, kb_data: dict[str, Any]) -> str:
    notes = kb_data["notes"]
    ar_notes = kb_data["auto_research"]
    is_judge = kb_type == "judge"
    title = "Judge KB（评判与校准知识库索引）" if is_judge else "Builder KB（造题与环境合成知识库索引）"
    intro = (
        "独立自包含的评判知识库：上部为按时间后缀持续追加的 **Auto-Research 与实战经验总结（`auto-research/`）**，下部为按主题组织的**分级文献索引**（主题可随后续探索自由新增），直达本库 [`notes/`](./notes/_index.md) 阅读笔记与原始材料链接。"
        if is_judge
        else "独立自包含的造题知识库：上部为按时间后缀持续追加的 **Auto-Research 与实战经验总结（`auto-research/`）**，下部为按主题组织的**分级文献索引**（主题可随后续探索自由新增），直达本库 [`notes/`](./notes/_index.md) 阅读笔记与原始材料链接。"
    )
    known = KNOWN_JUDGE_TOPICS if is_judge else KNOWN_BUILDER_TOPICS
    primary_key = "primary_dimension" if is_judge else "primary_stage"
    all_key = "judge_dimensions" if is_judge else "builder_stages"
    rel_col = "相关性"
    other_col = "关联标签"

    lines = [
        f"# {title}",
        "",
        f"> {intro}",
        "",
        "---",
        "",
        "## 一、Auto-Research 与实战经验总结（按时间倒序）",
        "",
        "- 完整时间线与模板：[`auto-research/_index.md`](./auto-research/_index.md) · [`auto-research/TEMPLATE.md`](./auto-research/TEMPLATE.md)",
        "",
    ]
    for a in ar_notes:
        fname = Path(a["path"]).name
        lines.append(f"- **`{a.get('date', '')}`** · [{a['title']}](./auto-research/{fname})")

    topic_keys = ordered_topics(set(kb_data["index_by_primary_topic"].keys()), known)
    lines.extend(["", "---", "", "## 二、按主题分级索引（主题 → 笔记 → 原始链接）", ""])
    lines.append(f"> 共收录 **{len(notes)} 篇**本库阅读笔记（按当前 {len(topic_keys)} 个主题动态分组，后续可在笔记 Frontmatter 中自由引入新主题；按原始方向浏览见 [`notes/_index.md`](./notes/_index.md)）。")
    lines.append("")

    for idx, key in enumerate(topic_keys, 1):
        matched = [n for n in notes if str(n.get(primary_key) or "general").strip() == key]
        matched.sort(key=lambda x: (-int(x.get("relevance", 0)), x["id"]))
        if key in known:
            heading, desc = known[key]
            lines.append(f"### {idx}. {heading}")
            lines.append(f"> {desc}（{len(matched)} 篇）")
        else:
            lines.append(f"### {idx}. `{key}`")
            lines.append(f"> 共 {len(matched)} 篇")
        lines.append("")
        lines.append(f"| 论文 / 工作（阅读笔记） | 原始链接 | {rel_col} | {other_col} | 原始归类 | 一句话摘要 |")
        lines.append("| :--- | :--- | :---: | :--- | :--- | :--- |")
        for n in matched:
            fname = Path(n["path"]).name
            short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
            links = format_primary_links(n.get("primary_urls"))
            rel_score = n.get("relevance", "-")
            others = [t for t in (n.get(all_key) or []) if t != key]
            others_str = ", ".join(f"`{t}`" for t in others) if others else "-"
            cat = (n.get("raw_categories") or [""])[0]
            cat_link = f"[{cat}](../Material-Collection/{cat}.md)" if cat else "-"
            one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
            lines.append(f"| [{short_name}](./notes/{fname}) | {links} | {rel_score}/5 | {others_str} | {cat_link} | {one_liner} |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_ar_index(kb_type: str, ar_notes: list[dict[str, Any]]) -> str:
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    action = "完成评测、校准或防作弊实验" if kb_type == "judge" else "构建完一个新 Benchmark"
    lines = [
        f"# {label} Auto-Research 与实战经验时间线",
        "",
        f"> 每次{action}后，在本目录新增一篇以日期为后缀的总结（`<benchmark-or-topic>_YYYY-MM-DD.md`），模板见 [`TEMPLATE.md`](./TEMPLATE.md)。",
        "",
        "| 日期 | 总结文档 | 主题 / Benchmark | 适用领域 |",
        "| :---: | :--- | :--- | :--- |",
    ]
    for a in ar_notes:
        fname = Path(a["path"]).name
        title_safe = str(a.get("title", fname)).replace("|", "\\|")
        domains = ", ".join(a.get("domains") or [])
        lines.append(f"| `{a.get('date', '')}` | [{title_safe}](./{fname}) | `{a.get('benchmark_or_topic', '')}` | `{domains}` |")
    lines.append("")
    return "\n".join(lines)


def render_kb_notes_index(kb_type: str, notes: list[dict[str, Any]]) -> str:
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        cats = n.get("raw_categories") or ["uncategorized"]
        by_cat[cats[0]].append(n)

    lines = [
        f"# {label} 阅读笔记全量目录（`notes/`）",
        "",
        f"> 本目录包含 {label} 视角的全部 **{len(notes)} 篇**阅读笔记（每篇含论文总览 + {label} 专项借鉴经验）。按主题检索请返回 [`../_index.md`](../_index.md)。",
        "",
    ]
    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: (-int(x.get("relevance", 0)), x["id"]))
        lines.append(f"## {cat}")
        lines.append("")
        lines.append("| 笔记 | 原始链接 | 相关性 | 证据等级 | 一句话摘要 |")
        lines.append("| :--- | :--- | :---: | :---: | :--- |")
        for n in items:
            fname = Path(n["path"]).name
            short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
            links = format_primary_links(n.get("primary_urls"))
            one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
            lines.append(f"| [{short_name}](./{fname}) | {links} | {n.get('relevance','-')}/5 | `{n.get('evidence_level','')}` | {one_liner} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build root index.json and self-contained Dual-KB indexes.")
    parser.add_argument("--write-indexes", action="store_true", help="Regenerate all _index.md files")
    args = parser.parse_args()

    judge_data = scan_kb(REPO_ROOT / "judge-kb", "judge")
    builder_data = scan_kb(REPO_ROOT / "builder-kb", "builder")

    unique_sources = {n["source_id"] for n in judge_data["notes"]} | {n["source_id"] for n in builder_data["notes"]}
    payload = {
        "schema_version": "4.1.0",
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
        (REPO_ROOT / "judge-kb" / "_index.md").write_text(render_kb_index("judge", judge_data), encoding="utf-8")
        (REPO_ROOT / "judge-kb" / "auto-research" / "_index.md").write_text(
            render_ar_index("judge", judge_data["auto_research"]), encoding="utf-8"
        )
        (REPO_ROOT / "judge-kb" / "notes" / "_index.md").write_text(
            render_kb_notes_index("judge", judge_data["notes"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "_index.md").write_text(render_kb_index("builder", builder_data), encoding="utf-8")
        (REPO_ROOT / "builder-kb" / "auto-research" / "_index.md").write_text(
            render_ar_index("builder", builder_data["auto_research"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "notes" / "_index.md").write_text(
            render_kb_notes_index("builder", builder_data["notes"]), encoding="utf-8"
        )
        print("Wrote all self-contained Dual-KB _index.md files cleanly.")


if __name__ == "__main__":
    main()
