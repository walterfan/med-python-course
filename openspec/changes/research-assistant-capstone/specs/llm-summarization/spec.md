## ADDED Requirements

### Requirement: LLM 翻译与总结
系统 SHALL 调用 OpenAI 兼容大模型，对给定文献文本（全文或摘要）生成中文翻译与要点总结；API Key 通过环境变量管理，绝不硬编码。

#### Scenario: 已配置 API Key 且有文本
- **WHEN** 环境变量 OPENAI_API_KEY 已设置且传入文献文本
- **THEN** 系统返回包含中文翻译与要点的总结字符串

#### Scenario: 未配置 API Key
- **WHEN** 环境变量 OPENAI_API_KEY 未设置
- **THEN** 系统跳过 LLM 调用，返回明确的占位说明（如"未启用 LLM，仅提供检索信息"），不抛出异常

### Requirement: 输出稳定性与免责标注
系统 SHALL 使用低 temperature 以提升输出稳定性，并在总结结果中包含"AI 生成，需人工复核"的提示。

#### Scenario: 生成总结带免责声明
- **WHEN** 系统成功生成一篇文献的总结
- **THEN** 返回文本包含 AI 生成需人工复核的提示
