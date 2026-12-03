#!/usr/bin/env python3
"""Build root index.json and hierarchical Markdown indexes across:
- notes/_index.md
- judge-kb/_index.md (5 judge dimensions -> reading notes -> original links + experiences)
- builder-kb/_index.md (5 builder stages -> reading notes -> original links + experiences)
- judge-kb/experiences/_index.md & builder-kb/experiences/_index.md
- auto-research/_index.md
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

JUDGE_DIM_META = [
    ("question", "1. 题目真实性与反泄漏（`question`）", "关注题目是否源自真实工作流、是否存在提示/答案泄漏或闭卷记忆捷径。"),
    ("rubric", "2. Rubric 细则与评分设计（`rubric`）", "关注原子评分项、硬熔断、返工负权、价值加权以及代码/Agent/模型混合判分路由。"),
    ("solvability", "3. 可解性与真值核验（`solvability`）", "关注参考解准入、证据/要点完备性以及等价解防误杀。"),
    ("rule-based-quality", "4. 规则质量、沙箱隔离与反作弊（`rule-based-quality`）", "关注测试变异检测、容器物理隔离、计时反作弊、防漂移与基建异常分离。"),
    ("calibration", "5. Judge 校准与人类偏好对齐（`calibration`）", "关注分歧主动采样、实现/效果双检验、双序一致率、冻结隔离与去偏治理。"),
]

BUILDER_STAGE_META = [
    ("task-framing", "1. 任务提炼与规格建模（`task-framing`）", "关注从真实轨迹/工单挖题、蓝图配额、Grounding 语料与结构化造题流程。"),
    ("env-runtime", "2. 沙箱环境、运行时与快照（`env-runtime`）", "关注单一真值源派生、Harbor/Docker/OCI 封装、上下文隔离与静态快照。"),
    ("ground-truth", "3. 参考答案与真值构造（`ground-truth`）", "关注公式/程序 Oracle 逆向设题、多源信息差与交叉池化核验。"),
    ("difficulty-scaling", "4. 难度爬坡与抗饱和设计（`difficulty-scaling`）", "关注连续物理上界、预算差、旧基准重铸与效率/严格全对指标。"),
    ("probe-filtering", "5. 行为探针与筛选防过拟合（`probe-filtering`）", "关注多基线行为探针分桶、对抗排雷、IRT 稀疏选点与 Held-Out 防过拟合。"),
]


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
    label_map = [
        ("paper", "论文"),
        ("code", "代码"),
        ("blog", "博客"),
        ("dataset", "数据"),
        ("social", "帖子"),
    ]
    for k, label in label_map:
        u = str(urls.get(k) or "").strip()
        if u and u.startswith(("http://", "https://")):
            parts.append(f"[{label}]({u})")
    return " · ".join(parts) if parts else "-"


def collect_objects() -> dict[str, list[dict[str, Any]]]:
    buckets: dict[str, list[dict[str, Any]]] = {
        "ReadingNote": [],
        "ExperienceSummary": [],
        "ResearchSynthesis": [],
    }
    scan_dirs = [
        REPO_ROOT / "notes",
        REPO_ROOT / "judge-kb" / "experiences",
        REPO_ROOT / "builder-kb" / "experiences",
        REPO_ROOT / "auto-research",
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


def build_payload(buckets: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    notes = sorted(buckets["ReadingNote"], key=lambda x: x["id"])
    experiences = sorted(
        buckets["ExperienceSummary"],
        key=lambda x: (str(x.get("date", "")), x["path"]),
        reverse=True,
    )
    auto_research = sorted(
        buckets["ResearchSynthesis"],
        key=lambda x: (str(x.get("last_updated", "")), x["path"]),
        reverse=True,
    )

    judge_by_dim: dict[str, list[str]] = {k: [] for k, _, _ in JUDGE_DIM_META}
    builder_by_stage: dict[str, list[str]] = {k: [] for k, _, _ in BUILDER_STAGE_META}
    domain_counts = Counter()
    evidence_counts = Counter()
    target_counts = Counter()

    for n in notes:
        for d in n.get("judge_dimensions") or []:
            if d in judge_by_dim:
                judge_by_dim[d].append(n["id"])
        for st in n.get("builder_stages") or []:
            if st in builder_by_stage:
                builder_by_stage[st].append(n["id"])
        for dom in n.get("domains") or []:
            domain_counts[dom] += 1
        evidence_counts[n.get("evidence_level", "unknown")] += 1
        for t in n.get("kb_target") or []:
            target_counts[t] += 1

    return {
        "schema_version": "3.0.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": {
            "total_notes": len(notes),
            "total_judge_experiences": sum(1 for e in experiences if e.get("kb_type") == "judge"),
            "total_builder_experiences": sum(1 for e in experiences if e.get("kb_type") == "builder"),
            "total_auto_research_notes": len(auto_research),
            "notes_by_kb_target": dict(sorted(target_counts.items())),
            "notes_by_domain": dict(sorted(domain_counts.items())),
            "notes_by_evidence_level": dict(sorted(evidence_counts.items())),
            "judge_index_counts": {k: len(v) for k, v in judge_by_dim.items()},
            "builder_index_counts": {k: len(v) for k, v in builder_by_stage.items()},
        },
        "judge_index": judge_by_dim,
        "builder_index": builder_by_stage,
        "notes": notes,
        "experiences": experiences,
        "auto_research": auto_research,
    }


def render_notes_index(notes: list[dict[str, Any]]) -> str:
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        cats = n.get("raw_categories") or ["uncategorized"]
        by_cat[cats[0]].append(n)

    lines: list[str] = [
        "# Reading Notes Index（逐篇阅读笔记总索引 · Layer 2）",
        "",
        "> 对应 [`Material-Collection/`](../Material-Collection/README.md) 中全部去重工作的逐篇精读笔记。每行均直接链接至阅读笔记与原始外链。",
        "",
        f"- **总计**：**{len(notes)} 篇**（一手核验 {sum(1 for n in notes if n.get('evidence_level')=='verified-primary')} 篇，受限标注 {sum(1 for n in notes if n.get('evidence_level')!='verified-primary')} 篇）",
        "- **按主题索引**：[`judge-kb/_index.md`](../judge-kb/_index.md) · [`builder-kb/_index.md`](../builder-kb/_index.md) · [`auto-research/_index.md`](../auto-research/_index.md)",
        "",
    ]

    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: x["id"])
        lines.append(f"## {cat}")
        lines.append("")
        lines.append("| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |")
        lines.append("| :--- | :--- | :--- | :---: | :---: | :--- |")
        for n in items:
            fname = Path(n["path"]).name
            sc = n.get("relevance_scores") or {}
            jbr = f"{sc.get('judge','-')}/{sc.get('builder','-')}/{sc.get('autoresearch','-')}"
            targets = ", ".join(n.get("kb_target") or [])
            links = format_primary_links(n.get("primary_urls"))
            short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
            one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
            lines.append(
                f"| [{short_name}](./{fname}) | {links} | `{targets}` | {jbr} | `{n.get('evidence_level','')}` | {one_liner} |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_experiences_index(kb_type: str, experiences: list[dict[str, Any]]) -> str:
    subset = [e for e in experiences if e.get("kb_type") == kb_type]
    label = "Judge KB" if kb_type == "judge" else "Builder KB"
    action = "完成一次 Benchmark 评测或 Judge 校准" if kb_type == "judge" else "构建完一个新的 Benchmark"
    lines = [
        f"# {label} 实战经验总结（`experiences/`）",
        "",
        f"> 每次{action}后，在此目录新增一篇以日期为后缀的经验总结（`<benchmark-or-topic>_YYYY-MM-DD.md`），模板见 [`TEMPLATE.md`](./TEMPLATE.md)。",
        "",
        "| 日期 | 经验总结 | 主题 / Benchmark | 适用领域 |",
        "| :---: | :--- | :--- | :--- |",
    ]
    for e in subset:
        fname = Path(e["path"]).name
        title_safe = str(e.get("title", fname)).replace("|", "\\|")
        domains = ", ".join(e.get("domains") or [])
        lines.append(
            f"| `{e.get('date', '')}` | [{title_safe}](./{fname}) | `{e.get('benchmark_or_topic', '')}` | `{domains}` |"
        )
    lines.append("")
    return "\n".join(lines)


def render_judge_kb_index(notes: list[dict[str, Any]], experiences: list[dict[str, Any]]) -> str:
    j_exps = [e for e in experiences if e.get("kb_type") == "judge"]
    lines = [
        "# Judge KB（评判与校准分级索引）",
        "",
        "> 本目录服务 Benchmark 评测、核验、反作弊与 Judge 校准。上部记录按时间后缀持续积累的**实战经验总结（`experiences/`）**；下部为**按 5 个评判主题组织的文献分级索引**，直接指向对应阅读笔记（`notes/`）与原始材料链接。",
        "",
        "---",
        "",
        "## 一、实战经验总结（按时间倒序）",
        "",
        "- 完整列表与模板：[`experiences/_index.md`](./experiences/_index.md) · [`experiences/TEMPLATE.md`](./experiences/TEMPLATE.md)",
        "",
    ]
    for e in j_exps:
        fname = Path(e["path"]).name
        lines.append(f"- **`{e.get('date','')}`** · [{e['title']}](./experiences/{fname})")

    lines.extend([
        "",
        "---",
        "",
        "## 二、按评判主题分级索引（主题 → 阅读笔记 → 原始链接）",
        "",
    ])

    for dim_key, heading, desc in JUDGE_DIM_META:
        matched = [
            n for n in notes
            if dim_key in (n.get("judge_dimensions") or [])
        ]
        matched.sort(key=lambda x: (-(x.get("relevance_scores") or {}).get("judge", 0), x["id"]))
        lines.append(f"### {heading}")
        lines.append(f"> {desc}（共 {len(matched)} 篇）")
        lines.append("")
        lines.append("| 论文 / 工作（阅读笔记） | 原始链接 | Judge 相关性 | 原始归类 | 核心要点 |")
        lines.append("| :--- | :--- | :---: | :--- | :--- |")
        for n in matched:
            fname = Path(n["path"]).name
            short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
            links = format_primary_links(n.get("primary_urls"))
            j_score = (n.get("relevance_scores") or {}).get("judge", "-")
            cat = (n.get("raw_categories") or [""])[0]
            cat_link = f"[{cat}](../Material-Collection/{cat}.md)" if cat else "-"
            one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
            lines.append(f"| [{short_name}](../notes/{fname}) | {links} | {j_score}/5 | {cat_link} | {one_liner} |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_builder_kb_index(notes: list[dict[str, Any]], experiences: list[dict[str, Any]]) -> str:
    b_exps = [e for e in experiences if e.get("kb_type") == "builder"]
    lines = [
        "# Builder KB（造题与环境合成分级索引）",
        "",
        "> 本目录服务 Benchmark 题目构建、沙箱环境合成、真值设计、难度加压与探针筛选。上部记录每次造完 Benchmark 后按时间后缀追加的**实战经验总结（`experiences/`）**；下部为**按 5 个造题阶段组织的文献分级索引**，直接指向对应阅读笔记（`notes/`）与原始材料链接。",
        "",
        "---",
        "",
        "## 一、实战经验总结（按时间倒序）",
        "",
        "- 完整列表与模板：[`experiences/_index.md`](./experiences/_index.md) · [`experiences/TEMPLATE.md`](./experiences/TEMPLATE.md)",
        "",
    ]
    for e in b_exps:
        fname = Path(e["path"]).name
        lines.append(f"- **`{e.get('date','')}`** · [{e['title']}](./experiences/{fname})")

    lines.extend([
        "",
        "---",
        "",
        "## 二、按造题阶段分级索引（阶段 → 阅读笔记 → 原始链接）",
        "",
    ])

    for st_key, heading, desc in BUILDER_STAGE_META:
        matched = [
            n for n in notes
            if st_key in (n.get("builder_stages") or [])
        ]
        matched.sort(key=lambda x: (-(x.get("relevance_scores") or {}).get("builder", 0), x["id"]))
        lines.append(f"### {heading}")
        lines.append(f"> {desc}（共 {len(matched)} 篇）")
        lines.append("")
        lines.append("| 论文 / 工作（阅读笔记） | 原始链接 | Builder 相关性 | 原始归类 | 核心要点 |")
        lines.append("| :--- | :--- | :---: | :--- | :--- |")
        for n in matched:
            fname = Path(n["path"]).name
            short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
            links = format_primary_links(n.get("primary_urls"))
            b_score = (n.get("relevance_scores") or {}).get("builder", "-")
            cat = (n.get("raw_categories") or [""])[0]
            cat_link = f"[{cat}](../Material-Collection/{cat}.md)" if cat else "-"
            one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
            lines.append(f"| [{short_name}](../notes/{fname}) | {links} | {b_score}/5 | {cat_link} | {one_liner} |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_auto_research_index(auto_research: list[dict[str, Any]], notes: list[dict[str, Any]]) -> str:
    ar_notes = sorted(
        [n for n in notes if (n.get("relevance_scores") or {}).get("autoresearch", 0) >= 4],
        key=lambda x: (-(x.get("relevance_scores") or {}).get("autoresearch", 0), x["id"]),
    )
    lines = [
        "# Auto-Research 笔记索引",
        "",
        "> 沉淀阶段性的跨文献 Auto-Research 综合笔记（文件名以日期为后缀），并索引 Auto-Research 核心相关论文笔记。",
        "",
        "## 一、阶段性 Auto-Research 综合笔记",
        "",
        "| 日期 | 笔记 | 类型 | 覆盖文献数 |",
        "| :---: | :--- | :---: | :---: |",
    ]
    for r in auto_research:
        fname = Path(r["path"]).name
        title_safe = str(r.get("title", fname)).replace("|", "\\|")
        lines.append(
            f"| `{r.get('last_updated', '')}` | [{title_safe}](./{fname}) | `{r.get('research_type', '')}` | {r.get('sources_covered', '-')} |"
        )

    lines.extend([
        "",
        "## 二、Auto-Research 高相关文献索引（`autoresearch ≥ 4`）",
        "",
        "| 论文 / 工作（阅读笔记） | 原始链接 | Auto-Research 相关性 | 核心要点 |",
        "| :--- | :--- | :---: | :--- |",
    ])
    for n in ar_notes:
        fname = Path(n["path"]).name
        short_name = str(n.get("short_name", n["title"])).replace("|", "\\|")
        links = format_primary_links(n.get("primary_urls"))
        r_score = (n.get("relevance_scores") or {}).get("autoresearch", "-")
        one_liner = str(n.get("one_liner", "")).replace("|", "\\|")
        lines.append(f"| [{short_name}](../notes/{fname}) | {links} | {r_score}/5 | {one_liner} |")

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build index.json and hierarchical Markdown indexes.")
    parser.add_argument("--write-indexes", action="store_true", help="Regenerate all _index.md files")
    args = parser.parse_args()

    buckets = collect_objects()
    payload = build_payload(buckets)

    (REPO_ROOT / "index.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote index.json ({payload['stats']})")

    if args.write_indexes:
        (REPO_ROOT / "notes" / "_index.md").write_text(render_notes_index(payload["notes"]), encoding="utf-8")
        (REPO_ROOT / "judge-kb" / "_index.md").write_text(
            render_judge_kb_index(payload["notes"], payload["experiences"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "_index.md").write_text(
            render_builder_kb_index(payload["notes"], payload["experiences"]), encoding="utf-8"
        )
        (REPO_ROOT / "judge-kb" / "experiences" / "_index.md").write_text(
            render_experiences_index("judge", payload["experiences"]), encoding="utf-8"
        )
        (REPO_ROOT / "builder-kb" / "experiences" / "_index.md").write_text(
            render_experiences_index("builder", payload["experiences"]), encoding="utf-8"
        )
        (REPO_ROOT / "auto-research" / "_index.md").write_text(
            render_auto_research_index(payload["auto_research"], payload["notes"]), encoding="utf-8"
        )
        print("Wrote all hierarchical _index.md files cleanly.")


if __name__ == "__main__":
    main()
