# Builder KB · 实验经验

[English](./README.md) | **中文**

每次完成一次 Benchmark 构建流程后，都在本目录新增一篇经验总结，记录本次有效策略、废题与环境踩坑及可复用要点。

- **命名规范**：英文主版 `<benchmark>_YYYY-MM-DD_<uid4>.md`（`<uid4>` 为 4 位随机小写字母或数字，如 `infra-bench_2026-12-10_a3f9.md`），可选中文副本 `<benchmark>_YYYY-MM-DD_<uid4>.zh.md`
- **撰写模板**：[TEMPLATE.md](./TEMPLATE.md) / [TEMPLATE.zh.md](./TEMPLATE.zh.md)（英文主版文末 `## 5. Cited Notes` 会自动计入 [RANKING.zh.md](../RANKING.zh.md)；初期调研综述 `kb-bootstrap_*` 不计入实战引用榜）
- **更新索引**：新增后在仓库根目录运行 `python3 scripts/build_index.py`

## 经验列表

- `2026-12-03` · [初期文献调研总结（Builder 视角）](./kb-bootstrap_2026-12-03_7f3a.zh.md)
