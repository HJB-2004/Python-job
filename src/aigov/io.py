"""读入并解析知网（RefWorks 格式）导出的题录数据。

RefWorks 格式约定：
- 每条文献由若干 ``标签 值`` 行组成，例如 ``YR 2026`` 表示发表年份；
- 相邻记录之间用一个空行分隔；
- 作者（A1）与关键词（K1）内部用分号 ``;`` 分隔。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


#: RefWorks 标签 -> 数据类属性名 的映射（只保留我们关心的字段）
_FIELD_MAP = {
    "RT": "record_type",
    "T1": "title",
    "JF": "journal",
    "YR": "year",
    "A1": "authors_raw",
    "AD": "affiliations",
    "K1": "keywords_raw",
    "AB": "abstract",
    "IS": "issue",
    "vo": "volume",
    "OP": "pages",
    "SN": "issn",
    "CN": "cn",
    "LA": "language",
    "DS": "source",
    "LK": "link",
    "DO": "doi",
}


@dataclass
class BibliographicRecord:
    """一篇文献题录（自定义类：把散乱的字段装成一个整齐的对象）。

    Attributes:
        record_type: 文献类型，如 ``"Journal Article"``。
        title: 标题。
        journal: 来源期刊。
        year: 发表年份（整数；缺失时为 ``None``）。
        authors: 作者列表（已按分号拆分、去空白）。
        keywords: 关键词列表（已按分号拆分、去空白）。
        abstract: 摘要。
    """

    record_type: str = ""
    title: str = ""
    journal: str = ""
    year: Optional[int] = None
    authors: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    abstract: str = ""
    affiliations: str = ""
    issue: str = ""
    volume: str = ""
    pages: str = ""
    issn: str = ""
    cn: str = ""
    language: str = ""
    source: str = ""
    link: str = ""
    doi: str = ""

    def __post_init__(self) -> None:
        """年份统一转成整数，方便后面按年统计。"""
        if self.year is None:
            return
        try:
            self.year = int(str(self.year).strip())
        except (ValueError, TypeError):
            self.year = None


class RefWorksParser:
    """把 RefWorks 格式文本解析成 ``BibliographicRecord`` 列表。"""

    def parse(self, text: str) -> List[BibliographicRecord]:
        """解析整段题录文本。

        Args:
            text: RefWorks 格式的完整文本，记录之间用空行分隔。

        Returns:
            解析出的文献列表（跳过空块）。
        """
        records: List[BibliographicRecord] = []
        for block in text.split("\n\n"):
            block = block.strip()
            if not block:
                continue
            records.append(self._parse_block(block))
        return records

    def _parse_block(self, block: str) -> BibliographicRecord:
        raw: dict = {}
        for line in block.splitlines():
            if " " not in line:
                continue
            tag, value = line.split(" ", 1)
            tag, value = tag.strip(), value.strip()
            if tag in _FIELD_MAP:
                raw[tag] = value
        return self._build_record(raw)

    def _build_record(self, raw: dict) -> BibliographicRecord:
        record = BibliographicRecord(
            record_type=raw.get("RT", ""),
            title=raw.get("T1", ""),
            journal=raw.get("JF", ""),
            year=raw.get("YR"),
            affiliations=raw.get("AD", ""),
            issue=raw.get("IS", ""),
            volume=raw.get("vo", ""),
            pages=raw.get("OP", ""),
            abstract=raw.get("AB", ""),
            issn=raw.get("SN", ""),
            cn=raw.get("CN", ""),
            language=raw.get("LA", ""),
            source=raw.get("DS", ""),
            link=raw.get("LK", ""),
            doi=raw.get("DO", ""),
        )
        record.authors = self._split(raw.get("A1", ""))
        record.keywords = self._split(raw.get("K1", ""))
        return record

    @staticmethod
    def _split(value: str) -> List[str]:
        """按分号拆分作者/关键词，统一中英文分号，去掉空白和空串。"""
        parts = [p.strip() for p in value.replace("；", ";").split(";")]
        return [p for p in parts if p]


def load_records(path: str | Path) -> List[BibliographicRecord]:
    """从文件读取并解析题录。

    Args:
        path: 题录文件路径。

    Returns:
        解析出的文献列表。

    Raises:
        FileNotFoundError: 文件不存在时抛出，便于上层给出友好提示。
        ValueError: 文件为空时抛出。
    """
    file = Path(path)
    if not file.exists():
        raise FileNotFoundError(f"找不到题录文件：{file}")
    text = file.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"题录文件为空：{file}")
    return RefWorksParser().parse(text)
