## ADDED Requirements

### Requirement: 命令行入口串联完整流程
系统 SHALL 提供一个命令行入口，接收研究关键词参数，依次执行检索→下载→提取→总结→报告，并输出报告文件路径与进度提示。

#### Scenario: 完整流程运行
- **WHEN** 用户运行 `research_assistant.py "AI radiology"` 且已配置 Key 与网络
- **THEN** 系统依次完成各步骤、打印进度、生成 report.md 并输出其路径

#### Scenario: 缺省关键词
- **WHEN** 用户未提供关键词参数
- **THEN** 系统使用一个默认示例关键词并提示用户可自定义

### Requirement: 分层降级
系统 SHALL 在缺少 API Key、缺少全文或单篇网络失败时分层降级，保证始终能产出一份报告。

#### Scenario: 无 API Key 运行
- **WHEN** 未配置 OPENAI_API_KEY
- **THEN** 系统跳过总结步骤，仍生成仅含检索结果的报告并标注未启用 LLM

#### Scenario: 单篇下载失败
- **WHEN** 某一篇文献下载或提取失败
- **THEN** 系统跳过该篇并在报告中标注，其余文献正常处理
