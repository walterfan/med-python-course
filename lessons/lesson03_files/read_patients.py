"""第 03 课：数据结构与文件读写 —— 用标准库读 CSV 并统计。
运行： uv run python lessons/lesson03_files/read_patients.py
"""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


def main() -> None:
    with open(DATA, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"共 {len(rows)} 条记录")
    dept_counter = Counter(r["department"] for r in rows)
    print("各科室人数：")
    for dept, n in dept_counter.most_common():
        print(f"  {dept}: {n}")


if __name__ == "__main__":
    main()
