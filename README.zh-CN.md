# TRACE-KG

**Task-Oriented Refinement and Adaptive Contextual Encoding of Medical Knowledge Graphs for Multimodal Cognitive Impairment Classification**

TAN XIN KAI · [English](README.md) · [简体中文](README.zh-CN.md) · [文档导航](docs/README.md) · [快速开始](#快速开始) · [主要结果](#主要结果) · [图集](docs/GALLERY.md)

[![Reproducibility workflow](https://github.com/TAN-XINKAI/TRACE-KG/actions/workflows/smoke.yml/badge.svg?branch=main)](https://github.com/TAN-XINKAI/TRACE-KG/actions/workflows/smoke.yml)
![Python 3.12 and 3.13](https://img.shields.io/badge/Python-3.12%20%7C%203.13-315985)
![PyTorch 2.11](https://img.shields.io/badge/PyTorch-2.11-007669)

![TRACE-KG research overview](assets/trace-kg.png)

## 研究概要

**认知障碍分类需要用到多少医学知识？如果两位患者触发相同的规则，模型还能根据测量值的差异选出不同的知识吗？**

TRACE-KG 在三个队列上研究这两个问题。模型结合单次就诊的病史、认知与功能测量以及 MRI 特征，完成三分类。

1. **任务导向精炼（TOR）** 为每个医学先验实体分配入边预算，尽量保留完整邻域的语义方向和关系类型分布，形成队列内共享的知识库。
2. **自适应上下文编码（ACE）** 将已观测的临床字段汇总成一次查询，分别对实体及其关系组打分，将五个加权向量送入多模态分类器。

![离线选边、按患者检索与多模态分类](assets/paper-architecture.png)

*同一队列的患者共享知识库，临床测量决定本次读取的五组知识。* [公式与代码](docs/ARCHITECTURE.md)

## 核心发现

| 全量五折，共 4,869 条记录 | 对照结果 |
|---|---|
| 局部入边保留 **5.12%–5.17%** | 关系组前向缓存减少 **32.6%–36.9%**，预训练实体表另计。 |
| 准确率变化 **−0.61 至 +0.13 个百分点** | 固定读取器，比较精炼库与完整任务邻域。 |
| 准确率变化 **+1.99 / +1.23 / +0.04 个百分点** | 相对 PrimeKG 固定触发框架，三个队列经 Holm 校正后均未达到显著水平。 |
| NACC 的 MCI 召回率提高 **4.06 个百分点** | 轻度认知障碍的正确判别增加，其他两类的正确判别减少，抵消了大部分收益。[分类别分析](docs/RESULTS.md#class-level-analysis) |

全文按 ADNI、AIBL、NACC 排列。差值以未舍入的均值计算。[缓存](results/cache.csv) · [配对检验](results/verified_contrasts.csv)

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

在真实队列中，对触发集合相同且非空的记录进行配对，前五组知识集合不同的比例依次为 **54.36%、79.87%、76.76%**。同一条记录可能参与多对比较，同一对也会在不同种子下重复计数。读取有差异，能否符合医学判断仍需独立验证。[配对与 AIBL 分层](docs/ABLATIONS.md#retrieval-audit)

## 主要结果

三分类准确率（%）以三个种子的均值 ± 样本标准差报告。先在每个种子下汇总五折折外预测，再跨种子统计。**粗体**为最高，*斜体*为次高，并列同标。

| 方法 | ADNI | AIBL | NACC |
|---|---:|---:|---:|
| 多模态主干 | 75.26 ± 1.04 | 87.73 ± 0.87 | 80.52 ± 0.16 |
| PrimeKG 固定触发 | 79.14 ± 1.07 | 89.08 ± 0.40 | 80.52 ± 0.20 |
| DemRKG 固定触发 | 79.70 ± 0.69 | 88.82 ± 1.07 | 80.54 ± 0.16 |
| 精炼图固定触发 | 79.40 ± 0.94 | 89.15 ± 0.39 | 80.46 ± 0.26 |
| GraphCare-BAT 适配版（2024） | 78.58 ± 1.23 | 88.70 ± 0.98 | 80.40 ± 0.25 |
| TabICLv2 预训练（2026） | **83.13 ± 0.27** | 89.60 ± 0.30 | **82.81 ± 0.22** |
| 临床上下文无图投影 | *81.75 ± 0.46* | 89.60 ± 0.56 | *80.66 ± 0.24* |
| DemRKG 自适应读取 | 81.60 ± 0.67 | 89.73 ± 0.19 | 80.55 ± 0.23 |
| 完整任务邻域 | *81.75 ± 1.07* | *90.18 ± 0.49* | 80.55 ± 0.18 |
| **TRACE-KG** | 81.13 ± 0.85 | **90.31 ± 0.34** | 80.55 ± 0.36 |

![三种方法的六项分类指标与参数量](assets/paper-compare24.png)

*雷达图范围为 40%–100%。中文图参数以万为单位，固定图谱缓存和独立 MRI 特征提取器另计。GraphCare-BAT 为 GraphCare（2024）的单次就诊适配版，TabICLv2（2026）使用预训练权重。* [完整指标](docs/RESULTS.md)

## 消融分析

与将同一临床查询直接投影为五个向量的无图对照相比，接入图谱后的准确率变化为 **−0.61、+0.71、−0.11 个百分点**。精炼策略比等预算随机选边更好地保留邻域方向和关系分布，但分类准确率没有稳定提高。

[七组对照](docs/ABLATIONS.md)涵盖固定触发、完整邻域、无图投影、随机选边、邻居错配、跨队列知识库和入边预算。

## 快速开始

在仓库根目录使用独立 Python 环境运行。

**1 · 核验汇总表。** 仅需 Python 标准库，无需 GPU、下载或患者数据。

```console
python scripts/verify_results.py
```

最后一行应为 `PASS | Seed SDs, 24 paired contrasts, cohort totals and AIBL strata.`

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
<summary>Repository map · 项目结构</summary>

| Path | Contents · 内容 |
|---|---|
| [tracekg/](tracekg) | Data pipeline, training and evaluation · 数据、训练与评估 |
| [tracekg/models/](tracekg/models) | [Refinement](tracekg/models/refine.py), [retrieval](tracekg/models/ace.py), [fusion](tracekg/models/backbone.py) · 精炼、读取、融合 |
| [tracekg/baselines/](tracekg/baselines) | External methods · 横向对照 |
| [configs/](configs) | Cohort definitions · 队列配置 |
| [results/](results) | Aggregate tables · 汇总数据 |
| [docs/](docs/README.md) · [assets/](assets) | Guides and figures · 文档与图表 |
| [scripts/](scripts) · [tests/](tests) · [CI](.github/workflows/smoke.yml) | Audits, plots and checks · 核验、绘图与测试 |

</details>

## 可复现性与局限

公开检查覆盖[汇总结果](docs/RESULTS.md)和合成流程。完整复现需要授权队列、对齐的 MRI 特征和匹配的图谱快照。原预留记录已纳入五折轮转。本项目为课程研究，尚无独立临床验证。[局限](docs/LIMITATIONS.md) · [更新记录](CHANGELOG.md)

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
