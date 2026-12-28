![TRACE-KG](assets/trace-kg.png)

**面向多模态认知障碍分类的医学知识图谱任务导向精炼与自适应上下文编码**

TAN XIN KAI · [English](README.md) · [简体中文](README.zh-CN.md) · [文档导航](docs/README.md) · [快速开始](#快速开始) · [主要结果](#主要结果) · [图集](docs/GALLERY.md)

[![复现检查](https://github.com/TAN-XINKAI/TRACE-KG/actions/workflows/smoke.yml/badge.svg?branch=main)](https://github.com/TAN-XINKAI/TRACE-KG/actions/workflows/smoke.yml)
![Python 3.12 和 3.13](https://img.shields.io/badge/Python-3.12%20%7C%203.13-315985)
![PyTorch 2.11](https://img.shields.io/badge/PyTorch-2.11-007669)

## 研究概要

**认知障碍分类需要用到多少医学知识？如果两位患者触发相同的规则，模型还能根据测量值的差异选出不同的知识吗？**

TRACE-KG 在三个队列上研究这两个问题。模型结合单次就诊的病史、认知与功能测量以及 MRI 特征，完成三分类。

1. **任务导向精炼（TOR）** 利用全图向量和关系频率筛选入边，在保留子图上随机初始化并独立训练 DistMult。冻结子图实体表，按入口与关系类型建立共享知识库。
2. **自适应上下文编码（ACE）** 利用内部临床数据的统计信息驱动外部医学知识的检索与聚合。患者测量、缺失状态和训练折内估计的统计信息共同形成查询，模型据此为实体及其关系组打分，将五个加权向量送入多模态分类器。

![离线选边与子图独立训练](assets/refinement.png)

*同一队列的患者共享知识库，临床测量决定本次读取的五组知识。* [公式与代码](docs/ARCHITECTURE.md)

## 核心发现

| 全量五折，共 4,869 条记录 | 对照结果 |
|---|---|
| 局部入边保留 **5.12%–5.17%** | 关系组前向缓存减少 **32.6%–36.9%**，子图实体表另计。 |
| 准确率变化 **−0.45 至 +0.20 个百分点** | 两种规模的任务图各自从零训练，固定读取方法。 |
| 读取结果不同的记录对占 **59.51%、66.23%、76.64%** | 只比较触发集合相同且非空的记录对。[入选的五个关系组](docs/ABLATIONS.md#retrieval-audit)中至少有一个不同就计入差异。 |
| 准确率变化 **+1.79 / +0.52 / +0.13 个百分点** | 相对 PrimeKG 固定触发框架，三个队列经 Holm 校正后均未达到显著水平。 |
| NACC 的 MCI 召回率提高 **4.21 个百分点** | 事后分析中，相对 PrimeKG 固定触发的差异显著（Holm 校正后 *p* < 0.001）。相对无图投影提高 1.10 个百分点（校正后 *p* = 0.178）。[分类别分析](docs/RESULTS.md#class-level-analysis) |

全文按 ADNI、AIBL、NACC 排列。差值以未舍入的均值计算。[缓存](results/cache.csv) · [配对检验](results/paired.csv)

## 数据集

![三个队列的类别构成和实际记录数](assets/cohorts-zh.svg)

*三个队列分别做五折划分，独立训练分类器。ADNI 与 AIBL 的第三类为阿尔茨海默病，NACC 为痴呆。* [类别统计](results/study_cohorts.csv) · [数据申请与预处理](docs/DATA.zh-CN.md)

## 知识图谱精炼

本项目使用的 PrimeKG 快照含 8,100,498 条有向记录。每个队列先合并规则映射实体与 DemRKG 项目提供的核心实体，再从这些候选实体的局部入边中选边。

![三个图谱的规模与任务邻域示例](assets/paper-graphs.png)

*ADNI 从 8,373 条入边保留 433 条，AIBL 从 4,516 条保留 231 条，NACC 从 13,324 条保留 686 条。多条边可合并为一组，因此缓存降幅小于入边降幅。* [预算曲线](docs/ABLATIONS.md#edge-budget)

## 患者个性化读取

![两组模拟测量对同一知识库的读取结果](assets/retrieval-zh.svg)

*未训练的读取器对两组合成输入都选中 A2、B2 和 D1，另两组各不相同。百分比表示入选五组内的相对权重。* [绘图代码](scripts/study_figures.py)

真实记录在同一折、同一种子下配对，只比较入选集合，忽略排序。一条记录可参与多对比较，同一对也可能在不同种子下重复计数。读取差异的临床意义仍需独立验证。[AIBL 分层结果](docs/ABLATIONS.md#retrieval-audit)

## 主要结果

三分类准确率（%）以三个种子的均值 ± 样本标准差报告。先在每个种子下汇总五折折外预测，再跨种子统计。**粗体**为最高，*斜体*为次高，并列同标。

| 方法 | ADNI | AIBL | NACC |
|---|---:|---:|---:|
| 多模态主干 | 75.26 ± 1.04 | 87.73 ± 0.87 | 80.52 ± 0.16 |
| PrimeKG 固定触发 | 79.14 ± 1.07 | 89.08 ± 0.40 | 80.52 ± 0.20 |
| DemRKG 固定触发 | 79.70 ± 0.69 | 88.82 ± 1.07 | 80.54 ± 0.16 |
| 精炼图固定触发 | 79.19 ± 0.72 | 89.08 ± 0.40 | 80.41 ± 0.09 |
| GraphCare-BAT 适配版（2024） | 78.58 ± 1.23 | 88.70 ± 0.98 | 80.40 ± 0.25 |
| TabICLv2 预训练（2026） | **83.13 ± 0.27** | 89.60 ± 0.30 | **82.81 ± 0.22** |
| 临床上下文无图投影 | *81.75 ± 0.46* | 89.60 ± 0.56 | *80.66 ± 0.24* |
| DemRKG 自适应读取 | 81.19 ± 1.47 | *89.86 ± 0.30* | 80.59 ± 0.14 |
| 完整任务邻域 | 81.34 ± 0.09 | **90.05 ± 0.78** | 80.45 ± 0.37 |
| **TRACE-KG** | 80.93 ± 0.84 | 89.60 ± 0.11 | 80.64 ± 0.25 |

![三种方法的六项分类指标](assets/radar.png)

*雷达图范围为 40%–100%。固定图谱缓存和独立 MRI 特征提取器另计。GraphCare-BAT 为 GraphCare（2024）的单次就诊适配版，TabICLv2（2026）使用预训练权重。* [完整指标](docs/RESULTS.md)

## 消融分析

与将同一临床查询直接投影为五个向量的无图对照相比，接入图谱后的准确率变化为 **−0.82、0.00、−0.02 个百分点**。精炼策略比等预算随机选边更好地保留邻域方向和关系分布，但分类准确率没有稳定提高。

[消融对照](docs/ABLATIONS.md)涵盖固定触发、完整邻域、无图投影、随机选边、邻居错配、跨队列知识库和入边预算。

## 快速开始

在仓库根目录使用独立 Python 环境运行。

**1 · 核验汇总表。** 仅需 Python 标准库，无需 GPU、下载或患者数据。

```console
python scripts/verify_results.py
```

最后一行应为 `PASS | Local fits, paired contrasts, cohort totals and retrieval counts.`

**2 · 运行合成演示。** 安装依赖后在 CPU 上执行测试，并用虚构记录跑四种方法。

```console
python -m pip install -r requirements.txt
python -m unittest discover
python -m tracekg.demo
```

最后一行应为 `PASS | Synthetic data only. These scores are not study results.`

**3 · 使用授权数据复现。** 先按[中文数据指南](docs/DATA.zh-CN.md)和[实验步骤](docs/REPLAY.md)准备输入。下列命令在 CPU 上训练 AIBL 第一折，个体预测仅保存在本机 `runs/check`。

```console
python -m tracekg.train AIBL --arms T5 --seeds 11 --folds 1 --out runs/check
```

<details>
<summary>项目结构</summary>

| 路径 | 内容 |
|---|---|
| [tracekg/](tracekg) | 数据处理、训练与评估 |
| [tracekg/models/](tracekg/models) | [图谱精炼](tracekg/models/refine.py)、[知识读取](tracekg/models/ace.py)、[多模态融合](tracekg/models/backbone.py) |
| [tracekg/baselines/](tracekg/baselines) | 横向对照方法 |
| [configs/](configs) | 队列配置 |
| [results/](results) | 汇总数据 |
| [docs/](docs/README.md) · [assets/](assets) | 文档与图表 |
| [scripts/](scripts) · [tests/](tests) · [持续集成](.github/workflows/smoke.yml) | 核验、绘图与测试 |

</details>

## 可复现性与局限

公开检查覆盖[汇总结果](docs/RESULTS.md)和合成流程。完整复现需要授权队列、对齐的 MRI 特征和匹配的图谱快照。原预留记录已纳入五折轮转。本项目为课程研究，尚无独立临床验证。[局限](docs/LIMITATIONS.md) · [更新记录](CHANGELOG.md)

## 研究展望

无图投影与完整模型的准确率接近。外部知识在哪些患者身上能补充临床测量尚未提供的信息？

下一步拟仅用训练折数据构建内部统计图谱。例如，先估计即刻回忆与延迟回忆的关联，再将这两项测量与外部图谱的记忆障碍实体对齐。统计关联不代表因果关系。计划保留内部表征，与无图投影、打乱实体对应关系的对照比较，区分互补、冗余与冲突。在未参与训练的队列上验证后，再研究新队列接入时如何增量更新图谱。

## 引用

引用软件时请记录所用提交号。[引用信息](CITATION.cff)

```bibtex
@misc{tan_tracekg,
  author = {Tan, Xin Kai},
  title = {{TRACE-KG}: Task-Oriented Refinement and Adaptive Contextual Encoding of Medical Knowledge Graphs for Multimodal Cognitive Impairment Classification},
  howpublished = {Research software},
  url = {https://github.com/TAN-XINKAI/TRACE-KG}
}
```

## 致谢

感谢 ADNI、AIBL 和 NACC 的参与者与研究团队，以及 PrimeKG、DemRKG、GraphCare 和 TabICL 的开发者。请核对[数据来源](docs/DATA.zh-CN.md)与[方法来源](docs/METHODS.md#sources-and-scope)的使用条件。仓库尚未声明统一的再分发许可，仅供科研参考。
