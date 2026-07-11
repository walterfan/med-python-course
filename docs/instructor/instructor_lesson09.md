# 讲师手册 · 第 09 课《PDF 里的字，我要抠出来》

## 🎯 教学目标
- 会下载文件、用 PyMuPDF 提取 PDF 文本
- 理解版权/开放获取边界

## ⏱️ 时间分配
钩子8 / 概念25 / 演示25 / 练习42 / AI 10 / 收尾10
⚠️ **本课需联网**。

## 🎬 钩子
"一篇篇下载、复制粘贴正文，手都点酸——让程序批量抠字，为下一课 AI 总结备料。"

## 🧠 讲解要点
1. 下载：`requests.get` → `dest.write_bytes(r.content)`。
2. PyMuPDF(`fitz`)：`open` → 遍历 page → `get_text()`。
3. **扫描版 PDF 抠不出字**：因为是图片，需要 OCR（pytesseract），点到为止。
4. 用 arXiv 开放论文做示例，规避版权。

## ⚠️ 易错点
- import 名是 `fitz` 不是 `pymupdf`（易困惑）
- 扫描件抽出空文本 → 解释原因
- 大 PDF 内存/耗时 → 只取前 N 页/字符演示

## ❓ 常见学生问题
- **Q: 为什么有的 PDF 抠不出字？** A: 它是扫描图片，不是文字层，要 OCR。
- **Q: 能下载知网/付费论文吗？** A: 不能绕过版权，只处理开放获取或你有权限的。

## ⚠️ 合规强调（务必讲）
只下载 Open Access 文献；受版权保护的走正规渠道。这是学术诚信底线。

## 🖊️ 演示脚本
```bash
uv run python lessons/lesson09_pdf/extract.py
```

## ✅ 练习答案要点
1. 参考文献：找 "References" 关键词后截取
2. 词频：`Counter(text.lower().split()).most_common(20)`
3. OCR：了解 pytesseract + pdf2image 即可
