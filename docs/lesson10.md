# 第 10 集《英文摘要？AI 三秒翻译+划重点》

> 🎯 **本集痛点**：英文摘要读到天亮，读完还抓不住重点。
> 🏆 **通关奖励**：调用大模型，自动翻译 + 提炼三条要点。

## 你要学的
- 怎么调用大模型 API（OpenAI 兼容接口，也支持国产/自建）。
- 用 `.env` 安全管理 API Key（**绝不写死在代码里**）。
- Prompt（提示词）怎么写才听话。

## 准备
```bash
cp .env.example .env    # 然后填入你的 OPENAI_API_KEY
```

## 动手
```bash
uv run python lessons/lesson10_llm/translate_summarize.py
```

## 课后练习
1. 让它把总结控制在 100 字以内。
2. 加一个"提取研究方法和样本量"的 prompt。
3. 对比 temperature=0 和 =1 的输出差异。

## ⚠️ 数据红线
**绝不要**把真实患者信息发给在线大模型。摘要脱敏、隐私第一。

## 彩蛋
Prompt 写得好，AI 少不了；Prompt 写得糊，AI 变废物。
