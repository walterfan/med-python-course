"""第 05 课：pandas 分组统计 —— 主任要的汇总表，5 秒搞定。

一次演示 groupby / agg 多指标 / pd.cut 分箱 / pivot_table 透视表 /
crosstab 列联表 / 患病率计算 / 排序 / 导出 CSV。

运行： uv run python lessons/lesson05_pandas_stats/stats.py

注意：本脚本为教学方便，直接读原始 patients_sample.csv 并做最小清洗
（只保留 age>0、把 glucose 转成数值）。生产流程里应读 lesson04 清洗后的
patients_clean.csv，把"清洗"和"统计"两个职责拆开。
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


def load_data() -> pd.DataFrame:
    """读原始数据 + 最小清洗，返回可用于统计的 DataFrame。"""
    df = pd.read_csv(DATA)
    # 只保留合理年龄（生产中这一步应由 lesson04 完成）
    df = df[df["age"] > 0].copy()
    # glucose 列可能混有字符串/空值，强制转数值，无法转的变成 NaN
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")

    # pd.cut：把连续的年龄，切成"青年/中年/老年"三箱
    # bins=[0,40,60,200] 表示区间 (0,40]、(40,60]、(60,200]
    df["age_group"] = pd.cut(
        df["age"],
        bins=[0, 40, 60, 200],
        labels=["青年", "中年", "老年"],
    )
    return df


def main() -> None:
    df = load_data()
    print(f"清洗后共 {len(df)} 条记录\n")

    # ---------- 1. groupby：按科室分堆，各自算平均血压 ----------
    print("=== 1. 各科室平均血压（split-apply-combine）===")
    print(df.groupby("department")[["sbp", "dbp"]].mean().round(1))

    # ---------- 2. agg：一次算多个指标 ----------
    # 对每个科室的收缩压，同时算 均值/中位数/标准差/人数
    print("\n=== 2. 各科室收缩压：多指标聚合（agg）===")
    sbp_summary = df.groupby("department")["sbp"].agg(
        均值="mean", 中位数="median", 标准差="std", 人数="count"
    ).round(1)
    print(sbp_summary)

    # ---------- 3. 患病率 = 0/1 列求均值 ----------
    # hypertension 是 0/1 列，求均值 = 1 的比例 = 患病率
    print("\n=== 3. 各科室高血压患病率（排序）===")
    prevalence = (
        df.groupby("department")["hypertension"]
        .mean()
        .round(3)
        .sort_values(ascending=False)  # 从高到低排，主任一眼看重点
    )
    print(prevalence)

    # ---------- 4. pd.cut 分箱后的分组统计 ----------
    print("\n=== 4. 各年龄段高血压患病率 ===")
    # observed=True：分类列 groupby 时只保留实际出现的组，避免 warning 和空组
    print(df.groupby("age_group", observed=True)["hypertension"].mean().round(3))

    # ---------- 5. pivot_table：二维透视表 ----------
    print("\n=== 5. 性别 x 科室 人数透视表 ===")
    print(
        pd.pivot_table(
            df,
            index="department",
            columns="sex",
            values="patient_id",
            aggfunc="count",
            fill_value=0,  # 空格子填 0，别留 NaN
        )
    )

    print("\n=== 6. 年龄段 x 性别 平均血糖透视表 ===")
    print(
        pd.pivot_table(
            df,
            index="age_group",
            columns="sex",
            values="glucose",
            aggfunc="mean",
            observed=True,
        ).round(2)
    )

    # ---------- 7. crosstab：列联表（计数） ----------
    # crosstab 专门数"两个分类变量的交叉次数"，比 pivot_table 更简洁
    print("\n=== 7. 科室 x 是否高血压 列联表（crosstab）===")
    print(pd.crosstab(df["department"], df["hypertension"]))

    # ---------- 8. 导出主汇总表 ----------
    # 把"各科室多指标 + 患病率"拼成一张主汇总表导出
    summary = df.groupby("department").agg(
        人数=("patient_id", "count"),
        平均年龄=("age", "mean"),
        平均收缩压=("sbp", "mean"),
        平均舒张压=("dbp", "mean"),
        平均血糖=("glucose", "mean"),
        高血压患病率=("hypertension", "mean"),
    ).round(2)
    out_path = Path(__file__).resolve().parent / "summary_stats.csv"
    # encoding="utf-8-sig"：让 Excel 打开中文不乱码
    summary.to_csv(out_path, encoding="utf-8-sig")
    print(f"\n=== 8. 主汇总表已导出 -> {out_path.name} ===")
    print(summary)


if __name__ == "__main__":
    main()
