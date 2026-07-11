import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import search  # noqa: E402


class FakeResp:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self._payload


def make_session(esearch_ids, summary_result):
    sess = MagicMock()

    def _get(url, params, timeout=20):
        if "esearch" in url:
            return FakeResp({"esearchresult": {"idlist": esearch_ids}})
        return FakeResp({"result": summary_result})

    sess.get.side_effect = _get
    return sess


def test_search_parses_records():
    sess = make_session(
        ["111"],
        {"uids": ["111"],
         "111": {"title": "T", "fulljournalname": "J", "pubdate": "2026",
                 "articleids": [{"idtype": "doi", "value": "10.x"},
                                {"idtype": "pmc", "value": "PMC1"}]}},
    )
    recs = search.search_pubmed("x", 1, session=sess)
    assert len(recs) == 1
    assert recs[0]["pmid"] == "111"
    assert recs[0]["doi"] == "10.x"
    assert recs[0]["is_oa"] is True


def test_search_empty():
    sess = make_session([], {})
    assert search.search_pubmed("nomatch", 5, session=sess) == []


def test_retry_then_fail():
    sess = MagicMock()
    sess.get.side_effect = RuntimeError("boom")
    with pytest.raises(RuntimeError):
        search.search_pubmed("x", 1, session=sess)
