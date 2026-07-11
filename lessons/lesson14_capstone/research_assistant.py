"""第 14 课综合项目 · 科研小助手（端到端 pipeline）。

流程：检索 PubMed → 下载开放获取全文 → 提取正文 → LLM 翻译总结 → 生成 Markdown 报告。
分层降级：无 Key 跳过总结；无全文用摘要占位；单篇失败跳过并标注。

运行：
    uv run python lessons/lesson14_capstone/research_assistant.py "AI radiology"
"""
from __future__ import annotations

import sys
from pathlib import Path

from search import search_pubmed
from acquire import find_oa_pdf, extract_text
from summarize import summarize, NO_LLM_PLACEHOLDER
from report import build_report, write_report

OUT_DIR = Path(__file__).parent


def process_one(record: dict) -> dict:
    """处理单篇，任何失败都降级而非崩溃。"""
    result = dict(record)
    text = ""
    source = "仅摘要（无开放获取全文）"
    try:
        pdf = find_oa_pdf(record, OUT_DIR / "downloads")
        if pdf:
            text = extract_text(pdf)
            source = "开放获取全文" if text else "全文为扫描件（需 OCR），仅摘要"
    except Exception as exc:  # noqa: BLE001
        result["missing_reason"] = f"下载/提取失败：{exc}"
    result["source_note"] = source

    try:
        summary = summarize(text)
        if summary == NO_LLM_PLACEHOLDER:
            result["missing_reason"] = "未配置 API Key，跳过 LLM 总结"
        else:
            result["summary"] = summary
    except Exception as exc:  # noqa: BLE001
        result["missing_reason"] = f"总结失败：{exc}"
    return result


def main() -> None:
    term = sys.argv[1] if len(sys.argv) > 1 else "artificial intelligence radiology"
    print(f"🔬 科研小助手启动，检索关键词：{term}\n")

    print("① 检索 PubMed ...")
    try:
        records = search_pubmed(term, retmax=5)
    except Exception as exc:  # noqa: BLE001
        print(f"检索失败：{exc}")
        sys.exit(1)
    print(f"   命中 {len(records)} 篇\n")

    processed = []
    for i, r in enumerate(records, 1):
        print(f"② 处理第 {i}/{len(records)} 篇：{r['title'][:40]}...")
        processed.append(process_one(r))

    print("\n③ 生成报告 ...")
    md = build_report(term, processed)
    out = write_report(md, str(OUT_DIR / "report.md"))
    print(f"✅ 完成！报告已生成：{out}")


if __name__ == "__main__":
    main()
