"""pytest 公共配置与夹具：把 src 加入搜索路径，并提供小样本数据。"""

from pathlib import Path
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC = PROJECT_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from aigov.io import load_records  # noqa: E402


@pytest.fixture
def sample_file() -> Path:
    """小样本题录文件路径（人工构造、含已知答案的脏数据）。"""
    return PROJECT_ROOT / "data" / "sample" / "sample_refworks.txt"


@pytest.fixture
def sample_records(sample_file):
    """加载小样本，返回 6 条原始记录（每条测试独立一份）。"""
    return load_records(sample_file)
