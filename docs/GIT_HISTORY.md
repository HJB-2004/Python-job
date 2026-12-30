* cd3bb41 (HEAD -> main) config: 添加示例配置 config.example.yaml
* 9ee1b59 (tag: v1.0, origin/main) docs: 导出提交历史 GIT_HISTORY.md
* 4325356 chore: 提交运行结果（图表、汇总表、日志）
*   f108ec3 Merge branch 'feature/summary-table'
|\  
| * 9deb4b5 (feature/summary-table) feat: 新增清洗统计汇总表 summary.csv，便于复核清洗结果
|/  
* e3faca3 docs: 添加项目报告 report.pdf 与生成脚本
* c15869f docs: 添加测试说明 TESTING.md 与诚信声明 DECLARATION.md
* 55ffe30 docs: 添加 AI_USAGE.md 记录 AI 使用与审查过程
* 6fd411a docs: 添加 DATA.md 数据说明（来源、字段、清洗、局限）
* af95efa docs: 编写 README 使用说明（含安装、运行、复现步骤）
* 8447f4a data: 添加知网题录原始数据（140 条，2020-2026）
* 73450a9 data: 添加已知答案小样本数据，用于正确性验证
* 9387266 test: 添加 pytest 测试套件（13 个，覆盖正常/边界/异常/正确性）
* 8da2e61 feat: 实现命令行入口（__main__.py）：python -m aigov run
* 188a12b feat: 实现可视化模块（visualization.py）：三张论文风格图
* 3778e2d feat: 实现分析模块（analysis.py）：关键词词频、年度趋势、共现
* 1fae6fc feat: 实现数据清洗（processing.py）：类型过滤、去重、关键词规范化
* 296cb61 feat: 实现题录读取与解析（io.py），引入 BibliographicRecord 数据类
* 338eb66 build: 添加 pyproject.toml 声明依赖与 Python 3.10+ 版本
* 862ba3b chore: 初始化项目结构与 .gitignore，排除虚拟环境与缓存
