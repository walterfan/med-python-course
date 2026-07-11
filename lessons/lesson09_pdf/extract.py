"""第 09 课：文献下载 + PDF 文本提取。

运行： uv run python lessons/lesson09_pdf/extract.py

流程：以 arXiv 开放获取（Open Access）论文为例（避免版权问题），
      流式下载 PDF -> 用 PyMuPDF(fitz) 打开 -> 打印元数据 ->
      分页提取正文 -> 简单清洗 -> 存成同目录的 paper_text.txt。

⚠️ 合规：只下载开放获取文献；受版权保护的全文请走正规渠道。
"""

from pathlib import Path

import requests
import fitz  # PyMuPDF；注意 pip/uv 装的是 pymupdf，import 时却写 fitz

OUT = Path(__file__).parent
# Attention Is All You Need —— arXiv 开放获取，可自由下载
SAMPLE_PDF = "https://arxiv.org/pdf/1706.03762"


def download(url: str, dest: Path, chunk_size: int = 8192) -> Path:
    """流式下载大文件，边下边写，并打印简单进度。

    - stream=True：不把整个文件一次性塞进内存，而是一块块（chunk）地拿。
      对几十上百 MB 的 PDF 尤其重要，避免内存被撑爆。
    - timeout=(连接超时, 读取超时)：网络卡住时不至于无限等待。
    - iter_content(chunk_size)：每次读一小块写入磁盘。
    """
    print(f"开始下载: {url}")
    # timeout 传元组：连接阶段最多等 10s，读取阶段每块最多等 60s
    with requests.get(url, stream=True, timeout=(10, 60)) as r:
        r.raise_for_status()  # 4xx/5xx（如 403/404）会在这里抛异常

        # 服务器若给了 Content-Length，就能算总大小；给不了就显示 -1
        total = int(r.headers.get("Content-Length", 0))
        downloaded = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=chunk_size):
                if not chunk:  # 心跳包可能是空块，跳过
                    continue
                f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = downloaded / total * 100
                    print(f"\r  已下载 {downloaded // 1024} KB / "
                          f"{total // 1024} KB ({pct:.0f}%)", end="")
                else:
                    print(f"\r  已下载 {downloaded // 1024} KB", end="")
    print()  # 进度条结束后换行
    return dest


def print_metadata(doc: "fitz.Document") -> None:
    """打印 PDF 元数据（页数、标题、作者），了解这份文献的"身份证"。"""
    meta = doc.metadata or {}
    title = meta.get("title") or "(无标题)"
    author = meta.get("author") or "(无作者)"
    print("=== PDF 元数据 ===")
    print(f"  页数  : {doc.page_count}")
    print(f"  标题  : {title}")
    print(f"  作者  : {author}")
    # 是否加密：加密的 PDF 可能提取不出文字
    print(f"  加密  : {'是' if doc.is_encrypted else '否'}")


def clean_text(text: str) -> str:
    """简单文本清洗：合并连续空行，去掉每行首尾多余空白。

    PDF 提取出的文本常有大量零散换行/空行，清洗后更适合后续处理
    （如喂给 AI 做总结、做词频统计）。
    """
    lines = [ln.strip() for ln in text.splitlines()]
    cleaned: list[str] = []
    blank_run = 0
    for ln in lines:
        if ln == "":
            blank_run += 1
            if blank_run <= 1:  # 连续空行最多保留一个
                cleaned.append("")
        else:
            blank_run = 0
            cleaned.append(ln)
    return "\n".join(cleaned).strip()


def extract_text(doc: "fitz.Document", max_pages: int | None = None) -> str:
    """分页遍历 PDF，逐页 get_text() 提取，可用 max_pages 限制页数。

    - 遍历 doc 就是遍历一页页 page 对象。
    - page.get_text() 把该页的文本抠出来（文本型 PDF 才有效）。
    - max_pages=None 表示提取全部页；给个数字则只取前若干页。
    """
    parts: list[str] = []
    n_pages = doc.page_count if max_pages is None else min(max_pages, doc.page_count)
    for i in range(n_pages):
        page = doc[i]
        parts.append(page.get_text())
    return "".join(parts)


def main() -> None:
    """主流程：下载 -> 打开 -> 元数据 -> 提取 -> 清洗 -> 存 txt。"""
    pdf_path = OUT / "paper.pdf"

    # ---- 第 1 步：下载（网络异常优雅处理） ----
    try:
        download(SAMPLE_PDF, pdf_path)
        print(f"已保存: {pdf_path} ({pdf_path.stat().st_size // 1024} KB)\n")
    except requests.exceptions.Timeout:
        print("❌ 下载超时：网络太慢或对方服务器无响应，请检查网络后重试。")
        return
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP 错误（如 403/404）：{e}\n   请确认链接有效且是开放获取文献。")
        return
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求失败：{e}\n   请检查网络连接。")
        return

    # ---- 第 2 步：打开 PDF（打不开优雅处理） ----
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:  # noqa: BLE001 教学脚本，统一兜底给友好提示
        print(f"❌ 打开 PDF 失败：{e}\n   文件可能损坏或未下载完整。")
        return

    try:
        # ---- 第 3 步：元数据 ----
        print_metadata(doc)

        # ---- 第 4 步：分页提取（这里只取前 3 页做演示，全文见下方存盘） ----
        preview = extract_text(doc, max_pages=3)
        full_text = extract_text(doc)  # 全文
    finally:
        doc.close()  # 无论如何都要关闭，释放文件句柄

    # ---- 第 5 步：清洗 ----
    preview_clean = clean_text(preview)
    full_clean = clean_text(full_text)

    # 扫描件检测：文本型 PDF 抠得出字，扫描件（图片）几乎抠不出
    if len(full_clean) < 50:
        print("\n⚠️ 几乎没提取到文字，这多半是扫描件（图片型 PDF）。")
        print("   文本型 PDF 才能直接 get_text()；扫描件需要 OCR（关键词：pytesseract）。")

    print("\n=== 正文前 3 页（清洗后，截取 1500 字）===")
    print(preview_clean[:1500])

    # ---- 第 6 步：存全文到 txt ----
    txt_path = OUT / "paper_text.txt"
    txt_path.write_text(full_clean, encoding="utf-8")
    print(f"\n✅ 全文已保存: {txt_path}（{len(full_clean)} 字）")


if __name__ == "__main__":
    main()
