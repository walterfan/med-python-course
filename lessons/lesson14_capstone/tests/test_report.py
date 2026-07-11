import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import report  # noqa: E402


def test_report_has_compliance_and_entries():
    recs = [
        {"title": "A", "journal": "J", "date": "2026", "pmid": "1",
         "source_note": "开放获取全文", "summary": "要点..."},
        {"title": "B", "journal": "J2", "date": "2025", "pmid": "2",
         "source_note": "仅摘要", "missing_reason": "未配置 API Key"},
    ]
    md = report.build_report("test term", recs)
    assert "合规声明" in md
    assert "开放获取" in md
    assert "# 📚 文献速览报告：test term" in md
    assert "## 1. A" in md
    assert "## 2. B" in md
    # 缺失总结的条目要有标注而非崩溃
    assert "未配置 API Key" in md


def test_write_report(tmp_path):
    md = report.build_report("t", [])
    out = report.write_report(md, str(tmp_path / "report.md"))
    assert Path(out).exists()
    assert "合规声明" in Path(out).read_text(encoding="utf-8")
