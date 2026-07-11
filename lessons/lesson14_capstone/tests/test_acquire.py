import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import acquire  # noqa: E402


def test_no_oa_returns_none(tmp_path):
    rec = {"pmid": "1", "is_oa": False}
    assert acquire.find_oa_pdf(rec, tmp_path) is None


def test_oa_without_url_returns_none(tmp_path):
    rec = {"pmid": "1", "is_oa": True}  # 没有 pdf_url
    assert acquire.find_oa_pdf(rec, tmp_path) is None


def test_oa_download_ok(tmp_path):
    rec = {"pmid": "42", "is_oa": True, "pdf_url": "http://x/paper.pdf"}
    sess = MagicMock()
    resp = MagicMock()
    resp.content = b"%PDF-1.4 fake"
    resp.raise_for_status = lambda: None
    sess.get.return_value = resp
    path = acquire.find_oa_pdf(rec, tmp_path, session=sess)
    assert path is not None
    assert Path(path).exists()


def test_extract_scanned_returns_empty(monkeypatch):
    # mock fitz 返回无文字层（扫描件）
    fake_page = MagicMock()
    fake_page.get_text.return_value = ""
    fake_doc = MagicMock()
    fake_doc.__iter__ = lambda self: iter([fake_page])
    fake_doc.close = lambda: None
    monkeypatch.setattr(acquire.fitz, "open", lambda p: fake_doc)
    assert acquire.extract_text("whatever.pdf") == ""
