"""第 03 课：数据结构与文件读写 —— 用标准库读 CSV 并统计（不用 pandas）。

在原有"各科室计数"之上，加上：
  1. 男女比例统计（跳过性别为空的记录）
  2. 平均年龄（跳过 age<0 的异常值）
  3. 年龄最大 / 最小的患者
  4. 高血压患者数与占比
  5. 把以上汇总写进同目录下的 summary.txt

全部使用 Python 标准库：csv / collections / statistics。

运行： uv run python lessons/lesson03_files/read_patients.py
"""
import csv
import statistics
from collections import Counter
from pathlib import Path

# 用相对路径定位数据文件：从本文件往上数两层到项目根，再进 data/
DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
# 汇总文件写在本脚本同一目录下
SUMMARY = Path(__file__).resolve().parent / "summary.txt"


def load_rows(path: Path) -> list[dict]:
    """读入 CSV，返回一个"列表"，每个元素是一条记录（字典）。"""
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)  # 每行自动变成 {列名: 值} 的字典
        return list(reader)         # 一次性读进内存（200 行小数据，够用）


def count_departments(rows: list[dict]) -> Counter:
    """各科室人数：Counter 一行搞定。"""
    return Counter(r["department"] for r in rows)


def count_sex(rows: list[dict]) -> Counter:
    """男女人数：跳过性别为空的记录（数据里有 8 个空值）。"""
    return Counter(r["sex"] for r in rows if r["sex"])


def valid_ages(rows: list[dict]) -> list[tuple[str, int]]:
    """返回 (patient_id, age) 列表，只保留 age >= 0 的合法记录。

    注意：CSV 里所有值都是"字符串"，必须用 int() 转成整数才能比较大小。
    """
    result: list[tuple[str, int]] = []
    for r in rows:
        age = int(r["age"])       # 字符串 -> 整数
        if age >= 0:              # 过滤掉 -1 这类异常值
            result.append((r["patient_id"], age))
    return result


def count_hypertension(rows: list[dict]) -> int:
    """高血压患者数：hypertension 列值为 "1" 的记录。"""
    return sum(1 for r in rows if r["hypertension"] == "1")


def build_report(rows: list[dict]) -> str:
    """把所有统计拼成一段可打印、可写文件的文本。"""
    lines: list[str] = []
    lines.append(f"共 {len(rows)} 条记录")
    lines.append("")

    # ---- 1. 各科室人数 ----
    lines.append("【各科室人数】")
    for dept, n in count_departments(rows).most_common():
        lines.append(f"  {dept}: {n}")
    lines.append("")

    # ---- 2. 男女比例 ----
    sex_counter = count_sex(rows)
    male = sex_counter.get("男", 0)
    female = sex_counter.get("女", 0)
    missing = sum(1 for r in rows if not r["sex"])
    lines.append("【男女比例】")
    lines.append(f"  男: {male}   女: {female}   缺失: {missing}")
    if female:
        lines.append(f"  男/女 比例约为 {male / female:.2f} : 1")
    lines.append("")

    # ---- 3. 平均年龄（跳过 age<0） ----
    ages = valid_ages(rows)
    age_values = [age for _pid, age in ages]
    skipped = len(rows) - len(ages)
    lines.append("【年龄统计】（已跳过 age<0 的异常值）")
    lines.append(f"  有效记录: {len(ages)}   跳过异常: {skipped}")
    lines.append(f"  平均年龄: {statistics.mean(age_values):.1f} 岁")
    lines.append(f"  年龄中位数: {statistics.median(age_values):.1f} 岁")
    lines.append("")

    # ---- 4. 年龄最大 / 最小患者 ----
    # max/min 配合 key=lambda：告诉它"按元组的第 2 个元素（年龄）比大小"
    oldest = max(ages, key=lambda x: x[1])
    youngest = min(ages, key=lambda x: x[1])
    lines.append("【年龄极值】")
    lines.append(f"  最年长: {oldest[0]}，{oldest[1]} 岁")
    lines.append(f"  最年轻: {youngest[0]}，{youngest[1]} 岁")
    lines.append("")

    # ---- 5. 高血压患者数与占比 ----
    ht = count_hypertension(rows)
    ratio = ht / len(rows) * 100
    lines.append("【高血压】")
    lines.append(f"  高血压患者: {ht} 人   占比: {ratio:.1f}%")

    return "\n".join(lines)


def main() -> None:
    rows = load_rows(DATA)
    report = build_report(rows)

    # 打印到屏幕
    print(report)

    # 写入 summary.txt（覆盖式写入；encoding 一定要写 utf-8，否则中文可能乱码）
    SUMMARY.write_text(report + "\n", encoding="utf-8")
    print(f"\n✅ 汇总已写入：{SUMMARY}")


if __name__ == "__main__":
    main()
