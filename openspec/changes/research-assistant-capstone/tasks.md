1|# 实施任务 · research-assistant-capstone
2|
3|> 目标：把第 14 课"科研小助手"补全为可运行、可测试、合规的端到端 pipeline。
4|> 验证基线：每个模块完成后 `uv run pytest -q` 通过；最终 CLI 能在真实网络下产出 report.md。
5|
6|## 1. 重构基础（把 L8/L9/L10 抽为可导入函数）
7|
8|- [x] 1.1 新建 `lessons/lesson14_capstone/search.py`，把 L8 的 `esearch/esummary` 逻辑抽为 `search_pubmed(term, retmax) -> list[dict]`，每条含 pmid/title/journal/date/doi/is_oa。验证：`uv run python -c "from lessons.lesson14_capstone.search import search_pubmed; print(search_pubmed('diabetes', 3))"` 返回 3 条。
9|- [x] 1.2 新建 `acquire.py`，实现 `find_oa_pdf(record) -> str|None`（仅开放获取）与 `extract_text(pdf_path) -> str`（PyMuPDF，扫描件返回空）。验证：对一篇 PMC OA 文献能下载并提取出非空文本。
10|- [x] 1.3 新建 `summarize.py`，实现 `summarize(text) -> str`：读取 `OPENAI_API_KEY`，无 Key 返回占位说明；低 temperature；结果含"AI 生成需人工复核"。验证：无 Key 时返回占位串且不抛异常。
11|- [x] 1.4 保持 L8/L9/L10 原示例文件可独立运行（不破坏教学连续性）。验证：`uv run python lessons/lesson08_pubmed/search.py "x"` 仍正常。
12|
13|## 2. 报告生成
14|
15|- [x] 2.1 新建 `report.py`，实现 `build_report(term, records) -> str`（Markdown 文本），文首含合规声明（开放获取/AI需复核/患者数据红线），逐篇含标题/期刊/年份/来源标注/总结或缺失原因。验证：传入含缺失总结的记录仍生成完整报告。
16|- [x] 2.2 实现 `write_report(md, path)` 写入 `report.md`。验证：文件生成且包含合规声明段落。
17|
18|## 3. CLI 串联与分层降级
19|
20|- [x] 3.1 重写 `research_assistant.py` 为 CLI 入口：解析关键词参数（缺省用示例词），依次调用 search→acquire→summarize→report，打印进度。验证：`uv run python lessons/lesson14_capstone/research_assistant.py "AI radiology"` 产出 report.md 并打印路径。
21|- [x] 3.2 实现分层降级：无 Key 跳过总结、无全文用摘要、单篇失败跳过并标注，任何情况都产出报告。验证：临时 unset OPENAI_API_KEY 运行仍生成报告且标注"未启用 LLM"。
22|- [x] 3.3 单篇网络/提取失败用 try/except 隔离，重试至多 2 次。验证：mock 一篇抛异常，其余篇仍进入报告。
23|
24|## 4. 测试（mock 网络与 LLM，无需真实 Key）
25|
26|- [x] 4.1 新建 `tests/` + `tests/test_search.py`：mock requests 返回固定 JSON，断言 `search_pubmed` 解析正确、空结果返回 []。
27|- [x] 4.2 `tests/test_acquire.py`：mock 下载与 fitz，断言无 OA 返回 None、扫描件返回空并标注。
28|- [x] 4.3 `tests/test_summarize.py`：unset Key 断言返回占位；mock client 断言含免责声明。
29|- [x] 4.4 `tests/test_report.py`：断言报告含合规声明、缺失总结条目有标注、结构完整。
30|- [x] 4.5 运行全部测试：`uv run pytest -q` 全绿；`uv run pytest --cov=lessons.lesson14_capstone --cov-report=term-missing` 查看覆盖率。
31|
32|## 5. 文档与收尾
33|
34|- [x] 5.1 更新 `docs/lesson14.md` 与讲师手册 `docs/instructor/instructor_lesson14.md`：把"作业提示"替换为"参考实现说明 + 学生可拓展方向（Streamlit化/排序去重/中文库）"。
35|- [x] 5.2 在 `README.md` 的运行示例中加入科研助手的完整命令与 report.md 说明。
36|- [x] 5.3 端到端真机验证：配置 Key + 联网跑一次，人工检查 report.md 质量；无 Key 跑一次确认降级。验证：两种模式均产出合理报告。
37|- [x] 5.4 用 `uv run ruff check lessons/lesson14_capstone` 通过静态检查。
38|