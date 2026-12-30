"""分析模块测试：核心计算正确性（用小样本已知答案对答案）。"""

from aigov.analysis import (
    co_occurrence_matrix,
    co_occurrence_pairs,
    keyword_frequency,
    yearly_trend,
)
from aigov.processing import process


def _processed(sample_records):
    """清洗小样本，返回可用于分析的记录列表。"""
    return process(sample_records, include_types=["Journal Article"]).records


def test_yearly_trend_known_answer(sample_records):
    """核心正确性：年度发文趋势与手工答案一致。"""
    expected = {2020: 1, 2023: 1, 2024: 2, 2025: 1}
    assert yearly_trend(_processed(sample_records)) == expected


def test_keyword_frequency_known_answer(sample_records):
    """核心正确性：词频与手工答案一致（治理=2，总频次=8）。"""
    freq = dict(keyword_frequency(_processed(sample_records)))
    assert freq["治理"] == 2
    assert freq["人工智能"] == 1
    assert sum(freq.values()) == 8


def test_co_occurrence_pairs_known_answer(sample_records):
    """核心正确性：共现对共 4 对、每对各 1 次。"""
    pairs = co_occurrence_pairs(_processed(sample_records), min_freq=1)
    assert len(pairs) == 4
    assert all(n == 1 for _, n in pairs)


def test_co_occurrence_matrix_symmetric(sample_records):
    """边界情况：共现矩阵应对称，且对角线为 0。"""
    keywords, matrix = co_occurrence_matrix(_processed(sample_records), top_n=10)
    n = len(keywords)
    assert n == 7  # 小样本清洗后共 7 个不同关键词
    for i in range(n):
        assert matrix[i][i] == 0
        for j in range(n):
            assert matrix[i][j] == matrix[j][i]


def test_keyword_frequency_exclude_stopwords(sample_records):
    """停用词：exclude 指定词后，该词不再出现在词频结果中。"""
    freq = dict(keyword_frequency(_processed(sample_records), exclude=["治理"]))
    assert "治理" not in freq
    assert freq["人工智能"] == 1
