"""第 08 课：文献检索 —— 用 PubMed E-utilities 按关键词找论文。
运行： uv run python lessons/lesson08_pubmed/search.py "diabetes machine learning"
不需要 API Key 也能用（有频率限制）。
"""
import sys
import requests

ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"


def search(term: str, retmax: int = 10) -> list[str]:
    r = requests.get(ESEARCH, params={
        "db": "pubmed", "term": term, "retmax": retmax, "retmode": "json"
    }, timeout=20)
    r.raise_for_status()
    return r.json()["esearchresult"]["idlist"]


def summaries(ids: list[str]) -> None:
    if not ids:
        print("没找到结果"); return
    r = requests.get(ESUMMARY, params={
        "db": "pubmed", "id": ",".join(ids), "retmode": "json"
    }, timeout=20)
    r.raise_for_status()
    data = r.json()["result"]
    for pmid in data["uids"]:
        item = data[pmid]
        print(f"[{pmid}] {item['title']}")
        print(f"    {item.get('fulljournalname','')} ({item.get('pubdate','')})\n")


if __name__ == "__main__":
    term = sys.argv[1] if len(sys.argv) > 1 else "hypertension deep learning"
    print(f"🔍 搜索: {term}\n")
    summaries(search(term))
