# 第 14 集（大结局）《终极形态：科研自动化助手》

> 🎯 **本集痛点**：检索→下载→读→总结→整理，全程手动，一天没了。
> 🏆 **通关奖励**：把前 13 集的能力串成一个端到端"科研小助手"，并学会用 AI 迭代它。

## 你要学的
- 把小工具组装成 pipeline（检索 → 下载 → 提取 → 总结）。
- 用 opencode + 大模型进行"结对编程"，快速迭代真实项目。
- 项目工程化：`README`、`.env`、`.gitignore`、提交到 Git。

## 动手
```bash
# 完整版科研助手已实现（检索→下载→提取→总结→报告）
uv run python lessons/lesson14_capstone/research_assistant.py "AI radiology"
# 无 API Key 也能跑：自动降级，只出检索报告
# 生成的 report.md 就在 lessons/lesson14_capstone/ 下

# 跑单元测试（全 mock，无需 Key/网络）
uv run pytest lessons/lesson14_capstone/tests -q
```

## 参考实现说明
这一课的科研助手**已经是完整可运行的参考实现**，拆成 5 个模块：
- `search.py`：PubMed 检索（复用第 8 课）
- `acquire.py`：开放获取全文下载 + PDF 提取（复用第 9 课）
- `summarize.py`：LLM 翻译总结，无 Key 优雅降级（复用第 10 课）
- `report.py`：生成 Markdown「文献速览报告」
- `research_assistant.py`：CLI 入口，串联全流程 + 分层降级

**分层降级**是亮点：无 Key→只出检索报告；无全文→用摘要；单篇失败→跳过并标注。工具"永远能出东西"。

## 学生可拓展方向（加分）
1. 把报告做成 Streamlit 网页（第 7 课）。
2. 报告按年份/相关性排序、去重。
3. 接入向量嵌入升级第 11 课的检索（真 RAG）。
4. 支持中文文献库（注意授权与合规）。

## 用 opencode 迭代的示范
```bash
opencode
# "帮我把 research_assistant.py 扩展成：检索后自动下载前 3 篇开放获取 PDF，
#  提取正文，调用 LLM 生成中文摘要，最后写入 report.md。分步实现并解释。"
```

## 结业寄语
两周前你怕代码，现在代码怕你。
记住：工具替你省时间，是为了让你把时间花在**病人**和**真正的思考**上。
下课。🎓
