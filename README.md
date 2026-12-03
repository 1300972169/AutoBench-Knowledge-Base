# AutoBench Knowledge Base

**AutoBench（A System for Synthesizing High-Quality Benchmarks）** 的面向 Agent 分层动态双知识库。

本仓库同时服务两类读者：
- **人类研究者与贡献者**：通过 [`Benchmark-Collection/`](./Benchmark-Collection/) 提交并汇总各垂域高质量 Benchmark 与前沿论文 PR，或浏览 [`kb/research/`](./kb/research/_index.md) 查看跨文献 Auto-Research 综合报告与「Benchmark 大众点评」。
- **AutoBench 多智能体系统（`Creator` / `Builder` / `Judge` / `Editor` / `Auto-Research`）**：通过 [`AGENTS.md`](./AGENTS.md) 与 [`SCHEMA.md`](./SCHEMA.md) 按 **L0 → L1 → L2 → L3 渐进式披露** 导航，按角色精准检索 **`Judge KB`** 与 **`Builder KB`** 并在两阶段数据飞轮中持续演化知识权重。

---

## 仓库分层架构（Karpathy LLM Wiki × Capacities Object Graph × Dual KB）

```text
AutoBench-Knowledge-Base/
├── README.md                  # 仓库全景说明（你在这里）
├── AGENTS.md                  # [L0] Agent 启动契约与按角色路由规则
├── SCHEMA.md                  # [L0] 对象 Schema、Judge vs Builder 切分边界与操作协议
├── kb/                        # Agent 编译与持续演化的核心知识库层
│   ├── INDEX.md               # [L1] 全库总索引与导航地图
│   ├── index.json             # [L1] 由 YAML Frontmatter 自动编译的机器可查目录（含反向引用）
│   ├── log.md                 # [L1] 追加式演化审计日志（Ingest / Synthesize / Evolve / Lint）
│   ├── sources/               # [L2] 36 项文献/项目的 Agent 精读卡片（SourceCard）
│   ├── judge-kb/              # [L2] 双知识库 #1：评判准则、防作弊与校准模式（JudgePattern × 12）
│   ├── builder-kb/            # [L2] 双知识库 #2：造题方法、环境合成与探针过滤（BuilderPattern × 12）
│   └── research/              # [L2] 初步 Auto-Research 综合报告（闭环引擎 / 双库范式 / 大众点评 / 假设 H1–H6）
├── Benchmark-Collection/      # [L3] 不可变原始人类 PR 收集区（保留原有路径，持续承接团队 PR）
└── scripts/                   # 自动化索引构建与知识库体检工具
    ├── build_index.py         # 编译 kb/index.json 与 kb/sources/_index.md
    └── lint_kb.py             # 校验 YAML Schema、引用完整性、相对链接、孤立页面与覆盖率
```

---

## 快速入口

### 1. 我是 Agent（或正在开发 Auto-Research / AutoBench 插件）
1. 先读 **[`AGENTS.md`](./AGENTS.md)**（L0 路由契约）与 **[`kb/INDEX.md`](./kb/INDEX.md)**（L1 总地图）。
2. 按角色定向钻取，避免上下文膨胀：
   - **评判与校准（`Judge Agent`）** → [`kb/judge-kb/_index.md`](./kb/judge-kb/_index.md)
   - **造题与环境合成（`Builder Agent`）** → [`kb/builder-kb/_index.md`](./kb/builder-kb/_index.md)
   - **Auto-Research 规划与综合** → [`kb/research/_index.md`](./kb/research/_index.md)
   - **单篇文献溯源与程序化检索** → [`kb/sources/_index.md`](./kb/sources/_index.md) / [`kb/index.json`](./kb/index.json)

### 2. 我是团队成员（提交新 Benchmark / 论文调研 PR）
- 原有调研提交流程 **100% 保持不变**：直接编辑 [`Benchmark-Collection/`](./Benchmark-Collection/README.md) 对应序号的 Markdown 表格并提交 PR，同时可在 [腾讯文档任务认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2) 登记认领。
- 新 PR 合入后，由 `Creator Agent` 执行 [`SCHEMA.md`](./SCHEMA.md) 定义的 `Ingest` 流程，自动编译增量 `SourceCard`、更新双知识库模式并运行体检脚本。

---

## 自动化维护命令

```bash
# 重新编译 kb/index.json 与 kb/sources/_index.md
python3 scripts/build_index.py --write-sources-index

# 执行全库确定性体检（Schema / 枚举 / 溯源引用 / 相对链接 / 孤立页面 / 覆盖率）
python3 scripts/lint_kb.py
```
