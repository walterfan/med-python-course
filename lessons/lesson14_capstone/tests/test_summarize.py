import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import summarize  # noqa: E402


def test_no_key_returns_placeholder(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert summarize.summarize("some text") == summarize.NO_LLM_PLACEHOLDER


def test_empty_text_skips():
    client = MagicMock()
    out = summarize.summarize("   ", client=client)
    assert "跳过总结" in out
    client.chat.completions.create.assert_not_called()


def test_with_client_has_disclaimer():
    client = MagicMock()
    msg = MagicMock()
    msg.message.content = "翻译与要点"
    client.chat.completions.create.return_value.choices = [msg]
    out = summarize.summarize("real abstract text", client=client)
    assert "翻译与要点" in out
    assert "AI 生成" in out
