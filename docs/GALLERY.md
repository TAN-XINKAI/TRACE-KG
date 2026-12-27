# Figure gallery · 科研图集

[English](../README.md) · [中文](../README.zh-CN.md) · [Documentation](README.md)

## Rebuild the figures

Run from the repository root after installing the project dependencies. The study SVGs use outlined text.

```shell
# Install the tested plotting dependency.
python -m pip install matplotlib==3.10.1
# Render the banner, architecture, compression and comparison as PNG and SVG.
python scripts/figures.py
# Render the English cohort, budget and retrieval SVGs.
python -m scripts.study_figures
# Optional alternative: render both languages using an installed Chinese font.
python -m scripts.study_figures --zh-font "Microsoft YaHei"
```

The [original graphics](../scripts/figures.py) include the banner, workflow, compression and method comparison. The [study plots](../scripts/study_figures.py) read public aggregate CSV files. The example uses seeded synthetic fields, synthetic embeddings and one untrained forward pass. The relative token norms equal the normalized selected weights in this example. The six Chinese PNG panels below are static illustrations.

## Three cohorts and five budgets

![NC, MCI and third-label counts](../assets/cohorts.svg)

*Bar widths show composition within each cohort. Labels give record counts.*

![Budget sensitivity for accuracy and macro F1 in three cohorts](../assets/budget.svg)

*The edge budget varies. The reader keeps five groups at all settings.*

![两项指标在五种局部入边预算下的表现](../assets/budget-zh.svg)

*各面板纵轴范围不同，绿色阴影标出 5% 预算。*

![Example of shared and differing choices from one synthetic bank](../assets/retrieval.svg)

*Each colored child is a selected relation group. Group labels are arbitrary.*

## 01　从共享图谱到患者知识表示

![任务导向精炼、自适应上下文编码和多模态分类](../assets/paper-architecture.png)

从左到右依次是离线选边、在线按患者检索及多模态融合。患者在同一队列共享候选库，每条记录可以读到不同的五组知识。图中的权重描述模型的读取行为，不能据此判断某位患者患病的原因。

## 02　保留多少知识

![ADNI 三个图谱层次](../assets/paper-graphs.png)

ADNI 示例展示三种知识来源的范围。图中结点按任务邻域规模抽样示意，数字列出各自的实际规模。完整 PrimeKG 的有向关系记录与单队列精炼后的任务入边属于不同统计范围，不能直接用这两个数字计算精炼率。

![不同图谱的邻域分布和选边预算实验](../assets/paper-combined16.png)

同一实体在三种图谱中能连接到的邻居与关系类型数量不同。预算实验在相同任务入口上改变保留的局部入边比例。每个队列的五折与三个种子共享原始样本，分布图中的点有相关性。[选边统计](../results/study_banks.csv)

## 03　哪些变化来自读取方式，哪些来自缩小图谱

![从原框架到完整邻域，再到精炼图谱的分步变化](../assets/paper-waterfall.png)

先把原框架换为读取完整任务邻域的框架，再在相同读取机制下精炼图谱。前一步同时改变候选范围和表示方式。第二步才是控制读取方式后的精炼对比。每一步以未四舍五入的准确率计算。

![三队列 MCI 召回和准确率对照](../assets/paper-outcomes21.png)

NACC 的 MCI 召回率增加 4.06 个百分点，总准确率只增加 0.04 个百分点。分类别看结果才能发现别的类别抵消了部分收益。[类别变化](../results/class_net.csv)

## 04　横向对照与参数规模

![三种方法在三个队列的分类指标和参数量](../assets/paper-compare24.png)

每列对应一个队列。雷达图刻度从 40% 起，图下参数量以万为单位，英文首页改为百万。固定的图谱向量和独立 MRI 特征提取器另计。TabICLv2 使用已有权重，GraphCare-BAT 采用单次就诊适配实现。[原始汇总指标](../results/main.csv)
