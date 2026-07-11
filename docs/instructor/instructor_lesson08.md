# 讲师手册 · 第 08 课《文献看不完？让爬虫先帮你挑》

## 🎯 教学目标
- 理解 HTTP 请求、API、JSON
- 会调用 PubMed E-utilities 检索文献

## ⏱️ 时间分配
钩子8 / 概念28 / 演示25 / 练习39 / AI 10 / 收尾10
⚠️ **本课需联网**，课前测试。

## 🎬 钩子
"PubMed 一搜几千篇，一篇篇点看到眼瞎——让程序先帮你把清单拉回来。"

## 🧠 讲解要点
1. **API 是什么**：网站给程序用的"点菜窗口"，PubMed 的 E-utilities 免费开放。
2. `requests.get(url, params=...)`：发请求、`params` 是查询参数。
3. `esearch` 拿 ID 列表 → `esummary` 拿详情，两步走。
4. JSON = 嵌套的字典/列表，用键逐层取值。
5. `raise_for_status()`：请求失败早暴露。

## ⚠️ 易错点
- 请求过快被限流 → NCBI 建议每秒≤3次，可加 `time.sleep`，或申请 API key 提额
- 网络超时 → 设 `timeout=20`
- JSON 结构不熟 → 先 `print(r.json())` 看结构再取值

## ❓ 常见学生问题
- **Q: 这算爬虫吗？合法吗？** A: 用官方 API 完全合法，比爬网页更规范。
- **Q: 要付费吗？** A: 免费，但有频率限制；API key 可提额。

## 🖊️ 演示脚本
```bash
uv run python lessons/lesson08_pubmed/search.py "diabetes machine learning"
```
现场换成学生自己的研究关键词，激发兴趣。

## ✅ 练习答案要点
1. 近5年：term 加 `AND 2021:2026[dp]`
2. 存CSV：收集结果 list → csv.writer
3. 自选关键词：巡场帮学生试
