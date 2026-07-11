"""第 06 课：数据可视化 —— matplotlib / seaborn。
运行： uv run python lessons/lesson06_viz/plots.py
生成 age_dist.png 和 corr_heatmap.png
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 无界面环境也能出图
import matplotlib.pyplot as plt
import seaborn as sns

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
OUT = Path(__file__).parent


def main() -> None:
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")

    # 年龄分布直方图
    plt.figure(figsize=(6, 4))
    sns.histplot(df["age"], bins=20, kde=True)
    plt.title("Age Distribution")
    plt.tight_layout()
    plt.savefig(OUT / "age_dist.png", dpi=120)
    plt.close()

    # 相关性热图
    plt.figure(figsize=(6, 5))
    corr = df[["age", "sbp", "dbp", "glucose", "bmi"]].corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")
    plt.title("Correlation Heatmap")
    plt.tight_layout()
    plt.savefig(OUT / "corr_heatmap.png", dpi=120)
    plt.close()

    print(f"图已保存到 {OUT}")


if __name__ == "__main__":
    main()
