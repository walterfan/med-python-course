"""第 05 课 课后练习 · 参考答案。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson05_pandas_stats/exercises_solution.py

数据同样做最小清洗（age>0、glucose 转数值、年龄分箱）。
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


def load_data() -> pd.DataFrame:
    """读原始数据 + 最小清洗（与 stats.py 保持一致）。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    df["age_group"] = pd.cut(
        df["age"],
        bins=[0, 40, 60, 200],
        labels=["青年", "中年", "老年"],
    )
    return df


# 练习 1：各科室高血压患病率并排序
def exercise1(df: pd.DataFrame) -> pd.Series:
    """0/1 列求均值就是患病率，再从高到低排序。"""
    return (
        df.groupby("department")["hypertension"]
        .mean()
        .round(3)
        .sort_values(ascending=False)
    )


# 练习 2：年龄段 x 性别 的平均血糖透视表
def exercise2(df: pd.DataFrame) -> pd.DataFrame:
    return pd.pivot_table(
        df,
        index="age_group",
        columns="sex",
        values="glucose",
        aggfunc="mean",
        observed=True,  # 分类列只保留实际出现的组
    ).round(2)


# 练习 3：把汇总结果导出
def exercise3(df: pd.DataFrame) -> Path:
    """原题让导出 Excel（df.to_excel），但 to_excel 需要额外的 openpyxl 包。

    当前环境未安装 openpyxl，为保证脚本一定能跑通，这里改用 to_csv。
    如果你确实要导出 .xlsx，先安装依赖：
        uv add openpyxl
    然后把下面 to_csv 换成 to_excel 即可：
        summary.to_excel(out_path.with_suffix(".xlsx"))
    """
    summary = df.groupby("department").agg(
        人数=("patient_id", "count"),
        平均收缩压=("sbp", "mean"),
        高血压患病率=("hypertension", "mean"),
    ).round(2)
    out_path = Path(__file__).resolve().parent / "exercise_summary.csv"
    # utf-8-sig：Excel 打开中文不乱码
    summary.to_csv(out_path, encoding="utf-8-sig")
    return out_path


# 练习 4：生成一张简化版论文 Table 1
def exercise4(df: pd.DataFrame) -> pd.DataFrame:
    """论文 Table 1 常按分组列出基线特征。

    这里按性别分组，列出人数、平均年龄、平均 BMI、平均血压、高血压患病率。
    真实论文还会写成 "均值 ± 标准差" 并附组间检验 p 值。
    """
    table1 = df.groupby("sex").agg(
        n=("patient_id", "count"),
        年龄_均值=("age", "mean"),
        年龄_标准差=("age", "std"),
        BMI_均值=("bmi", "mean"),
        收缩压_均值=("sbp", "mean"),
        高血压患病率=("hypertension", "mean"),
    ).round(2)
    return table1


if __name__ == "__main__":
    data = load_data()

    print("=== 练习1：各科室高血压患病率（排序）===")
    print(exercise1(data))

    print("\n=== 练习2：年龄段 x 性别 平均血糖 ===")
    print(exercise2(data))

    print("\n=== 练习3：导出汇总表 ===")
    path = exercise3(data)
    print(f"已导出 -> {path.name}（未装 openpyxl，改用 CSV）")

    print("\n=== 练习4：简化版 Table 1（按性别）===")
    print(exercise4(data))
