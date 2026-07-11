"""第 05 课：pandas 分组统计 —— 按科室/性别/年龄段汇总。
运行： uv run python lessons/lesson05_pandas_stats/stats.py
"""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


def main() -> None:
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")

    # 年龄分段
    df["age_group"] = pd.cut(df["age"], bins=[0, 40, 60, 200],
                             labels=["青年", "中年", "老年"])

    print("=== 各科室平均血压 ===")
    print(df.groupby("department")[["sbp", "dbp"]].mean().round(1))

    print("\n=== 各年龄段高血压比例 ===")
    print(df.groupby("age_group", observed=True)["hypertension"].mean().round(3))

    print("\n=== 性别 x 科室 人数透视表 ===")
    print(pd.pivot_table(df, index="department", columns="sex",
                         values="patient_id", aggfunc="count", fill_value=0))


if __name__ == "__main__":
    main()
