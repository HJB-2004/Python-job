"""清洗模块测试：覆盖正常输入、边界、异常与核心正确性。"""

import pytest

from aigov.io import BibliographicRecord, load_records
from aigov.processing import (
    clean_keywords,
    filter_by_type,
    normalize_keyword,
    normalize_title,
    process,
)


def test_load_sample_normal(sample_file):
    """正常输入：小样本应解析出 6 条记录。"""
    records = load_records(sample_file)
    assert len(records) == 6
    assert all(r.record_type == "Journal Article" for r in records)


def test_process_deduplicate_and_missing(sample_records):
    """核心正确性：去重 1 条、缺关键词 1 条、最终剩余 5 条。"""
    result = process(sample_records, include_types=["Journal Article"])
    assert result.total_raw == 6
    assert result.removed_duplicates == 1
    assert result.missing_keywords == 1
    assert len(result.records) == 5


def test_normalize_keyword_fullwidth_lower():
    """关键词规范化：全角英文转半角并小写。"""
    assert normalize_keyword("ＡＩ伦理") == "ai伦理"


def test_clean_keywords_dedup_within_record():
    """边界情况：同一篇文献内重复关键词去重、空串剔除、首尾空白去除。"""
    assert clean_keywords(["治理", "治理", "", " 数据治理 "]) == ["治理", "数据治理"]


def test_normalize_title_strips_punctuation():
    """边界情况：标题末尾标点与空白应被去掉，便于去重。"""
    assert normalize_title("人工智能治理。 ") == "人工智能治理"


def test_load_missing_file():
    """异常输入：文件不存在时抛出 FileNotFoundError。"""
    with pytest.raises(FileNotFoundError):
        load_records("不存在_的_文件.txt")


def test_load_empty_file(tmp_path):
    """异常输入：空文件抛出 ValueError。"""
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        load_records(empty)


def test_filter_by_type_excludes():
    """类型过滤：只保留指定类型，排除报纸等非学术文献。"""
    records = [
        BibliographicRecord(record_type="Journal Article", title="论文A"),
        BibliographicRecord(record_type="Newspaper Article", title="新闻B"),
    ]
    kept, removed = filter_by_type(records, ["Journal Article"])
    assert removed == 1
    assert [r.title for r in kept] == ["论文A"]
