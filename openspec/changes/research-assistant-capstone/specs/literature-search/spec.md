## ADDED Requirements

### Requirement: 按关键词检索 PubMed
系统 SHALL 接收一个检索关键词字符串和一个最大返回数量，通过 PubMed E-utilities 返回结构化的论文列表，每篇包含 PMID、标题、期刊、发表年份，并在可得时包含 DOI 与开放获取标志。

#### Scenario: 正常检索返回结果
- **WHEN** 用户提供关键词 "diabetes machine learning" 且 retmax=5
- **THEN** 系统返回最多 5 条结构化记录，每条含 pmid、title、journal、date 字段

#### Scenario: 无匹配结果
- **WHEN** 检索关键词无任何匹配文献
- **THEN** 系统返回空列表且不抛出异常

### Requirement: 检索的健壮性
系统 SHALL 在网络请求失败时重试至多 2 次，仍失败则抛出可被上层捕获的明确异常。

#### Scenario: 网络瞬时失败后重试成功
- **WHEN** 第一次请求超时但第二次成功
- **THEN** 系统返回正常结果，不向用户报错

#### Scenario: 持续失败
- **WHEN** 连续 3 次请求均失败
- **THEN** 系统抛出带明确信息的异常供 CLI 层降级处理
