"""第 04 课 课后练习 · 参考答案。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson04_pandas_clean/exercises_solution.py

本文件**独立读取原始 CSV**，绝不覆盖 clean.py 产出的 patients_clean.csv。
每道练习都封装成一个函数，互不干扰。
"""

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


def load_raw() -> pd.DataFrame:
    """每道练习都从原始数据重新读一份，保证互不影响。"""
    return pd.read_csv(DATA)


# ---------------------------------------------------------------------------
# 练习 1：均值 vs 中位数填充对比
# ---------------------------------------------------------------------------
def exercise1_mean_vs_median() -> None:
    """用均值和中位数分别填充 glucose，比较结果，思考哪个更稳健。"""
    print("=== 练习1：均值 vs 中位数填充对比 ===")
    df = load_raw()

    n_missing = int(df["glucose"].isna().sum())
    mean_val = df["glucose"].mean()
    median_val = df["glucose"].median()

    # .copy() 避免在原 df 视图上改动引发 SettingWithCopyWarning
    by_mean = df["glucose"].fillna(mean_val)
    by_median = df["glucose"].fillna(median_val)

    print(f"  glucose 缺失 {n_missing} 个")
    print(f"  均值 = {mean_val:.3f}，中位数 = {median_val:.3f}")
    print(f"  用均值填充后整列均值 = {by_mean.mean():.3f}")
    print(f"  用中位数填充后整列均值 = {by_median.mean():.3f}")
    print("  结论：血糖等医学指标常右偏（少数高值拉高均值），")
    print("        中位数不受极端值影响，更稳健，医学数据首选中位数。")


# ---------------------------------------------------------------------------
# 练习 2：检测 BMI 异常并处理
# ---------------------------------------------------------------------------
def exercise2_bmi_outliers() -> None:
    """检测 BMI 的异常值（<10 或 >60 生理上极罕见），置缺失后用中位数填充。"""
    print("\n=== 练习2：检测 BMI 异常并处理 ===")
    df = load_raw()

    low, high = 10.0, 60.0
    mask = df["bmi"].notna() & ((df["bmi"] < low) | (df["bmi"] > high))
    n_bad = int(mask.sum())
    print(f"  合理范围 {low}~{high}，检出异常 BMI：{n_bad} 个")

    if n_bad > 0:
        print(f"    异常值 -> {df.loc[mask, 'bmi'].tolist()}")
        # 用 .loc 条件赋值，异常置缺失
        df.loc[mask, "bmi"] = pd.NA

    n_missing = int(df["bmi"].isna().sum())
    median_val = df["bmi"].median()
    df["bmi"] = df["bmi"].fillna(median_val)
    print(f"  用中位数 {median_val:.2f} 填充 {n_missing} 个缺失，处理完毕")


# ---------------------------------------------------------------------------
# 练习 3：按科室分组，用组内中位数填充
# ---------------------------------------------------------------------------
def exercise3_group_median_fill() -> None:
    """按 department 分组，用**组内中位数**填充 glucose。

    比全局中位数更贴合各科室人群特征（如内分泌科血糖普遍偏高）。
    """
    print("\n=== 练习3：按科室分组用组内中位数填充 ===")
    df = load_raw()

    n_missing = int(df["glucose"].isna().sum())
    print(f"  glucose 缺失 {n_missing} 个，按科室分组填充")

    # transform 会把每组的中位数广播回原行位置，长度与 df 一致
    group_median = df.groupby("department")["glucose"].transform("median")
    df["glucose"] = df["glucose"].fillna(group_median)

    # 展示各科室的组内中位数，便于核对
    print("  各科室 glucose 中位数：")
    for dept, med in df.groupby("department")["glucose"].median().items():
        print(f"    {dept}: {med:.2f}")
    print(f"  填充后剩余缺失：{int(df['glucose'].isna().sum())}")


# ---------------------------------------------------------------------------
# 练习 4：生成缺失值报告表
# ---------------------------------------------------------------------------
def exercise4_missing_report() -> None:
    """生成一张缺失值报告表：每列缺失数量 + 缺失比例，按缺失多少排序。"""
    print("\n=== 练习4：生成缺失值报告表 ===")
    df = load_raw()

    n_rows = len(df)
    report = pd.DataFrame(
        {
            "缺失数量": df.isna().sum(),
            "缺失比例(%)": (df.isna().sum() / n_rows * 100).round(2),
        }
    )
    # 按缺失数量从多到少排序，只看有缺失的列
    report = report.sort_values("缺失数量", ascending=False)
    print(report.to_string())
    print(f"  （总行数 {n_rows}）")


if __name__ == "__main__":
    exercise1_mean_vs_median()
    exercise2_bmi_outliers()
    exercise3_group_median_fill()
    exercise4_missing_report()
