"""科研助手 · 检索模块（重构自第 8 课）。
提供可导入的纯函数 search_pubmed，含重试。
"""
from __future__ import annotations

import time
import requests

ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"


def _get(url: str, params: dict, retries: int = 2, session: requests.Session | None = None):
    """带重试的 GET；最后一次失败则抛出异常。"""
    http = session or requests
    last_exc = None
    for attempt in range(retries + 1):
        try:
            r = http.get(url, params=params, timeout=20)
            r.raise_for_status()
            return r
        except Exception as exc:  # noqa: BLE001 教学简化
            last_exc = exc
            if attempt < retries:
                time.sleep(1)
    raise RuntimeError(f"请求失败（已重试 {retries} 次）: {url} -> {last_exc}")


def search_pubmed(term: str, retmax: int = 5,
                  session: requests.Session | None = None) -> list[dict]:
    """按关键词检索 PubMed，返回结构化记录列表。

    每条含: pmid, title, journal, date, doi, is_oa(bool, 粗略判断)。
    无结果返回 []。
    """
    ids = _get(ESEARCH, {
        "db": "pubmed", "term": term, "retmax": retmax, "retmode": "json",
    }, session=session).json()["esearchresult"]["idlist"]

    if not ids:
        return []

    data = _get(ESUMMARY, {
        "db": "pubmed", "id": ",".join(ids), "retmode": "json",
    }, session=session).json()["result"]

    records = []
    for pmid in data["uids"]:
        item = data[pmid]
        doi = ""
        for aid in item.get("articleids", []):
            if aid.get("idtype") == "doi":
                doi = aid.get("value", "")
        # 粗略 OA 判断：是否有 PMC 记录（真实项目应查 Unpaywall/PMC OA 子集）
        is_oa = any(aid.get("idtype") == "pmc" for aid in item.get("articleids", []))
        records.append({
            "pmid": pmid,
            "title": item.get("title", ""),
            "journal": item.get("fulljournalname", ""),
            "date": item.get("pubdate", ""),
            "doi": doi,
            "is_oa": is_oa,
        })
    return records


if __name__ == "__main__":
    import sys
    term = sys.argv[1] if len(sys.argv) > 1 else "diabetes machine learning"
    for r in search_pubmed(term, 5):
        print(f"[{r['pmid']}] {r['title']} ({r['date']}) OA={r['is_oa']}")
