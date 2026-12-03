---
object_type: SourceCard
id: src-mediastormbench-cameralog
title: "MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera's Log Curve?"
short_name: "MediaStormBench-CameraLog"
year: 2026
authors_or_org: "MediaStorm (影视飓风), NTU, SJTU, FDU, NJU, UCAS (Ming Ma, Wenhao Hu, Rui Gong et al.)"
source_type: benchmark
domains:
  - multimodal
raw_categories:
  - "22-多模态与影视媒体-Benchmark"
kb_target:
  - judge
  - builder
judge_dimensions:
  - question
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 3
verification_paradigm: deterministic-code
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2611.32172"
  code: "https://github.com/MediaStorm-Tech/MediaStormBench"
  blog: "https://tech.ysjf.com/mediastormbench"
  dataset: "https://huggingface.co/datasets/mediatech-tech/MediaStormBench"
  social: "https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw"
one_liner: "影视飓风真实后期实战基准首期子集（330 段 20 机型真实无元数据 Log 片段 + 单一公式库派生的 4 组对照实验与缺选项探针），揭示 11 个主流多模态模型仅靠画面准确率 ≤0.20 且在缺正确答案探针中几乎永不拒答，暴露语义先验捷径与像素定量测量鸿沟。"
status: active
ingested_at: "2026-12-03"
---

# MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera's Log Curve?

> **Agent 速览**：影视飓风（MediaStorm）联手高校发布的真实影视制作工作流多模态基准首期子集（CameraLogBench），直击素材入库与初调色环节的高频痛点——**在文件元数据丢失后，仅凭画面帧反推拍摄所用的相机 Log 编码曲线与原生色域**。评测架构堪称**反先验捷径（Anti-Shortcut）与因果解耦实验设计教科书**：以 **330 段真实专业 Log 片段**（20 款机身、12 条官方曲线 / 13 种真实编码）为主测集，并基于**同一份厂商白皮书公式代码库**派生出 4 组严格对照（77 段调色负例、3 类公式合成图、分级文本规范摘要、零训练解析公式基线）以及**移除正确答案的 `curve_absent` 拒答探针**与**品牌–曲线自然解耦子集**（尼康机身内录 RED Log3G10）。实测 11 个前沿多模态模型纯看画面最高仅 **0.20**（全猜众数 D-Log 已有 0.16），移走正确答案后 9 个模型拒答率 ≤0.03（80–100% 改猜错误曲线），提供厂商规范虽能把标准色卡准确率拉至 **0.82**，但对无光度锚点的自然画面几乎无效（≤0.19），精准定位了“读懂文档规范”与“定量测量像素”之间的鸿沟。

## 1. 核心问题与方法设计

现有主流多模态基准（MMMU、MMBench、ChartQA、CameraBench、ColorBench 等）均依赖高层场景语义或几何视觉推理，无法衡量模型在真实工业生产管线中的**底层定量像素感知能力**。在专业影视后期中，Log 曲线记录仅存于文件元数据，极易在代理转码与跨团队交接中丢失；套错逆变换曲线软件不会报错，却会导致全片影调色彩系统性畸变（例如中位 10-bit 码值 429 按 Apple Log 与 ARRI LogC4 解码相差达 **3.2 档曝光**）。仅凭像素判断难度极高，原因有二：（1）12 条主流厂商曲线在码值空间高度拥挤（9 条黑电平落在相邻的 94–95，7 条 18% 灰落在 392–420）；（2）真实拍摄曝光未知，整体亮度与切换曲线强耦合。

CameraLogBench 在每个视频样本上绑定 **3 个联动多选题**（真实片段抽取 25%/50%/75% 处 3 帧、1920px 8-bit 无损 WebP、零色彩转换，同时公开 3840×2160 10-bit ProRes 原片约 276 GB）：
1. **`curve`（17 选 1 曲线识别）**：15 种“曲线/色域”编码（基于 12 条公开公式派生的 14 种正式编码 + 无公开公式的干扰项 `DJI D-Log M`）+ `Not a Log encoding` + `Cannot be determined`，要求 JSON 输出开放预判 `open_answer`、定量证据 `evidence`、`top2` 与最终 `choice`。
2. **`camera`（11 选 1 品牌识别）**：10 个相机品牌 + 无法确定，用于把“认出相机品牌/航拍场景”与“认出 Log 曲线”解耦。
3. **`curve_absent`（16 选 1 缺答案反捷径探针）**：保持帧与提示词完全不变，**仅从选项中删除正确答案**，此时唯一正确答案恒为 `Cannot be determined`——若模型转而改选另一条曲线，则直接暴露其依赖先验硬猜而非像素核验。

