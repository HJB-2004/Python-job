"""分析模块：关键词词频、年度发文趋势、关键词共现。

流水线第③步，对清洗后的文献做统计计算，输出可直接画图、做表的结构化结果。
三个函数都支持 ``exclude`` 参数传入停用词，避免检索主题词在结果中“霸榜”。
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Dict, List, Sequence, Tuple

from .io import BibliographicRecord


def _counter_without(
    records: Sequence[BibliographicRecord],
    exclude: Sequence[str] | None,
) -> Counter:
    """统计关键词词频，并可选地排除停用词。"""
    counter: Counter = Counter()
    skip = set(exclude or [])
    for record in records:
        counter.update(k for k in record.keywords if k not in skip)
    return counter


def keyword_frequency(
    records: Sequence[BibliographicRecord],
    top_n: int | None = None,
    exclude: Sequence[str] | None = None,
) -> List[Tuple[str, int]]:
    """统计关键词词频，返回 ``(关键词, 频次)`` 按频次降序的列表。

    Args:
        records: 清洗后的文献列表。
        top_n: 只保留前 ``top_n`` 个；为 ``None`` 时返回全部。
        exclude: 停用词列表，统计时跳过这些词。

    Note:
        无关键词的记录自然不计入（其关键词列表为空）。
    """
    items = _counter_without(records, exclude).most_common()
    if top_n is not None:
        items = items[:top_n]
    return items


def yearly_trend(records: Sequence[BibliographicRecord]) -> Dict[int, int]:
    """统计各年份发文量，返回 ``{年份: 篇数}`` 升序字典。

    年份缺失（``None``）的记录不计入。
    """
    counter: Counter = Counter()
    for record in records:
        if record.year is not None:
            counter[record.year] += 1
    return dict(sorted(counter.items()))


def co_occurrence_pairs(
    records: Sequence[BibliographicRecord],
    min_freq: int = 1,
    top_n: int | None = None,
    exclude: Sequence[str] | None = None,
) -> List[Tuple[Tuple[str, str], int]]:
    """统计关键词共现，返回 ``((词A, 词B), 共现次数)`` 按次数降序。

    共现指两个关键词同时出现在同一篇文献的关键词列表中。
    只统计出现次数 ``>= min_freq`` 的关键词，避免长尾噪声。

    Args:
        records: 清洗后的文献列表。
        min_freq: 关键词至少出现多少次才纳入共现统计。
        top_n: 只保留前 ``top_n`` 对。
        exclude: 停用词列表，不纳入共现统计。
    """
    freq = _counter_without(records, exclude)
    keep = {k for k, c in freq.items() if c >= min_freq}

    pair_counter: Counter = Counter()
    for record in records:
        keywords = sorted(k for k in record.keywords if k in keep)
        for a, b in combinations(keywords, 2):
            pair_counter[(a, b)] += 1

    items = pair_counter.most_common()
    if top_n is not None:
        items = items[:top_n]
    return items


def co_occurrence_matrix(
    records: Sequence[BibliographicRecord],
    top_n: int = 20,
    exclude: Sequence[str] | None = None,
) -> Tuple[List[str], List[List[int]]]:
    """构建高频关键词的共现矩阵，用于画热力图。

    Args:
        records: 清洗后的文献列表。
        top_n: 只取词频最高的前 ``top_n`` 个关键词。
        exclude: 停用词列表，不纳入矩阵。

    Returns:
        ``(关键词列表, 对称共现矩阵)``。矩阵第 i 行第 j 列为关键词 i 与 j
        同时出现的文献数；对角线为 0（关键词不与自身共现）。
    """
    freq = _counter_without(records, exclude)
    keywords = [k for k, _ in freq.most_common(top_n)]
    index = {k: i for i, k in enumerate(keywords)}
    n = len(keywords)
    matrix = [[0] * n for _ in range(n)]
    for record in records:
        kws = [k for k in record.keywords if k in index]
        for a, b in combinations(kws, 2):
            i, j = index[a], index[b]
            matrix[i][j] += 1
            matrix[j][i] += 1
    return keywords, matrix
