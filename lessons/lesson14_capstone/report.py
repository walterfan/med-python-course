"""科研助手 · 报告生成模块。
把检索与总结结果汇总为 Markdown「文献速览报告」。
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

COMPLIANCE = (
    "> ⚠️ **合规声明**：本报告仅汇总**开放获取（Open Access）**文献信息；"
    "AI 生成的翻译与总结**需人工复核**，不作临床决策依据；"
    "请**勿**在任何在线服务中处理真实患者隐私数据。\n"
)


def build_report(term: str, records: list[dict]) -> str:
    """records 每条可含: title/journal/date/pmid/doi/source_note/summary。"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# 📚 文献速览报告：{term}",
        "",
        f"- 生成时间：{now}",
        f"- 命中文献：{len(records)} 篇",
        "",
        COMPLIANCE,
        "---",
        "",
    ]
    for i, r in enumerate(records, 1):
        lines.append(f"## {i}. {r.get('title','(无标题)')}")
        meta = f"{r.get('journal','')} · {r.get('date','')} · PMID:{r.get('pmid','')}"
        if r.get("doi"):
            meta += f" · DOI:{r['doi']}"
        lines.append(f"*{meta}*")
        lines.append(f"**来源**：{r.get('source_note', '未知')}")
        lines.append("")
        summary = r.get("summary")
        if summary:
            lines.append(summary)
        else:
            lines.append("_（本篇无总结：" + r.get("missing_reason", "原因未知") + "）_")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def write_report(md: str, path: str) -> str:
    Path(path).write_text(md, encoding="utf-8")
    return path