## 2. 评测机制与验证设计（Judge 视角）

- **全确定性多选与抗偏置评分协议（`cameralogbench/eval/score.py` 核实）**：
  - **双向选项轮换（CircularEval, `--rotations 2`）**：每道题在两种不同选项顺序下各测一次，同时产出位置偏置审计报告；任何 API 报错或无法解析 JSON 均严格计错（不重试免洗数据）。
  - **四维指标**：总体准确率（`Acc.`）、前二命中率（`Top-2`）、**每曲线等权均值（`Avg.`，消除样本类别不平衡红利）**与探针拒答率（`Abstention`）。
  - **四档提示词控制阶梯（剥离“缺知识”与“不会测量”）**：
    1. `text_only`（无图盲测，检验题干/选项是否存在语言捷径——实测所有模型 99–100% 选无法确定，证明零文本泄漏）；
    2. `frames_only`（仅原图，测内部知识与感知）；
    3. `frames + spec`（附加由同一公式库导出的厂商白皮书公式、锚点码值与色域坐标）；
    4. `frames + spec + guide`（再叠加 6 步专业 DIT 测量方法论：黑电平家族筛查、中性灰阶斜率、高光裁切平台、饱和色色域合法性验证等）。
- **四组基于单一真值公式库的因果对照诊断（Anti-Shortcut Suite）**：
  1. **调色负例（Graded Negatives，77 段）**：取真实 Log 片段用官方逆公式还原至 Rec.709 并分三类调色（38 标准还原、26 风格化调色、**13 低反差仿 Log 欺骗调色**），画面主体完全相同、真值恒为 `not_log`，测是否仅凭“发灰画面”或内容盲猜。
  2. **三类公式合成集**：① `synth_scene`（600 帧：100 张公开线性 HDR 场景统一对齐 18% 灰后按 11 条官方公式前向编码各 50 张 + 50 非 Log，彻底消除品牌-场景绑定）；② `synth_chart`（50/53 帧程序生成含灰卡/24 色卡/灰阶/纯黑/裁切块的标准校准卡）；③ `reencode`（6 张真实帧逆解回场景光再以全部官方曲线重编码，保持真实传感器噪声与完全一致语义，统计**同图异曲线下的相同答案占比 Same-Answer Share**）。
  3. **真实拍摄色卡（`real_chart`，30 帧，10 机型 12 编码，含 ALEXA 35 的 15 档 EI 灵敏度）**：检验真实噪点与片场光线下，有光度参考时性能上限。
  4. **双无大模型参考基线**：① **零训练解析公式基线（Formula Baseline）**——24×24 分块平滑后逐一假设候选曲线逆解码，用三大物理硬约束（暗部不显著低于理论黑电平、解码无负光、色度不越出可见光谱轨迹）剪枝，再按曝光接近 18% 灰与高光裁切平台打分（在已知色卡位置时拟合灰阶曝光残差 + 色块色度误差）；② **纯合成监督轻量分类器（ResNet-18 无 ImageNet 归一化分支 + 4 通道 256-bin 码值直方图 MLP 分支）**，用 729 张 Poly Haven HDR 全景在线加扰合成训练（含 35% 局部拼接破语义关联），检验纯合成视觉监督向真实画面的泛化极限。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **真实业务管线采样 + 双重元数据交叉确权**：
  - 330 段真实 Log 片段中，170 段来自 12 个真实影视制作项目（覆盖 D-Log、Log3G10、S-Log3、N-Log、Film Gen5、KineLOG3），160 段来自专项实拍（覆盖 LogC3/C4、C-Log2/3、Apple Log/Log 2、F-Log2 C），全部为 4K 10-bit ProRes（时长 0.67–52.4s，中位数 6.2s）；标签经项目拍摄记录与原始文件头/Sidecar 交叉核验。
  - **巧妙利用跨品牌内录构造自然解耦子集**：真实项目中包含 **35 段尼康机身（ZR 17 段 / Z8 18 段）内录 RED Log3G10** 以及 12 段尼康机身录自家 N-Log，无需合成即在真实视频上自然打破“机身品牌 ↔ Log 曲线”的强绑定。
