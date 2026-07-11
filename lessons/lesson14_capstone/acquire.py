"""科研助手 · 全文获取与提取模块（重构自第 9 课）。
仅处理开放获取来源；扫描件返回空并标注需 OCR。
"""
from __future__ import annotations

from pathlib import Path
import requests
import fitz  # PyMuPDF


def find_oa_pdf(record: dict, dest_dir: Path,
                session: requests.Session | None = None) -> str | None:
    """若文献有开放获取全文则下载 PDF，返回本地路径；否则返回 None。

    仅当 record["is_oa"] 为 True 且能构造 PMC PDF 链接时下载。
    真实项目应通过 PMC OA API / Unpaywall 解析真实 PDF URL。
    """
    if not record.get("is_oa"):
        return None
    http = session or requests
    # 教学简化：此处依赖调用方或 mock 提供可下载 URL。
    url = record.get("pdf_url")
    if not url:
        return None
    try:
        r = http.get(url, timeout=60)
        r.raise_for_status()
    except Exception:  # noqa: BLE001
        return None
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{record['pmid']}.pdf"
    dest.write_bytes(r.content)
    return str(dest)


def extract_text(pdf_path: str, max_chars: int = 4000) -> str:
    """从 PDF 提取正文；扫描件（无文字层）返回空字符串。"""
    doc = fitz.open(pdf_path)
    text = "".join(page.get_text() for page in doc)
    doc.close()
    return text[:max_chars]  # 空字符串表示可能是扫描件，需 OCR
