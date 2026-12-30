# aigov —— 面向「人工智能治理」研究热点的题录计量分析工具

## 1. 项目名称及要解决的科研问题

本项目是一个可复现的 Python 命令行工具，对知网（CNKI）导出的「人工智能治理」主题文献题录做计量分析，回答以下科研问题：

> **2020—2026 年间，「人工智能治理」领域的研究热点、年度趋势与关键词共现结构是怎样的？**

完整流程：**题录读入 → 去重与字段清洗 → 关键词词频统计 → 年度发文趋势 → 关键词共现分析 → 论文风格图表与汇总表输出**。

## 2. 数据来源和使用许可

- **来源**：中国知网（CNKI），检索式 `主题 = 人工智能治理`，导出格式 **RefWorks**。
- **范围**：2020—2026 年，每年抽样 20 篇，共 **140 篇期刊论文**。
- **许可**：仅使用题录元数据（标题、作者、关键词、期刊、摘要等），不包含正文，用于教学与科研分析。详见 [data/DATA.md](data/DATA.md)。

## 3. 项目目录结构

```
aigov/
├── README.md                 # 本文件
├── pyproject.toml            # 依赖与 Python 版本声明
├── config.example.yaml       # 示例配置（复制为 config.yaml 使用）
├── .gitignore
├── DECLARATION.md            # 原创与诚信声明
├── src/aigov/
│   ├── __init__.py
│   ├── __main__.py           # 命令行入口：python -m aigov run --config ...
│   ├── io.py                 # ① 读入：RefWorks 解析 + 自定义类
│   ├── processing.py         # ② 清洗：类型过滤 / 去重 / 关键词规范化
│   ├── analysis.py           # ③ 分析：词频 / 年度趋势 / 共现
│   └── visualization.py      # ④ 画图：论文风格图表
├── tests/                    # pytest 测试（13 个）
│   ├── conftest.py
│   ├── test_processing.py
│   └── test_analysis.py
├── data/
│   ├── raw/cnki_ai_governance.txt    # 原始题录
│   ├── sample/sample_refworks.txt    # 已知答案小样本（用于验证）
│   └── DATA.md                       # 数据说明
├── results/                  # 运行结果
│   ├── figures/              # 3 张 PNG 图
│   ├── tables/               # 4 张 CSV 汇总表
│   └── run.log               # 分析报告日志
└── docs/
    ├── AI_USAGE.md           # AI 使用记录
    ├── GIT_HISTORY.md        # 提交历史
    ├── TESTING.md            # 测试说明与结果
    └── report.pdf            # 简短项目报告（≤2 页）
```

## 4. 环境安装步骤

要求 **Python 3.10+**（开发环境为 Python 3.12）。

```bash
# 1) 克隆仓库
git clone <仓库地址>
cd aigov

# 2) 创建虚拟环境（可选但推荐）
python -m venv .venv
# Windows 激活：.venv\Scripts\activate
# macOS/Linux 激活：source .venv/bin/activate

# 3) 安装本项目（含依赖 matplotlib、pyyaml）
pip install -e .

# 4) 安装测试依赖
pip install -e ".[dev]"
```

## 5. 最小运行示例和完整复现命令

```bash
# 复制示例配置（config.yaml 已加入 .gitignore）
cp config.example.yaml config.yaml

# 一键运行完整流程
python -m aigov run --config config.yaml
```

命令会依次完成读入 → 清洗 → 分析 → 画图 → 输出汇总表与 run.log。

## 6. 输入、输出文件说明

**输入**

| 文件 | 说明 |
|---|---|
| `config.yaml` | 运行参数：输入路径、输出路径、停用词、Top N 等 |
| `data/raw/cnki_ai_governance.txt` | 知网 RefWorks 格式题录（140 条） |

**输出**（全部由 `python -m aigov run` 生成到 `results/`）

| 文件 | 说明 |
|---|---|
| `results/figures/yearly_trend.png` | 年度发文趋势折线图 |
| `results/figures/keyword_frequency.png` | 高频关键词横向柱状图 |
| `results/figures/co_occurrence_heatmap.png` | 关键词共现热力图 |
| `results/tables/keyword_frequency.csv` | 关键词词频汇总表 |
| `results/tables/yearly_trend.csv` | 年度发文量汇总表 |
| `results/tables/co_occurrence_pairs.csv` | 关键词共现对汇总表 |
| `results/tables/summary.csv` | 清洗统计汇总表 |
| `results/run.log` | 分析报告（控制台同款） |

## 7. 主要结果展示

- **年度趋势**：2020—2026 年每年 20 篇（因抽样方式所致，见局限）。
- **高频关键词（排除停用词「人工智能」后）**：生成式人工智能(15)、数据治理(10)、全球治理(8)、伦理治理(6)、社会治理(6)……
- **关键词共现**：意识形态安全↔生成式人工智能、大数据↔数据治理、治理↔生成式人工智能 等。

完整结果见 `results/run.log` 与 `results/tables/`。

## 8. 已知限制和常见问题

- **每年抽样 20 篇，非全量**：知网导出按年封顶，故年度趋势呈平台状，不能反映真实发文增长。
- **18 篇无关键词**：从词频与共现分析中自然排除，但仍计入年度趋势。
- **检索主题词「人工智能」词频 66 次**：在共现与关键词图中作为停用词排除，避免其"霸榜"掩盖真实热点。
- **样本偏小（122 篇含关键词）**：共现矩阵较稀疏，结论宜作探索性解读。

**常见问题**

- *中文图乱码？* 已内置微软雅黑/黑体字体设置，若仍乱码请确认系统装有中文字体。
- *运行报"找不到配置文件"？* 确认已执行 `cp config.example.yaml config.yaml`。

## 9. AI 使用说明及报告的对应位置

- AI 使用记录：见 [docs/AI_USAGE.md](docs/AI_USAGE.md)。
- 项目报告：见 [docs/report.pdf](docs/report.pdf)。
- 测试说明：见 [docs/TESTING.md](docs/TESTING.md)。
