# 从申请数据到复现 TRACE-KG

[项目首页](../README.zh-CN.md) · [英文学术说明](DATA.md) · [字段顺序及编码](FIELDS.md) · [所有对照组](METHODS.md)

## 先区分三种复现目标

| 手里的材料 | 能完成什么 | 从哪里开始 |
|---|---|---|
| 只有 GitHub 代码 | 核对汇总数字，跑通五折合成示例 | `python scripts/verify_results.py`，安装依赖后运行 `python -m tracekg.demo` |
| 课程同一版本的授权表、MRI 特征与图谱向量 | 按报告的样本、顺序、折和种子复跑 | 从第 2 节的课程导入开始 |
| 从官方申请的新原始数据 | 按同一方法建立新队列，独立验证 | 从第 1 节开始，先完成访视和影像对齐 |

**能直接复用的是处理方法。** 报告沿用课程作业四的清洗版本。原始队列可能发生版本更新，课程使用的访视、扫描匹配、排除记录和权重也没有随公开包发布。想逐值对上，首先要向课程数据管理方取得授权与同版导出。仅凭官方原始下载和最终人数无法唯一还原这 4,869 条记录。

## 1　数据从哪里申请

| 资源 | 申请入口 | 需要对齐的材料 |
|---|---|---|
| ADNI | [ADNI Data](https://adni.loni.usc.edu/data-samples/adni-data/) 进入 IDA 授权流程 | 受试者、访视、当次诊断、人口学、病史、认知及日常功能量表、生物标志物、结构 MRI 与扫描日期 |
| AIBL | [AIBL 合作申请](https://aibl.org.au/collaboration/) 提交外部研究意向 | 年龄、性别、APOE、MMSE、CDR、即时与延迟回忆、当次标签、MRI。通过 ADNI 共享的子集需另核对覆盖范围 |
| NACC | [Data Front Door](https://www.naccdata.org/data-front-door) | UDS 临床表、诊断、表单版本、匹配的 MRI 及关联信息。第三类为痴呆，不能统一改写为 AD |
| PrimeKG | [Harvard Dataverse](https://doi.org/10.7910/DVN/IXA7BM) 与[维护仓库](https://github.com/mims-harvard/PrimeKG) | 保留来源版本、文件校验值、有向关系顺序、实体名称和类型 |
| DemRKG | 课程记录的上游地址 (`GoqiTea018/DemRKG-model`) | 地址可访问性尚未独立确认。可向课程项目方申请 clinicalKG 版本、三个队列的种子表、专用图谱及配套权重 |

不同队列分别遵守各自的数据使用、致谢和发表条件。申请和身份核对在获批环境中完成。不要把关联表、原始影像、逐人预测或权重提交到 GitHub。

## 2　怎样整理成相同输入

**课程数据的清洗与核查**

| 队列 | 处理依据 | 纳入记录 |
|---|---|---:|
| ADNI | 作业四将 837 条候选记录与 3,146 次扫描匹配。优先同序列，其次同人同日，同人异日限 365 天内。141 条超出时间窗，另有 44 条无可用匹配。影像与诊断时间仍可能不同步。 | 652 |
| AIBL | 有 4 条记录涉及重复的 MRI 特征向量。相同向量归入同一折，通过与同类单例交换保持各折的类别人数。 | 516 |
| NACC | 高血压史、房颤史等字段中的编码 9 代表未知。按字段字典将其标为缺失，与明确无病史区分。 | 3,701 |

AIBL 和 NACC 从已对齐的课程表开始，现有记录无法还原全部原始排除人数。本次沿用匹配后的记录，重新划分五折。

**已有课程表。** 每个队列使用已清洗的三个分类表。每张表都保留 `filename` 和配置指定的临床列。另在目录下准备授权的 `subjects.csv`，两列为 `filename,subject`。subject 使用去标识的稳定受试者键，不能用临时行号代替身份核查。

| 队列 | 第三类，标签 2 | MCI，标签 1 | 正常，标签 0 |
|---|---|---|---|
| ADNI | AD.csv → ad_nii_KG | mci.csv → NC_nii_KG | normal.csv → normal_nii_kg |
| AIBL | AD.csv → AD | MCI.csv → MCI | NC.csv → NC |
| NACC | NACC_ad.csv → NACC_nii_ad | NACC_mci.csv → NACC_mci | NACC_normal.csv → NACC_nii_no |

箭头右侧为影像子目录。ADNI 的 MCI 影像目录沿用了课程包的特殊命名，使用前要按影像键核查。执行 `python -m tracekg.import_course ADNI private/course/ADNI`。转换程序按标签 2、1、0 拼接，保留各表内部顺序，只提取配置列。

**只有新申请的原始表。** 先在本地确定受试者、索引访视、当次诊断和 MRI 的对应关系。每人保留一次符合条件的访视，对多张扫描、日期冲突、不确定类别和重复标识制定规则并留档。先按原始表单字典核对单位、分数方向和类别编码，再对照[字段清单](FIELDS.md)。课程旧档中不能独立还原的日期窗口和排除判据，不应在新研究中猜填。无须为了匹配旧人数删样本。

在仓库根目录运行 `python scripts/templates.py`，把 `private/templates/ADNI.csv` 等空模板填好，保存到 `private/ADNI/clinical.csv` 等位置。示例如下，行内容完全虚构。

```csv
subject,record,label,image,age,gender,apoe,mmse,cdr,lm_imm,lm_del
example01,row01,1,scans/example.nii.gz,72,female,1,26,0.5,9,6
```

`subject` 和 `record` 各自非空且唯一。`image` 相对队列目录，也可填绝对路径。只使用配置指定的临床字段，诊断、影像文件名、随访结局和受试者编号均不作为特征。三个队列共有 53、7、96 个临床字段，具体名称及编码参见 [ADNI](../configs/ADNI.json)、[AIBL](../configs/AIBL.json)、[NACC](../configs/NACC.json)。

## 3　MRI 和临床特征如何处理

如有同版缓存，直接放入 `private/ADNI/mri.npz`，包含字符串数组 `record` 和形状 N × 64 的有限数值矩阵 `features`。程序按键重新对齐，拒绝重复或缺失的影像键。使用现成缓存时可跳过前两条命令。

```console
python -m pip install nibabel
python -m tracekg.mri private/ADNI --device cpu --batch 16
python -m tracekg.prepare ADNI
```

AIBL 同样每批 16，NACC 每批 4。输入为已按来源整理的三维 NIfTI。程序截取中心 64 × 64 × 64 体素，不额外配准、重采样或归一化强度。**报告的 MRI 特征由固定随机初始化的三维卷积网络提取**，种子为 2026，两层卷积池化后接两层全连接。该编码器没有用诊断标签训练。影像方向、原始预处理或设备变化都可能影响数值。

- 先统一空值、非有限值、−1、−4 和字段专用缺失编码。观测掩码另排除负值。每折只用训练部分估计连续字段中位数、其他字段众数、均值与总体标准差。训练折整列无值时置零。
- 使用种子 2026 分层打乱为五折。AIBL 中四条记录涉及相同 MRI 特征，按相同向量分组并与同类单例交换，避免跨折。影像向量核查不替代受试者核查。
- 标签相关的类别证据和读取强度在训练部分内部交叉估计，验证记录只使用训练折估计值。原规则激活结果用于固定触发对照。
- 旧版单独留出的 976 条记录已重新纳入全量五折。不能再将其计为独立测试集。逐折人数见[划分表](../results/study_splits.csv)。

| 队列 | 正常 / MCI / 第三类 | 每折训练 / 验证 | 病史 + MRI + 其余测量 | 先验实体 | 任务入边 → 保留 |
|---|---|---|---|---:|---:|
| ADNI | 162 / 359 / 131 | 521–522 / 130–131 | 14 + 64 + 39 | 30 | 8,373 → 433 |
| AIBL | 358 / 86 / 72 | 412–413 / 103–104 | 2 + 64 + 5 | 12 | 4,516 → 231 |
| NACC | 2,109 / 879 / 713 | 2,960–2,961 / 740–741 | 53 + 64 + 43 | 42 | 13,324 → 686 |

## 4　怎样构建同一套图谱

报告的医学先验实体由 DemRKG 项目提供。每个队列合并字段映射实体与核心实体并去重。TRACE-KG 在这个范围内学习读取权重，不需要原规则逐人放行。全图表只指导主版选边。训练命令会在各队列保留的边上独立拟合并冻结新的 128 维实体表。

**已有同版预训练结果。** 在 `private/prime/` 下准备 `entities.json`（名称到从零连续编号）、`embeddings.npy`（实体数 × 128），以及 `triples.npy`（头、关系、尾三个编号）或 `kg.csv`（x_name、relation、y_name）。两者同时存在时优先使用编号三元组，务必核对实体行序和关系编号。研究快照按名称索引得到 129,262 个实体、30 类关系、8,100,498 条有向记录，校验值见[英文说明](DATA.md)。

**只有图谱 CSV。** 在新目录内仅放 `kg.csv`，运行 `python -m tracekg.distmult --folder private/prime --steps 445356 --device cuda`。此步骤开销较大。原向量来自运行到第 445,356 次参数更新时的 DistMult 快照，128 维、随机种子 2026、批量 512、Adam 学习率 0.005。重新训练可能产生不同向量，不能保证逐值一致。

**按队列运行。** 以下命令以 ADNI 为例。另两个队列分别替换名称。准备和构图会更新中间文件，请使用新的工作目录。

```console
python -m tracekg.graph ADNI
python -m tracekg.check ADNI
python -m tracekg.train ADNI --arms T5 Full hardprime C5
python -m tracekg.evaluate --cohorts ADNI --arms T5 Full hardprime C5
```

`check` 只检查样本数、类别、维度、折覆盖和图谱统计。`T5` 是完整 TRACE-KG，`Full` 固定读取方式并读取完整任务邻域，`hardprime` 是原固定触发框架，`C5` 保留查询和五个位置但去掉外部图谱。输出在 `runs/main/`。更换试验用新的 `--out` 目录，避免混用预测。

DemRKG 对照需另外准备队列专用的图和权重。GraphCare-BAT 需要类型索引和关系向量，TabICLv2 需要另外取得模型。详见[完整步骤](METHODS.md)。
