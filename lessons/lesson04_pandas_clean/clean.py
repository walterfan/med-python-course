"""第 04 课：pandas 数据清洗 —— 处理缺失值与异常值。
运行： uv run python lessons/lesson04_pandas_clean/clean.py
"""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


def main() -> None:
    df = pd.read_csv(DATA)
    print("原始数据：", df.shape)
    print(df.isna().sum())

    # 年龄异常值（-1）设为缺失
    df.loc[df["age"] < 0, "age"] = pd.NA

    # 数值列缺失用中位数填充
    for col in ["glucose", "age"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())

    # 性别缺失填 "未知"
    df["sex"] = df["sex"].fillna("未知").replace("", "未知")

    print("\n清洗后缺失值：")
    print(df.isna().sum())
    out = Path(__file__).parent / "patients_clean.csv"
    df.to_csv(out, index=False)
    print(f"\n已保存: {out}")


if __name__ == "__main__":
    main()
