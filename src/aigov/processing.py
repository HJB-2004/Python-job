"""数据清洗模块：类型过滤、去重、关键词规范化。

流水线第②步，承接 :mod:`aigov.io` 解析出的文献，输出干净、可用于统计的记录，
并返回一份清洗摘要（供写入 run.log 与 DATA.md）。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Sequence, Tuple

from .io import BibliographicRecord


@dataclass
class ProcessingResult:
    """清洗结果：清洗后的记录 + 各环节的统计数字。"""

    records: List[BibliographicRecord]
    total_raw: int = 0            # 原始条数
    removed_by_type: int = 0      # 因文献类型被排除的条数
    removed_duplicates: int = 0   # 去重删除的条数
    missing_keywords: int = 0     # 清洗后关键词为空的条数
    keyword_entries: int = 0      # 清洗后关键词总条数

    def summary(self) -> str:
        """返回一段可读的清洗摘要，便于写进日志或 DATA.md。"""
        return (
            f"原始 {self.total_raw} 条 -> 排除类型 {self.removed_by_type} 条"
            f" -> 去重 {self.removed_duplicates} 条 -> 剩余 {len(self.records)} 条；"
            f"其中 {self.missing_keywords} 条无关键词，关键词总条数 {self.keyword_entries}。"
        )


def _fullwidth_to_halfwidth(text: str) -> str:
    """把全角 ASCII 字符（如 ＡＢＣ１２３；）转成半角，便于统一比较。"""
    result: List[str] = []
    for ch in text:
        code = ord(ch)
        if code == 0x3000:
            result.append(" ")
        elif 0xFF01 <= code <= 0xFF5E:
            result.append(chr(code - 0xFEE0))
        else:
            result.append(ch)
    return "".join(result)


def normalize_title(title: str) -> str:
    """规范化标题，用于去重比较。

    规则：全角转半角、英文转小写、合并连续空白、去掉末尾标点。
    """
    text = title.strip()
    text = _fullwidth_to_halfwidth(text)
    text = text.lower()
    text = text.replace("\u3000", " ")
    text = re.sub(r"\s+", " ", text).strip()
    text = text.rstrip("。．.!！?？:：;；,，、")
    return text.strip()


def normalize_keyword(keyword: str) -> str:
    """规范化单个关键词：全角转半角、英文转小写、去空白。"""
    text = keyword.strip()
    text = _fullwidth_to_halfwidth(text)
    text = text.lower()
    text = text.replace("\u3000", " ").strip()
    return text


def clean_keywords(keywords: Sequence[str]) -> List[str]:
    """清洗关键词列表：规范化 + 去空 + 去重（保留首次出现顺序）。"""
    cleaned: List[str] = []
    seen = set()
    for keyword in keywords:
        normalized = normalize_keyword(keyword)
        if not normalized:
            continue
        if normalized not in seen:
            seen.add(normalized)
            cleaned.append(normalized)
    return cleaned


def deduplicate(
    records: Sequence[BibliographicRecord],
) -> Tuple[List[BibliographicRecord], int]:
    """按规范化标题去重，返回 ``(去重后的列表, 删除条数)``。"""
    seen = set()
    result: List[BibliographicRecord] = []
    removed = 0
    for record in records:
        key = normalize_title(record.title)
        if not key:
            # 标题为空的异常记录：保留，交由后续人工检查，不当作重复误删
            result.append(record)
            continue
        if key in seen:
            removed += 1
        else:
            seen.add(key)
            result.append(record)
    return result, removed


def filter_by_type(
    records: Sequence[BibliographicRecord],
    include_types: Sequence[str],
) -> Tuple[List[BibliographicRecord], int]:
    """按文献类型过滤，只保留 ``include_types`` 中的类型。"""
    include = set(include_types or [])
    if not include:
        return list(records), 0
    result = [r for r in records if r.record_type in include]
    return result, len(records) - len(result)


def process(
    records: Sequence[BibliographicRecord],
    include_types: Sequence[str] | None = None,
) -> ProcessingResult:
    """完整清洗流程：类型过滤 -> 去重 -> 关键词清洗。"""
    total_raw = len(records)

    records, removed_type = filter_by_type(records, include_types or [])
    records, removed_dup = deduplicate(records)

    missing = 0
    entries = 0
    for record in records:
        record.keywords = clean_keywords(record.keywords)
        if not record.keywords:
            missing += 1
        entries += len(record.keywords)

    return ProcessingResult(
        records=records,
        total_raw=total_raw,
        removed_by_type=removed_type,
        removed_duplicates=removed_dup,
        missing_keywords=missing,
        keyword_entries=entries,
    )
