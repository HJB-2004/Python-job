# 测试说明（TESTING.md）

## 运行命令

```bash
python -m pytest tests/ -v
```

## 最终测试运行结果

```
platform win32 -- Python 3.12.10, pytest-9.2.0
collected 13 items

tests/test_analysis.py::test_yearly_trend_known_answer        PASSED
tests/test_analysis.py::test_keyword_frequency_known_answer   PASSED
tests/test_analysis.py::test_co_occurrence_pairs_known_answer PASSED
tests/test_analysis.py::test_co_occurrence_matrix_symmetric   PASSED
tests/test_analysis.py::test_keyword_frequency_exclude_stopwords PASSED
tests/test_processing.py::test_load_sample_normal             PASSED
tests/test_processing.py::test_process_deduplicate_and_missing PASSED
tests/test_processing.py::test_normalize_keyword_fullwidth_lower PASSED
tests/test_processing.py::test_clean_keywords_dedup_within_record PASSED
tests/test_processing.py::test_normalize_title_strips_punctuation PASSED
tests/test_processing.py::test_load_missing_file             PASSED
tests/test_processing.py::test_load_empty_file               PASSED
tests/test_processing.py::test_filter_by_type_excludes       PASSED

============================= 13 passed in 0.05s ==============================
```

## 覆盖情况

| 要求 | 对应测试 |
|---|---|
| 正常输入 | `test_load_sample_normal` |
| 边界情况 | `test_clean_keywords_dedup_within_record`、`test_normalize_title_strips_punctuation`、`test_co_occurrence_matrix_symmetric` |
| 异常 / 非法输入 | `test_load_missing_file`、`test_load_empty_file` |
| 核心计算正确性 | `test_process_deduplicate_and_missing`、`test_yearly_trend_known_answer`、`test_keyword_frequency_known_answer`、`test_co_occurrence_pairs_known_answer` |

所有「核心计算正确性」测试均使用 `data/sample/sample_refworks.txt`（人工构造、含重复标题 / 全角分号 / 重复关键词 / 缺关键词等脏数据），以手工核算的已知答案作为断言依据，确保测试不是「只检查程序不报错」的空测试。