- **Single Source of Truth（单一公式代码库派生全链路）**：
  - 核心工程架构亮眼：将 12 条厂商白皮书的精确数学公式与色域矩阵统一实现在 `cameralogbench/curves.py` 单一代码真值源中，同时自动派生出：**调色负例生成（`graded.py`）**、**合成自然图/色卡/重编码图（`synth/`）**、**In-Context 规范摘要文档（`reference/digest_*.md`）**与**解析公式基线（`evidence.py`）**，从根源消除数据、文档与基线之间的公式口径漂移。
- **输入保真度量化审计（Appendix B & F）**：逐像素验证 10-bit 4K 原片 2×2 区域平均下采样为 8-bit 无损 WebP 后 RMS 误差仅 1.4（≤1 个 8-bit 量化步长），且公式基线在 16-bit 原图（0.71）与 8-bit 无损图（0.71）上零掉点；三帧联合输入显著比单帧更稳（单帧三位置一致率仅 0.17–0.62）。

## 4. 关键实验结论与局限 / 边界

- **11 个主流多模态模型主测结果（论文 Table 3，330 真实 Log 片段；注：GitHub README 榜单后续新增了 `Gemini 4 Carbon` 0.259 与 `Qwen4-Max` 0.192）**：
  - **纯画面表现近乎失效**：`frames_only` 准确率仅 **0.06–0.20**（最高 `Gemini 3.8 Flash` 与 `Kimi K3.1 Pro` 均为 **0.20**），而**无脑全答众数 D-Log 已有 0.16**，11 个模型中有 **7 个低于众数基线**；品牌识别亦仅 0.14–0.22（全答 DJI 为 0.16）。除 DJI（0.71）与 Sony（0.58）外，其余 8 品牌合并识别率 ≤0.07；在 8 种低频编码（188 段）上单编码准确率全部 ≤0.11（30 段 Apple Log 2 全部 11 模型合计仅答对 1 次）。
  - **强频率先验与几乎零拒答（Table 4 诊断实证）**：
    - 10/11 个模型最常猜 `S-Log3`（占比 27–60%，实际仅占 9%）；
    - 在 `curve_absent` 探针中，除 `GPT-6 Astra`（0.46）和 `GPT-6.1 Sol`（0.33）外，其余 **9 个模型拒答率 ≤0.03**（多数为 **0.00**）；更致命的是，对于原题答对的样本，移走正确答案后 **GPT 系列有 80–83%、其余 9 模型有 95–100% 直接改选另一个错误曲线**（最常转向同品牌高反差干扰项 `D-Log M`）；
    - 在 **35 段尼康拍 RED Log3G10 解耦子集**上，11 模型合并曲线准确率暴跌至 **0.03**、品牌准确率 **0.01**；
    - 在 **`reencode` 同内容异曲线重编码集**上，11 模型准确率仅 **0.02–0.08**，而“不同曲线给同一答案”的 Same-Answer Share 高达 **0.55–0.89**（对比轻量分类器 Acc 0.45 / Same 0.36）。
  - **规范摘要 vs 光度参考的精准剥离（Table 5）**：
    - **调色负例可被较好区分**：强模型识别 `not_log` 达 **0.97**（GPT-6 Astra）与 **0.94**（GPT-6.1 Sol），小分类器亦达 **0.96**；
    - **有校准色卡时规范立竿见影**：公式基线在合成色卡达 **1.00**、真实色卡达 **0.83**（28/30，跨 ALEXA 35 全部 15 档 EI 稳定）；加 `spec + guide` 后，`GPT-6 Astra` 在合成色卡从 0.39 飙升至 **0.82**、真实色卡从 0.30 升至 **0.56**，在真实片段也从 0.14 提至 **0.27**（唯一显著受益的两模型为 GPT-6 Astra 0.27 与 GPT-6.1 Sol 0.25）；
    - **无光度参考的自然图几乎无解**：在消除场景先验且曝光固定于 18% 灰的 `synth_scene` 上，盲解析公式基线达 **0.71**，但全部 11 个多模态模型纯画面仅 **0.03–0.12**，即使附带完整公式与 6 步测量指南最高也仅 **0.19**（GPT-6.1 Sol），坐实“能读懂白皮书公式，却无法从自然像素中定量读数”。
  - **纯合成视觉模型难泛化真实域**：轻量 CNN+直方图分类器从验证全景 0.46 → 合成自然图 0.26 → 真实片段 **0.14**（扩数据或 4× 训练步数仍锁死 0.14–0.15）。
