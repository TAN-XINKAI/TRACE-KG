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

The [original graphics](../scripts/figures.py) include the banner, workflow, compression and method comparison. The [study plots](../scripts/study_figures.py) read public aggregate CSV files. The example uses seeded synthetic fields, synthetic embeddings and one untrained forward pass. The relative token norms equal the normalized selected weights in this example. The Chinese panels below summarize aggregate findings.

## Three cohorts and five budgets

![Three cohorts](../assets/cohorts.svg)
![Five budgets](../assets/budget.svg)

## 01　从全图指导选边到子图独立训练

![任务导向精炼与独立训练示意](../assets/refinement.png)

全图向量用于比较邻域方向。选边后，重新初始化并训练子图表示。ACE 读取冻结后的实体与同类邻居均值。

## 02　知识范围与精炼代价

![ADNI 三种知识库](../assets/paper-graphs.png)
![知识覆盖与预算实验](../assets/density.png)
![压缩率与各类别召回](../assets/radius.png)

入边减少约 95% 指各任务入口的一跳入边。每个预算单独学习表示。各轴分别解读。

## 03　患者间差异与重复性

![相似度和屏蔽对照](../assets/sensitivity.png)
![汇总记忆测量核查](../assets/memory.png)

模型内的差异与跨种子的稳定性需要分开评估。具体医学实体的权重不代表临床诊断。

## 04　轻度认知障碍识别与各类别判对次数

![MCI 召回率与 NACC 正确预测次数的净变化](../assets/mci-recall.png)

与 PrimeKG 固定触发相比，NACC 的 MCI 召回率在事后分析中提高 4.21 个百分点。右图累计 3,701 条记录在三个种子下的 11,103 次预测，正常认知少判对 94 次，MCI 多判对 111 次，痴呆少判对 3 次，合计净增 14 次。[不同对照下的召回率](RESULTS.md#class-level-analysis) · [分组计数](../results/class_net.csv)

## 05　横向方法与图谱迁移

![三种方法的分类指标](../assets/radar.png)
![保留完整目标输入的图谱迁移](../assets/migrate.png)

图谱迁移更换建库入口来源，保留目标队列的输入与训练过程。[统计表](RESULTS.md) · [消融](ABLATIONS.md)
