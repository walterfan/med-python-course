"""第 08 课：文献检索 —— 用 PubMed E-utilities 按关键词找论文。

运行（基础）：
    uv run python lessons/lesson08_pubmed/search.py "diabetes machine learning"

运行（进阶：多拉 20 篇 + 只看近 5 年）：
    uv run python lessons/lesson08_pubmed/search.py "diabetes" 20 5

命令行参数：
    第 1 个：检索词（必填，含空格记得加引号）
    第 2 个：retmax，最多拉几篇（可选，默认 10）
    第 3 个：近 N 年过滤（可选，不填=不限年份）

不需要 API Key 也能用，但有频率限制（约每秒 3 次）。
如想更快更稳，可在项目根 .env 里设置 NCBI_EMAIL / NCBI_API_KEY，
本脚本会用 os.getenv 读取并自动带上（详见讲义"NCBI 使用礼仪"一节）。

结果会同时打印到屏幕，并存成脚本同目录下的 results.csv。
"""

import csv
import os
import sys
import time
from pathlib import Path

import requests

# --- E-utilities 的两个接口地址（官方免费）---------------------------------
# esearch：输入检索词 -> 返回一批 PMID（论文的身份证号）
ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
# esummary：输入一批 PMID -> 返回每篇的摘要信息（标题、期刊、年份、作者……）
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

# 结果 CSV 存到脚本同目录（不硬编码绝对路径）
OUT_CSV = Path(__file__).parent / "results.csv"

# NCBI 使用礼仪：每次网络请求之间歇一下，别把人家服务器当免费劳力使唤
SLEEP_SECONDS = 0.4


def base_params() -> dict:
    """构造所有请求都要带的公共参数（含礼仪性的 email / api_key）。

    NCBI 建议：即使不用 API Key，也最好带上 email 表明身份；
    带了 API Key 频率上限会从每秒 3 次提升到每秒 10 次。
    这两个值从环境变量读，读不到就不带——**没配置也能正常跑**。
    """
    params = {"db": "pubmed", "retmode": "json"}
    email = os.getenv("NCBI_EMAIL")
    api_key = os.getenv("NCBI_API_KEY")
    if email:
        params["email"] = email
    if api_key:
        params["api_key"] = api_key
    return params


def search(term: str, retmax: int = 10, reldate_years: int | None = None) -> list[str]:
    """第一步 esearch：按检索词拿一批 PMID。

    term          ：检索词，支持 PubMed 字段/布尔语法（详见讲义）。
    retmax        ：最多返回几个 ID。
    reldate_years ：只要近 N 年的文献（None = 不限）。
    """
    params = base_params()
    params.update({"term": term, "retmax": retmax})

    if reldate_years is not None:
        # reldate 以"天"为单位，datetype=pdat 表示按"出版日期"过滤
        params["reldate"] = reldate_years * 365
        params["datetype"] = "pdat"

    # timeout 一定要加：否则网络卡住时程序会一直傻等
    r = requests.get(ESEARCH, params=params, timeout=20)
    r.raise_for_status()  # 状态码不是 200 就抛异常（如 429 太频繁、500 服务器错）
    data = r.json()
    # esearchresult.idlist 里就是这批论文的 PMID
    return data["esearchresult"]["idlist"]


def fetch_summaries(ids: list[str]) -> list[dict]:
    """第二步 esummary：拿一批 PMID，换回每篇的详细信息。

    返回一个列表，每个元素是一篇论文的字典，字段：
    pmid / title / journal / year / authors（前 3 位作者字符串）。
    """
    if not ids:
        return []

    time.sleep(SLEEP_SECONDS)  # 礼貌歇一下再发第二个请求

    params = base_params()
    params.update({"id": ",".join(ids)})  # 多个 ID 用逗号拼起来一次问完

    r = requests.get(ESUMMARY, params=params, timeout=20)
    r.raise_for_status()
    result = r.json()["result"]

    rows: list[dict] = []
    # result["uids"] 保持了检索的相关性排序
    for pmid in result["uids"]:
        item = result[pmid]

        # 作者列表：每个元素形如 {"name": "Zhang Y", ...}，取前 3 位
        author_names = [a.get("name", "") for a in item.get("authors", [])]
        authors_str = ", ".join(author_names[:3])
        if len(author_names) > 3:
            authors_str += " 等"

        # pubdate 形如 "2023 Jun 15"，取开头的年份即可
        pubdate = item.get("pubdate", "")
        year = pubdate.split(" ")[0] if pubdate else ""

        rows.append(
            {
                "pmid": pmid,
                "title": item.get("title", ""),
                "journal": item.get("fulljournalname", ""),
                "year": year,
                "authors": authors_str,
            }
        )
    return rows


def print_rows(rows: list[dict]) -> None:
    """把每篇论文打印成人类友好的样子。"""
    if not rows:
        print("没找到结果，换个检索词或放宽年份试试。")
        return
    for i, row in enumerate(rows, start=1):
        print(f"{i}. [{row['pmid']}] {row['title']}")
        print(f"    期刊：{row['journal']}（{row['year']}）")
        print(f"    作者：{row['authors']}\n")


def save_csv(rows: list[dict], out_path: Path = OUT_CSV) -> None:
    """把结果存成 CSV，方便后续用 pandas / Excel 二次分析。"""
    if not rows:
        return
    fields = ["pmid", "title", "journal", "year", "authors"]
    # newline="" 是 csv 模块的标准写法，避免 Windows 上多出空行
    # encoding="utf-8-sig" 让 Excel 双击打开中文不乱码
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"✅ 已存 {len(rows)} 条到 {out_path}")


def run(term: str, retmax: int = 10, reldate_years: int | None = None) -> None:
    """把两步串起来：检索 -> 取详情 -> 打印 -> 存 CSV。

    所有网络调用都包在 try/except 里：没网 / 被限流 / 返回异常时，
    打印友好中文提示后**正常退出**，而不是甩给用户一堆 traceback。
    """
    hint = f"（近 {reldate_years} 年）" if reldate_years else ""
    print(f"🔍 搜索：{term} {hint}，最多 {retmax} 篇\n")
    try:
        ids = search(term, retmax=retmax, reldate_years=reldate_years)
        rows = fetch_summaries(ids)
        print_rows(rows)
        save_csv(rows)
    except requests.exceptions.Timeout:
        print("⏱️ 请求超时：网络太慢或不稳定，稍后重试，或检查是否需要代理。")
    except requests.exceptions.ConnectionError:
        print("📡 连不上 NCBI：请检查网络连接 / 代理设置，确认能访问外网后再试。")
    except requests.exceptions.HTTPError as e:
        # 429 = 请求太频繁被限流；503 = 服务器忙
        print(f"🚧 服务器返回错误：{e}。若是 429，说明太频繁，歇几秒或配 API Key 再试。")
    except (KeyError, ValueError) as e:
        # ValueError 覆盖 JSON 解析失败；KeyError 覆盖返回结构变化
        print(f"🧩 解析返回内容失败：{e}。可能是 NCBI 临时返回了非预期格式，稍后重试。")
    except requests.exceptions.RequestException as e:
        # 兜底：其余所有 requests 相关异常
        print(f"❗ 网络请求出错：{e}")


if __name__ == "__main__":
    # 解析命令行参数，全部给默认值，缺省也能跑
    term = sys.argv[1] if len(sys.argv) > 1 else "hypertension deep learning"
    retmax = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    reldate_years = int(sys.argv[3]) if len(sys.argv) > 3 else None
    run(term, retmax=retmax, reldate_years=reldate_years)
