"""第 09 课 课后练习 · 参考答案（练习 1–4）。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson09_pdf/exercises_solution.py

依赖 extract.py 的下载/提取能力：本文件会复用它下载同一篇 arXiv 开放
获取论文（若已下载则直接用），再演示 4 个常见文献挖掘小任务。

⚠️ 合规：只处理开放获取（Open Access）文献。
"""

import re
from collections import Counter
from pathlib import Path

import requests
import fitz  # PyMuPDF；装的是 pymupdf，import 写 fitz

# 复用主脚本的下载与提取逻辑，避免重复造轮子
from extract import SAMPLE_PDF, clean_text, download, extract_text

OUT = Path(__file__).parent
PDF_PATH = OUT / "paper.pdf"


def ensure_pdf() -> Path | None:
    """确保 paper.pdf 存在：不存在就下载。网络异常时返回 None。"""
    if PDF_PATH.exists() and PDF_PATH.stat().st_size > 0:
        return PDF_PATH
    try:
        download(SAMPLE_PDF, PDF_PATH)
        return PDF_PATH
    except requests.exceptions.RequestException as e:
        print(f"❌ 下载失败（网络问题）：{e}")
        print("   无网络时可手动放一篇开放获取 PDF 到本目录并命名 paper.pdf。")
        return None


def load_full_text() -> str | None:
    """打开 PDF 提取全文并清洗。任何异常都优雅返回 None。"""
    pdf = ensure_pdf()
    if pdf is None:
        return None
    try:
        doc = fitz.open(pdf)
    except Exception as e:  # noqa: BLE001 教学脚本统一兜底
        print(f"❌ 打开 PDF 失败：{e}")
        return None
    try:
        raw = extract_text(doc)
    finally:
        doc.close()
    return clean_text(raw)


# ---------------------------------------------------------------------------
# 练习 1：提取参考文献段落
# ---------------------------------------------------------------------------
def exercise1_references(text: str) -> None:
    """从全文中截取"参考文献"段落。

    思路：论文正文里参考文献一般以 References（或 Bibliography）标题开头，
    我们找到这个标题的位置，把它之后的内容当作参考文献段落。
    这是"按关键词切分文档"的朴素做法，真实论文格式多样，仅供教学。
    """
    print("=== 练习1：提取参考文献段落 ===")
    # 忽略大小写，找 References / Bibliography 作为分界点
    m = re.search(r"\n(References|Bibliography)\b", text, flags=re.IGNORECASE)
    if not m:
        print("  未找到 References/Bibliography 标题，可能格式特殊。")
        return
    refs = text[m.start():].strip()
    print(f"  参考文献段落约 {len(refs)} 字，前 500 字预览：")
    print("  " + refs[:500].replace("\n", "\n  "))


# ---------------------------------------------------------------------------
# 练习 2：统计高频词（Counter）
# ---------------------------------------------------------------------------
def exercise2_top_words(text: str, top_n: int = 20) -> None:
    """统计全文最高频的 top_n 个词。

    - 用正则抓出所有"英文单词"，统一小写。
    - 过滤掉过短的词和常见停用词（the/of/and...），否则榜单全是虚词。
    - Counter 是统计频次的利器，most_common(n) 直接给前 n 名。
    """
    print("\n=== 练习2：统计高频词（Top {}）===".format(top_n))
    stopwords = {
        "the", "of", "and", "to", "in", "a", "is", "for", "we", "that",
        "with", "on", "as", "are", "this", "by", "be", "an", "our", "it",
        "at", "or", "from", "can", "which", "was", "has", "have", "these",
    }
    words = re.findall(r"[a-zA-Z]+", text.lower())
    words = [w for w in words if len(w) > 2 and w not in stopwords]
    counter = Counter(words)
    if not counter:
        print("  没有可统计的词（可能是扫描件，见练习4）。")
        return
    for word, cnt in counter.most_common(top_n):
        print(f"  {word:<15} {cnt}")


# ---------------------------------------------------------------------------
# 练习 3：按页保存
# ---------------------------------------------------------------------------
def exercise3_save_per_page() -> None:
    """把 PDF 每一页的文本分别存成 page_01.txt、page_02.txt……

    分页保存便于后续按页定位内容（如"图 3 在第几页"），
    也方便对超长论文做分片处理。
    """
    print("\n=== 练习3：按页保存 ===")
    pdf = ensure_pdf()
    if pdf is None:
        return
    try:
        doc = fitz.open(pdf)
    except Exception as e:  # noqa: BLE001
        print(f"❌ 打开 PDF 失败：{e}")
        return
    try:
        pages_dir = OUT / "pages"
        pages_dir.mkdir(exist_ok=True)
        for i in range(doc.page_count):
            page_text = clean_text(doc[i].get_text())
            fp = pages_dir / f"page_{i + 1:02d}.txt"
            fp.write_text(page_text, encoding="utf-8")
        print(f"  已保存 {doc.page_count} 页到目录：{pages_dir}")
    finally:
        doc.close()


# ---------------------------------------------------------------------------
# 练习 4：检测是否为扫描件
# ---------------------------------------------------------------------------
def exercise4_detect_scanned(text: str) -> None:
    """检测是否为扫描件：提取文本几乎为空 -> 极可能是图片型 PDF。

    文本型 PDF 的文字是"可选中"的字符，get_text() 能拿到；
    扫描件本质是图片，get_text() 返回空，需要 OCR（如 pytesseract）
    先把图片识别成文字。本课不实现 OCR，只做识别与提示。
    """
    print("\n=== 练习4：检测是否为扫描件 ===")
    n_chars = len(text.strip())
    if n_chars < 50:
        print(f"  提取到的文字仅 {n_chars} 字 -> 极可能是扫描件（图片型 PDF）。")
        print("  解决思路：用 OCR 把图片转文字，关键词 pytesseract / tesseract。")
    else:
        print(f"  提取到 {n_chars} 字 -> 这是文本型 PDF，可直接处理。")


if __name__ == "__main__":
    full_text = load_full_text()
    if full_text is None:
        print("\n无法获取文本，练习中止（多为网络原因，请联网后重试）。")
    else:
        exercise1_references(full_text)
        exercise2_top_words(full_text)
        exercise3_save_per_page()
        exercise4_detect_scanned(full_text)
