"""第 09 课：文献下载 + PDF 文本提取。
运行： uv run python lessons/lesson09_pdf/extract.py
以 arXiv 开放论文为例（避免版权问题）。
"""
from pathlib import Path
import requests
import fitz  # PyMuPDF

OUT = Path(__file__).parent
SAMPLE_PDF = "https://arxiv.org/pdf/1706.03762"  # Attention Is All You Need


def download(url: str, dest: Path) -> Path:
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    dest.write_bytes(r.content)
    return dest


def extract_text(pdf_path: Path, max_chars: int = 1500) -> str:
    doc = fitz.open(pdf_path)
    text = "".join(page.get_text() for page in doc)
    doc.close()
    return text[:max_chars]


if __name__ == "__main__":
    pdf = download(SAMPLE_PDF, OUT / "paper.pdf")
    print(f"已下载: {pdf} ({pdf.stat().st_size//1024} KB)\n")
    print("=== 正文前 1500 字 ===")
    print(extract_text(pdf))
