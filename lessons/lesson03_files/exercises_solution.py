"""第 03 课 课后练习 · 参考答案（1-4 题，全部用标准库）。

请先自己动手，再来对答案！

练习清单：
  1. 统计各科室的高血压比例（分组 + 计数）
  2. 按年龄分组计数（0-17 少年 / 18-59 中青年 / 60+ 老年，跳过 age<0）
  3. 导出指定科室的患者名单到 txt 文件
  4. 用集合(set)找出"同时出现在高血压和高血糖名单里"的患者

运行： uv run python lessons/lesson03_files/exercises_solution.py
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
OUT_DIR = Path(__file__).resolve().parent


def load_rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# 练习 1：统计各科室的高血压比例
def hypertension_ratio_by_dept(rows: list[dict]) -> dict[str, float]:
    """返回 {科室: 高血压占比(%)}。

    思路：分别数每个科室的"总人数"和"高血压人数"，再相除。
    """
    total = Counter(r["department"] for r in rows)
    ht = Counter(r["department"] for r in rows if r["hypertension"] == "1")
    return {dept: ht[dept] / n * 100 for dept, n in total.items()}


# 练习 2：按年龄分组计数（跳过 age<0）
def age_group(age: int) -> str:
    if age < 18:
        return "少年(0-17)"
    elif age < 60:
        return "中青年(18-59)"
    else:
        return "老年(60+)"


def count_age_groups(rows: list[dict]) -> Counter:
    counter: Counter = Counter()
    for r in rows:
        age = int(r["age"])       # CSV 里是字符串，先转 int
        if age < 0:               # 跳过 -1 这类异常
            continue
        counter[age_group(age)] += 1
    return counter


# 练习 3：导出指定科室的患者名单到 txt
def export_department(rows: list[dict], dept: str, out_path: Path) -> int:
    """把某科室的患者写进 out_path，返回导出的条数。"""
    selected = [r for r in rows if r["department"] == dept]  # 列表推导式筛选
    lines = [f"{dept} 患者名单（共 {len(selected)} 人）", "-" * 30]
    for r in selected:
        lines.append(f"{r['patient_id']}  年龄:{r['age']}  性别:{r['sex'] or '缺失'}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(selected)


# 练习 4：用集合找"高血压 且 高血糖"的患者
def high_risk_patients(rows: list[dict], glucose_cut: float = 7.0) -> set[str]:
    """集合运算：高血压患者 与 高血糖患者 取交集。

    注意：glucose 列有 6 个空值，转 float 前要先判断非空。
    """
    hypertension_ids = {r["patient_id"] for r in rows if r["hypertension"] == "1"}
    hyperglycemia_ids = {
        r["patient_id"]
        for r in rows
        if r["glucose"] and float(r["glucose"]) >= glucose_cut
    }
    return hypertension_ids & hyperglycemia_ids  # & 是集合"交集"


def main() -> None:
    rows = load_rows(DATA)

    print("=== 练习1：各科室高血压比例 ===")
    ratios = hypertension_ratio_by_dept(rows)
    # 按比例从高到低排序（sorted + lambda）
    for dept, pct in sorted(ratios.items(), key=lambda x: x[1], reverse=True):
        print(f"  {dept}: {pct:.1f}%")

    print("\n=== 练习2：按年龄分组计数 ===")
    for group, n in count_age_groups(rows).most_common():
        print(f"  {group}: {n} 人")

    print("\n=== 练习3：导出心内科名单 ===")
    out = OUT_DIR / "dept_cardiology.txt"
    n = export_department(rows, "心内科", out)
    print(f"  已导出 {n} 人到 {out.name}")

    print("\n=== 练习4：高血压且高血糖的高危患者 ===")
    ids = high_risk_patients(rows)
    print(f"  高危患者共 {len(ids)} 人")
    # 用 defaultdict 顺手演示：按科室归拢这些高危患者
    by_dept: dict[str, list[str]] = defaultdict(list)
    for r in rows:
        if r["patient_id"] in ids:
            by_dept[r["department"]].append(r["patient_id"])
    for dept, pids in sorted(by_dept.items()):
        print(f"  {dept}: {len(pids)} 人")


if __name__ == "__main__":
    main()
