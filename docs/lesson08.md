# 第 08 集《文献看不完？让爬虫先帮你挑》

> 🎯 **本集痛点**：PubMed 一搜几千篇，一篇篇点开看到眼瞎。
> 🏆 **通关奖励**：关键词自动检索，一次拉回论文清单（标题+期刊+年份）。

## 你要学的
- HTTP 请求 `requests`：程序怎么"上网"。
- API 是什么：PubMed 的 E-utilities 免费接口。
- 解析 JSON 返回结果。

## 动手
```bash
uv run python lessons/lesson08_pubmed/search.py "diabetes machine learning"
```

## 课后练习
1. 改成检索近 5 年的文献（加 date 过滤）。
2. 把结果存成 CSV。
3. 检索你自己研究方向的关键词，看看有多少篇。

## 彩蛋
真正的高手不是读得快，是知道"哪些不用读"。
