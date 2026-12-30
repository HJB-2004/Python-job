"""命令行入口。

用法::

    python -m aigov run --config config.yaml

执行完整流程：读入 -> 清洗 -> 分析 -> 图表与汇总结果输出。
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Sequence

import yaml

from .analysis import (
    co_occurrence_matrix,
    co_occurrence_pairs,
    keyword_frequency,
    yearly_trend,
)
from .io import load_records
from .processing import ProcessingResult, process
from .visualization import (
    plot_co_occurrence_heatmap,
    plot_keyword_frequency,
    plot_yearly_trend,
)


def load_config(path: str | Path) -> dict:
    """读取 YAML 配置文件，返回嵌套字典。"""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"找不到配置文件：{p}")
    with open(p, encoding="utf-8") as f:
        config = yaml.safe_load(f)
    if not isinstance(config, dict):
        raise ValueError(f"配置文件格式不正确（应为键值映射）：{p}")
    return config


def _resolve(base_dir: Path, path: str | None) -> Path | None:
    """把配置里的相对路径解析成绝对路径（相对于配置文件所在目录）。"""
    if not path:
        return None
    return (base_dir / path).resolve()


def write_csv(path: Path, header: Sequence[str], rows: Sequence[Sequence]) -> None:
    """写 UTF-8 CSV（带 BOM，Excel 打开中文不乱码）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def _build_report(
    config_path: str,
    result: ProcessingResult,
    freq: List,
    trend: dict,
    pairs: List,
    stopwords: Sequence[str],
    min_freq: int,
    top_n: int,
    out_figures: Path,
    out_tables: Path,
) -> str:
    """拼装一份可读的分析报告文本（写进 run.log 并打印到控制台）。"""
    lines = [
        "=" * 52,
        "aigov 分析报告",
        f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"配置文件: {config_path}",
        "=" * 52,
        "",
        f"[数据清洗] {result.summary()}",
        f"停用词: {', '.join(stopwords) if stopwords else '（无）'}",
        "",
        "[年度发文趋势]",
    ]
    for year, n in sorted(trend.items()):
        lines.append(f"  {year} 年: {n} 篇")
    lines.append("")
    lines.append(f"[高频关键词 Top {min(top_n, len(freq))}]（已排除停用词）")
    for kw, n in freq[:top_n]:
        lines.append(f"  {n:3d}  {kw}")
    lines.append("")
    lines.append(f"[关键词共现 Top {min(top_n, len(pairs))}]（出现 >= {min_freq} 次）")
    for (a, b), n in pairs:
        lines.append(f"  {a} <-> {b} : {n} 次")
    lines.append("")
    lines.append("[输出文件]")
    lines.append(f"  图表: {out_figures}")
    lines.append(f"  汇总表: {out_tables}")
    lines.append("")
    lines.append("完成。")
    return "\n".join(lines)


def run(config_path: str | Path) -> int:
    """执行完整分析流程。"""
    config = load_config(config_path)
    base_dir = Path(config_path).resolve().parent

    # 从配置读取路径与参数（不硬编码绝对路径）
    input_file = _resolve(base_dir, config.get("input", {}).get("file"))
    out_figures = _resolve(
        base_dir, config.get("output", {}).get("figures", "results/figures")
    )
    out_tables = _resolve(
        base_dir, config.get("output", {}).get("tables", "results/tables")
    )
    out_log = _resolve(base_dir, config.get("output", {}).get("log", "results/run.log"))
    if input_file is None or out_figures is None or out_tables is None or out_log is None:
        raise ValueError("配置文件缺少 input.file 或 output.* 路径")

    include_types = config.get("filter", {}).get("include_types", [])
    analysis = config.get("analysis", {})
    top_n = int(analysis.get("top_n", 20))
    min_freq = int(analysis.get("min_keyword_freq", 3))
    stopwords = list(analysis.get("stopwords", []))

    # 1. 读入
    records = load_records(input_file)
    # 2. 清洗
    result = process(records, include_types=include_types)
    # 3. 分析
    freq = keyword_frequency(result.records, exclude=stopwords)
    trend = yearly_trend(result.records)
    pairs = co_occurrence_pairs(
        result.records, min_freq=min_freq, top_n=top_n, exclude=stopwords
    )
    keywords, matrix = co_occurrence_matrix(result.records, top_n=12, exclude=stopwords)

    # 4. 图表
    plot_yearly_trend(trend, out_figures / "yearly_trend.png")
    plot_keyword_frequency(freq, out_figures / "keyword_frequency.png", top_n=top_n)
    plot_co_occurrence_heatmap(keywords, matrix, out_figures / "co_occurrence_heatmap.png")

    # 5. 汇总表
    write_csv(out_tables / "keyword_frequency.csv", ["关键词", "频次"], freq)
    write_csv(out_tables / "yearly_trend.csv", ["年份", "发文量"], sorted(trend.items()))
    write_csv(
        out_tables / "co_occurrence_pairs.csv",
        ["词A", "词B", "共现次数"],
        [(a, b, n) for (a, b), n in pairs],
    )
    write_csv(
        out_tables / "summary.csv",
        ["指标", "数值"],
        [
            ("原始条数", result.total_raw),
            ("排除类型条数", result.removed_by_type),
            ("去重删除条数", result.removed_duplicates),
            ("剩余条数", len(result.records)),
            ("缺关键词条数", result.missing_keywords),
            ("关键词总条数", result.keyword_entries),
            ("停用词", "、".join(stopwords) if stopwords else "（无）"),
        ],
    )

    # 6. 报告日志
    report = _build_report(
        str(config_path), result, freq, trend, pairs, stopwords, min_freq, top_n,
        out_figures, out_tables,
    )
    out_log.parent.mkdir(parents=True, exist_ok=True)
    out_log.write_text(report, encoding="utf-8")
    print(report)
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """解析命令行参数并分发到对应子命令。"""
    parser = argparse.ArgumentParser(
        prog="aigov",
        description="面向人工智能治理研究热点的题录计量分析工具",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="运行完整分析流程")
    run_parser.add_argument(
        "--config", "-c", default="config.yaml", help="配置文件路径（默认 config.yaml）"
    )
    args = parser.parse_args(argv)

    try:
        if args.command == "run":
            return run(args.config)
    except FileNotFoundError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    except yaml.YAMLError as exc:
        print(f"[错误] 配置文件解析失败：{exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - 顶层兜底，给出友好提示
        print(f"[错误] 运行失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
