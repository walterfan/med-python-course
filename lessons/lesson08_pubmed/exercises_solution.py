"""第 08 课 课后练习 · 参考答案（练习 1–4）。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson08_pubmed/exercises_solution.py

本文件复用 search.py 里已经写好的 search / fetch_summaries 函数，
不重复造轮子。每道练习封装成一个函数，互不干扰。

所有网络调用都做了优雅的异常处理：没网 / 被限流时打印友好中文提示，
而不是抛出 traceback 崩溃。不需要 API Key 也能跑（有频率限制）。
"""

import csv
import time
from pathlib import Path

import requests

# 复用 search.py 的核心函数（同目录下按裸模块名导入）
from search import fetch_summaries, search

OUT_DIR = Path(__file__).parent


def safe_query(term: str, retmax: int = 10, reldate_years: int | None = None) -> list[dict]:
    """统一的"安全检索"：把 search + fetch_summaries 串起来并兜住网络异常。

    出错时返回空列表 []，而不是让异常往上冒。
    """
    try:
        ids = search(term, retmax=retmax, reldate_years=reldate_years)
        return fetch_summaries(ids)
    except requests.exceptions.Timeout:
        print("  ⏱️ 请求超时：网络太慢，稍后重试。")
    except requests.exceptions.ConnectionError:
        print("  📡 连不上 NCBI：请检查网络 / 代理。")
    except requests.exceptions.HTTPError as e:
        print(f"  🚧 服务器返回错误：{e}（429=太频繁，歇几秒再试）。")
    except (KeyError, ValueError) as e:
        print(f"  🧩 解析返回失败：{e}。")
    except requests.exceptions.RequestException as e:
        print(f"  ❗ 网络请求出错：{e}")
    return []


# ---------------------------------------------------------------------------
# 练习 1：检索近 5 年的文献（加日期过滤）
# ---------------------------------------------------------------------------
def exercise1_recent_5years() -> None:
    """只检索近 5 年的文献，感受"reldate 年份过滤"带来的差别。"""
    print("=== 练习1：检索近 5 年文献 ===")
    term = "diabetes machine learning"

    all_rows = safe_query(term, retmax=5)  # 不限年份
    recent_rows = safe_query(term, retmax=5, reldate_years=5)  # 近 5 年

    print(f"  不限年份，取回 {len(all_rows)} 篇")
    print(f"  近 5 年，取回 {len(recent_rows)} 篇")
    for row in recent_rows:
        print(f"    [{row['year']}] {row['title'][:50]}...")


# ---------------------------------------------------------------------------
# 练习 2：把结果存成 CSV
# ---------------------------------------------------------------------------
def exercise2_save_csv() -> None:
    """检索后把结果存成 exercise2_results.csv（不覆盖主脚本的 results.csv）。"""
    print("\n=== 练习2：把结果存成 CSV ===")
    rows = safe_query("hypertension deep learning", retmax=5)
    if not rows:
        print("  没有结果可存（可能无网络）。")
        return

    out = OUT_DIR / "exercise2_results.csv"
    fields = ["pmid", "title", "journal", "year", "authors"]
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  已存 {len(rows)} 条到 {out}")


# ---------------------------------------------------------------------------
# 练习 3：多关键词批量检索，统计各自命中篇数
# ---------------------------------------------------------------------------
def exercise3_batch_count() -> None:
    """一次性对多个研究方向检索，比较各自的文献量（只数数量，retmax 设小）。"""
    print("\n=== 练习3：多关键词批量检索计数 ===")
    terms = [
        "diabetes machine learning",
        "hypertension deep learning",
        "sepsis prediction model",
    ]
    counts: dict[str, int] = {}
    for term in terms:
        # retmax=1 只是为了拿到"能否检索到"，真要统计总数应看 esearchresult.count
        rows = safe_query(term, retmax=1)
        counts[term] = len(rows)
        time.sleep(0.4)  # NCBI 礼仪：批量循环里每次歇一下，避免被限流

    print("  各关键词是否有命中（1=有，0=无/失败）：")
    for term, n in counts.items():
        print(f"    {term}: {n}")
    print("  提示：要拿总命中数应读 esearchresult['count']，而非 idlist 长度。")


# ---------------------------------------------------------------------------
# 练习 4：用字段检索语法 [Title] 精确检索标题
# ---------------------------------------------------------------------------
def exercise4_title_field() -> None:
    """用 [Title] 字段限定，只匹配标题里出现关键词的文献，提高查准率。"""
    print("\n=== 练习4：用 [Title] 字段检索 ===")

    loose = safe_query("CRISPR", retmax=5)  # 全字段（标题/摘要/关键词等）
    strict = safe_query("CRISPR[Title]", retmax=5)  # 只看标题

    print(f"  全字段检索 CRISPR：取回 {len(loose)} 篇")
    print(f"  仅标题 CRISPR[Title]：取回 {len(strict)} 篇")
    print("  仅标题命中的前几篇：")
    for row in strict:
        print(f"    [{row['pmid']}] {row['title'][:50]}...")
    print("  结论：[Title] 限定能显著提高查准率（precision），减少无关文献。")


if __name__ == "__main__":
    exercise1_recent_5years()
    exercise2_save_csv()
    exercise3_batch_count()
    exercise4_title_field()
