## ADDED Requirements

### Requirement: 开放获取全文下载
系统 SHALL 针对一篇文献判断是否存在开放获取全文，若存在则下载其 PDF；仅允许开放获取（Open Access）来源。

#### Scenario: 存在开放获取全文
- **WHEN** 某篇文献在 PMC 或 arXiv 有可下载的开放获取 PDF
- **THEN** 系统下载该 PDF 并返回本地文件路径

#### Scenario: 无开放获取全文
- **WHEN** 某篇文献无开放获取全文
- **THEN** 系统返回 None 并标记该篇为"仅摘要"，不下载受版权保护的内容

### Requirement: PDF 正文提取
系统 SHALL 从已下载的 PDF 中提取纯文本正文；对无法提取文字的扫描版 PDF 返回空并标注需 OCR。

#### Scenario: 文字型 PDF
- **WHEN** 传入一个含文字层的 PDF 路径
- **THEN** 系统返回提取的正文文本字符串

#### Scenario: 扫描型 PDF
- **WHEN** 传入一个纯图片扫描的 PDF
- **THEN** 系统返回空字符串并在结果中标注"需 OCR"
