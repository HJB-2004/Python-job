"""可视化模块：生成论文风格图表（年度趋势、高频关键词、共现热力图）。

流水线第④步，把分析结果画成 PNG 图保存到结果目录。
配色采用色盲友好的蓝绿色系，保证灰度打印也清晰可辨。
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")  # 无界面后端：直接保存图片，不弹窗

import matplotlib.pyplot as plt

#: 色盲友好的蓝绿色系
COLOR_MAIN = "#2c6fbb"
COLOR_BAR = "#4d9de0"
COLORMAP = "YlGnBu"


def _setup_chinese_font() -> None:
    """设置中文字体，避免中文显示成方框（乱码）。"""
    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "SimHei",
        "SimSun",
        "Arial Unicode MS",
    ]
    plt.rcParams["axes.unicode_minus"] = False  # 正确显示负号


def _save(fig, out_path: str | Path) -> None:
    """统一保存图片：高分辨率 + 紧凑布局，再关闭避免内存泄漏。"""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def plot_yearly_trend(trend: Dict[int, int], out_path: str | Path) -> None:
    """画年度发文量折线图。

    Args:
        trend: ``{年份: 篇数}`` 字典。
        out_path: 输出图片路径。
    """
    _setup_chinese_font()
    years = sorted(trend)
    counts = [trend[y] for y in years]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(years, counts, marker="o", color=COLOR_MAIN, linewidth=2, markersize=6)
    ax.set_xlabel("发表年份")
    ax.set_ylabel("发文量（篇）")
    ax.set_title("人工智能治理研究年度发文趋势")
    ax.set_xticks(years)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(0, max(counts) * 1.2 if counts else 1)
    _save(fig, out_path)


def plot_keyword_frequency(
    freq: Sequence[Tuple[str, int]],
    out_path: str | Path,
    top_n: int = 15,
) -> None:
    """画高频关键词横向柱状图（中文标签横排更清晰）。

    Args:
        freq: ``(关键词, 频次)`` 列表，已按频次降序。
        out_path: 输出图片路径。
        top_n: 最多显示前 ``top_n`` 个。
    """
    _setup_chinese_font()
    items = list(freq)[:top_n]
    keywords = [k for k, _ in items][::-1]  # 反转，让最大的在最上面
    counts = [c for _, c in items][::-1]

    fig, ax = plt.subplots(figsize=(8, max(3, 0.45 * len(keywords))))
    ax.barh(keywords, counts, color=COLOR_BAR)
    ax.set_xlabel("出现次数")
    ax.set_title(f"高频关键词（Top {len(keywords)}，已排除停用词）")
    for i, c in enumerate(counts):
        ax.text(c, i, f" {c}", va="center", fontsize=9)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, max(counts) * 1.15 if counts else 1)
    _save(fig, out_path)


def plot_co_occurrence_heatmap(
    keywords: Sequence[str],
    matrix: Sequence[Sequence[int]],
    out_path: str | Path,
) -> None:
    """画高频关键词共现热力图。

    Args:
        keywords: 关键词列表（与矩阵行列对应）。
        matrix: 对称共现矩阵。
        out_path: 输出图片路径。
    """
    _setup_chinese_font()
    n = len(keywords)
    size = max(6, n * 0.9)

    fig, ax = plt.subplots(figsize=(size, size))
    im = ax.imshow(matrix, cmap=COLORMAP)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(keywords, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(keywords, fontsize=8)
    ax.set_title("高频关键词共现矩阵（对角线为 0）")
    for i in range(n):
        for j in range(n):
            if matrix[i][j] > 0:
                ax.text(j, i, str(matrix[i][j]), ha="center", va="center", fontsize=7)
    fig.colorbar(im, ax=ax, label="共现文献数", fraction=0.046, pad=0.04)
    _save(fig, out_path)
