## Why

第 14 课的"科研小助手"目前只是一个 PubMed 检索脚本 + 一段"作业提示"，学生看不到完整的端到端流程长什么样。补全成一个真正可运行的 pipeline（检索 → 下载 → 提取 → 翻译总结 → 生成报告），既能作为大结局的示范工具，也能作为学生毕业设计的参考实现，把前 13 课的能力真正串起来。

## What Changes

- 新增一个可运行的端到端命令行工具：输入研究关键词，自动完成"检索 PubMed → 下载开放获取 PDF → 提取正文 → 调用 LLM 翻译+总结 → 生成 Markdown 文献速览报告"。
- 复用前面课程已验证的模块能力（第 8 课检索、第 9 课 PDF 提取、第 10 课 LLM），把它们重构为可导入的函数，避免代码重复。
- 增加健壮性处理：网络失败重试、无开放获取全文时优雅降级（只用摘要）、无 API Key 时跳过 LLM 步骤仍能产出检索报告。
- 严格遵守合规红线：仅下载开放获取文献；不处理任何真实患者数据；API Key 通过 `.env` 管理。
- 补充针对该工具的单元测试（网络调用可 mock），保证可维护。

## Capabilities

### New Capabilities
- `literature-search`: 按关键词检索 PubMed，返回结构化论文列表（PMID/标题/期刊/年份/DOI/是否开放获取）。
- `pdf-acquisition`: 判断并下载开放获取全文 PDF，提取正文文本；无全文时降级为摘要。
- `llm-summarization`: 调用 OpenAI 兼容大模型，对每篇文献做中文翻译与要点总结；无 Key 时优雅跳过。
- `report-generation`: 把检索与总结结果汇总成一份结构化 Markdown「文献速览报告」。
- `capstone-cli`: 串联上述能力的命令行入口，含参数解析、错误处理、进度提示。

### Modified Capabilities
<!-- 无：这是纯新增能力，不修改已有 spec -->

## Impact

- **新增/重构代码**：`lessons/lesson14_capstone/` 下拆分为 `search.py` / `acquire.py` / `summarize.py` / `report.py` / `research_assistant.py`（CLI 入口）。
- **复用**：第 8/9/10 课的核心逻辑抽为可导入函数（保持各课示例仍可独立运行）。
- **依赖**：沿用现有 `pyproject.toml`（requests、pymupdf、openai、python-dotenv、biopython 均已声明），无需新增。
- **测试**：新增 `tests/` 目录 + pytest 用例（mock 网络与 LLM 调用）。
- **合规**：仅开放获取来源；`.env` 管理密钥；文档重申患者数据红线。
