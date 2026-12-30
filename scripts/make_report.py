"""生成简短项目报告 docs/report.pdf（不超过 2 页）。

用法：从项目根目录运行 ``python scripts/make_report.py``。
"""

from pathlib import Path

from fpdf import FPDF
from matplotlib import font_manager


def _find_chinese_font() -> str:
    """通过 matplotlib 查找系统中文字体，避免硬编码字体绝对路径。"""
    for name in ("SimHei", "Microsoft YaHei", "SimSun", "KaiTi"):
        try:
            path = font_manager.findfont(name, fallback_to_default=False)
        except Exception:
            continue
        if path.endswith(".ttf"):
            return path
    raise FileNotFoundError("未找到可用的中文字体（SimHei / 微软雅黑 / 宋体）")


FONT = _find_chinese_font()
OUT = Path(__file__).resolve().parent.parent / "docs" / "report.pdf"

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_font("SimHei", "", FONT)
pdf.add_font("SimHei", "B", FONT)
pdf.add_page()


def title(text: str) -> None:
    pdf.set_font("SimHei", "B", 15)
    pdf.multi_cell(0, 8, text, align="C")
    pdf.ln(1)


def meta(text: str) -> None:
    pdf.set_font("SimHei", "", 10)
    pdf.multi_cell(0, 6, text, align="C")
    pdf.ln(3)


def heading(text: str) -> None:
    pdf.set_font("SimHei", "B", 11.5)
    pdf.multi_cell(0, 7, text)
    pdf.ln(1)


def body(text: str) -> None:
    pdf.set_font("SimHei", "", 10.5)
    pdf.multi_cell(0, 6, text)
    pdf.ln(2)


title("面向人工智能治理研究热点的题录计量分析")
meta("研究生 Python 期末大作业项目报告\n和佳宝（学号 S261233035）")

heading("一、科研问题与背景")
body(
    "生成式人工智能的快速迭代使“人工智能治理”成为近年来公共管理与科技政策领域的研究热点。"
    "本项目基于中国知网（CNKI）题录数据，运用文献计量方法，回答两个问题："
    "（1）2020—2026 年该领域的高频关键词与主题热点是什么？"
    "（2）年度发文趋势与关键词共现结构呈现何种特征？"
)

heading("二、数据来源与预处理")
body(
    "数据来自知网，检索式“主题=人工智能治理”，导出格式 RefWorks，"
    "2020—2026 年每年抽样 20 篇，共 140 篇期刊论文。预处理分三步："
    "按文献类型过滤（仅保留期刊论文）；按规范化标题去重（全角转半角、去末尾标点，本批 0 条重复）；"
    "关键词规范化（全角转半角、英文统一小写、去空去重）。"
    "140 条中有 18 条缺关键词，词频与共现分析中自然排除，年度趋势仍计入。"
)

heading("三、方法、程序流程和核心设计")
body(
    "程序采用“数据输入—清洗—分析—可视化”流水线，共五个模块：io.py（读入与解析）、"
    "processing.py（清洗）、analysis.py（分析）、visualization.py（绘图）、__main__.py（命令行入口）。"
    "入口命令为 python -m aigov run --config config.yaml。核心设计："
    "（1）自定义类 BibliographicRecord 抽象单篇题录；"
    "（2）配置驱动，参数（路径、停用词、Top N、随机种子）写入 config.yaml，不硬编码绝对路径；"
    "（3）停用词机制排除检索主题词。分析算法：Counter 统计词频；按年份分组计数得到趋势；"
    "对同一篇文献的关键词做两两组合，得到共现对与共现矩阵（以 min_freq 阈值过滤低频词）。"
)

heading("四、正确性验证方法")
body(
    "为保证结果可信，构造 6 条含脏数据的小样本（重复标题、全角分号、重复关键词、缺关键词、全角英文），"
    "以手工核算的已知答案为准（去重删除 1 条、“治理”词频 2 次、共现 4 对、关键词总频次 8），"
    "编写 pytest 测试 13 个，覆盖正常输入、边界、异常与核心计算正确性四类，全部通过。"
    "真实数据虽无重复，但去重逻辑经该小样本验证有效。"
)

heading("五、主要结果与解释")
body(
    "（1）年度趋势：2020—2026 年每年 20 篇，呈平台状（系抽样所致）。"
    "（2）高频关键词（排除停用词“人工智能”后）：生成式人工智能（15）、数据治理（10）、"
    "全球治理（8）、伦理治理（6）、社会治理（6）等。"
    "（3）关键词共现：意识形态安全与生成式人工智能、大数据与数据治理、治理与生成式人工智能等组合最为突出。"
    "结果表明，研究热点正由宏观的“人工智能治理”向“生成式人工智能、数据治理、意识形态安全”等细分议题延伸。"
)

heading("六、局限性、失败案例及后续改进")
body(
    "局限：样本为每年抽样 20 篇、非全量；仅覆盖中文期刊；含关键词的样本偏小（122 篇），"
    "共现矩阵较稀疏，结论宜作探索性解读。失败案例：首次导出的题录全为 2026 年网络首发并混入报纸，"
    "导致年度趋势无法分析，经重新按 RefWorks 格式导出修正。"
    "后续改进：引入 Web of Science 英文文献、扩大样本、增加主题聚类（如 LDA）与突发词检测。"
)

heading("七、参考文献、数据来源和外部代码引用")
body(
    "数据来源：中国知网 CNKI。软件与库：Python 3.12、matplotlib、PyYAML、pytest、fpdf2。"
    "AI 辅助：Claude Code（详见 docs/AI_USAGE.md）。"
    "本项目代码在 AI 辅助下生成，本人逐模块阅读、理解并验证。"
)

OUT.parent.mkdir(parents=True, exist_ok=True)
pdf.output(str(OUT))
print(f"已生成 {OUT}，共 {pdf.pages_count} 页")