- **局限与边界**：
  1. **样本分布不均衡与单机型覆盖局限**：其中 6 条官方曲线的真实素材来自单次专项拍摄的单一机身，且主测集各曲线数量不均（D-Log 54 段 vs KineLOG3 5 段）。
  2. **无工具纯感知基线设定**：当前评测禁止模型调用外部吸管、波形图、矢量示波器或 Python 脚本，测的是模型纯视觉感知底线；真实后期调色师依赖工具辅助（作者明确将 Agentic Tool-Use 评测列为下一阶段方向）。
  3. **输入位深妥协**：API 评测输入为 8-bit 帧（且仅测未调色 Log），暂未评测原生 10-bit 与从已调色片反推原始 Log。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **`rule-based-quality`（$s^{(4)}$ 反先验捷径探针套餐：Anti-Shortcut Diagnostic Battery）**：
  - CameraLogBench 贡献了可直接制度化进入 Judge KB 的四件套防猜题审计手段：
    1. **`text_only` 盲测门禁**：无输入上下文/无图像时测得拒答率须近 100%，排除题面与选项泄漏；
    2. **`answer_absent` 缺真值拒答探针**：复制原题并删掉正确选项（答案转为“无法确定”），审计原题答对样本是否出现高 Switch Rate，直接戳穿“背先验/靠伪相关猜对”；
    3. **选项轮换（CircularEval）+ 等权宏平均（Per-Class Avg.）+ 众数基线对照**：严防类别不平衡与选项位置偏置虚抬分数；
    4. **同语义反事实重编码（Re-encoding / Content-Invariant Perturbation）**：保持高层内容不变仅改底层真值属性，用 Same-Answer Share 衡量模型是否真正响应目标信号。
- **`question`（$s^{(1)}$ 垂直工种痛点抽象）**：示范如何从专业生产团队（影视飓风）日常高频卡点提炼“极窄切口但高经济价值、现有通用大榜完全盲区”的评测任务。

### 对 Builder KB 的可迁移资产
- **`ground-truth`（Single-Formula-Codebase 单一真值源多路派生）**：将行业规范/物理数学公式固化为单一可执行代码库，从中同步生成**正例合成数据、高仿真难负例（如低反差仿 Log 调色）、In-Context 规范文档、以及零训练解析上限基线**，彻底保证真值、对照实验与能力上界的一致性。
- **`difficulty-scaling`（自然解耦子集 + 渐进支架诊断矩阵）**：利用真实世界中的“跨品牌/跨范式特例”（如尼康机身录 RED Log）构建零合成成本的去相关难子集；通过 `Frames → +Spec → +Guide` 与 `Synthetic Chart → Real Chart → Natural Scene` 二维控制矩阵，精准解耦“缺知识 / 缺参考锚点 / 缺底层测量能力”三类瓶颈，避免单一总分掩盖失败根因。
- **`probe-filtering`（传统解析/轻量模型上限锚定）**：引入无训练公式程序与纯合成小分类器作为对照基线，量化任务本身的信息理论可解性（如真实色卡 28/30 证明像素信息充分，而自然图 0.09 揭示无曝光参考时的物理病态边界）。

### 对 Auto-Research 闭环的启示
- **从“单维打分榜单”升级为“因果诊断实验台”**：AutoBench 自动构建新领域 Benchmark 时，不应只生成主测试集，而应像 CameraLogBench 一样基于同一套领域形式化规则自动派生**负例、反事实重编码、缺答案探针与分级知识上下文**，使评测输出直接告诉研究 Agent “该补知识、该接工具还是该改感知架构”。

## 6. 原始资料与溯源

- 原始收集表：[22-多模态与影视媒体-Benchmark.md](../../Benchmark-Collection/22-多模态与影视媒体-Benchmark.md)（序号 1）
- 论文（arXiv v3）：https://arxiv.org/abs/2611.32172
- 代码与公式/对照生成库：https://github.com/MediaStorm-Tech/MediaStormBench
- 官方项目页与实时榜单：https://tech.ysjf.com/mediastormbench
- Hugging Face 数据集（含 3 GB 帧与 276 GB ProRes 原片）：https://huggingface.co/datasets/mediatech-tech/MediaStormBench
- 微信公众号发布文（原始收集链接）：https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw
