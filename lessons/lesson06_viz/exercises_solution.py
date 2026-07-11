"""第 06 课 课后练习 · 参考答案。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson06_viz/exercises_solution.py

本文件生成的图片都带 ex_ 前缀，避免覆盖主脚本 plots.py 的产物：
  ex1_bp_boxplot.png       练习1：各科室血压箱线图
  ex2_corr_heatmap.png     练习2：换配色 + 导出 300dpi 的相关性热图
  ex3_bmi_glucose_reg.png  练习3：BMI vs 血糖 散点 + 回归线
  ex4_sex_facet.png        练习4：按性别分面的年龄分布

标题/坐标轴统一用英文，原因见 plots.py 顶部说明（matplotlib 默认字体不含中文）。
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无界面环境也能出图，必须在 import pyplot 之前

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
OUT = Path(__file__).parent

# 科室/性别中文 -> 英文：这些值会出现在坐标轴上，用英文避免中文字体缺失告警（见 plots.py 说明）。
DEPT_EN = {
    "神经内科": "Neurology",
    "呼吸科": "Respiratory",
    "内分泌科": "Endocrine",
    "心内科": "Cardiology",
    "消化科": "Gastro",
}
SEX_EN = {"男": "Male", "女": "Female"}


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    df["department"] = df["department"].map(lambda x: DEPT_EN.get(x, x))
    df["sex"] = df["sex"].map(lambda x: SEX_EN.get(x, x))
    return df


# 练习 1：不同科室的血压箱线图（这里画舒张压 DBP，和主脚本的 SBP 区分开）
def ex1_bp_boxplot(df: pd.DataFrame) -> Path:
    plt.figure(figsize=(7, 4))
    sns.boxplot(data=df, x="department", y="dbp", hue="department", palette="Set3", legend=False)
    plt.title("Diastolic Blood Pressure by Department")
    plt.xlabel("Department")
    plt.ylabel("DBP (mmHg)")
    plt.xticks(rotation=20)
    plt.tight_layout()
    path = OUT / "ex1_bp_boxplot.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


# 练习 2：给热图换配色，并导出成论文常要求的 300 dpi
def ex2_corr_heatmap_300dpi(df: pd.DataFrame) -> Path:
    plt.figure(figsize=(6, 5))
    corr = df[["age", "sbp", "dbp", "glucose", "bmi"]].corr()
    # 换成 viridis 配色（对色盲更友好）；vmin/vmax 固定色标范围便于横向比较
    sns.heatmap(corr, annot=True, cmap="viridis", fmt=".2f", vmin=-1, vmax=1)
    plt.title("Correlation Heatmap (viridis, 300 dpi)")
    plt.tight_layout()
    path = OUT / "ex2_corr_heatmap.png"
    plt.savefig(path, dpi=300)  # 300 dpi 是多数期刊对位图的最低要求
    plt.close()
    return path


# 练习 3：血糖 vs BMI 散点 + 回归线
def ex3_bmi_glucose_reg(df: pd.DataFrame) -> Path:
    plt.figure(figsize=(6, 4))
    sub = df.dropna(subset=["bmi", "glucose"])
    sns.regplot(
        data=sub,
        x="bmi",
        y="glucose",
        scatter_kws={"alpha": 0.5, "s": 20},
        line_kws={"color": "darkred"},
    )
    plt.title("Glucose vs BMI (with regression line)")
    plt.xlabel("BMI (kg/m^2)")
    plt.ylabel("Glucose (mmol/L)")
    plt.tight_layout()
    path = OUT / "ex3_bmi_glucose_reg.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


# 练习 4：按性别分面画年龄分布（用 subplots 画多子图；FacetGrid 亦可）
def ex4_sex_facet(df: pd.DataFrame) -> Path:
    sexes = [s for s in df["sex"].dropna().unique() if str(s).strip() != ""]
    n = len(sexes)
    fig, axes = plt.subplots(1, n, figsize=(5 * n, 4), sharey=True)
    if n == 1:  # 只有一个子图时 axes 不是数组，统一成可迭代
        axes = [axes]
    for ax, sex in zip(axes, sexes):
        sub = df[df["sex"] == sex]
        sns.histplot(sub["age"], bins=15, kde=True, ax=ax)
        ax.set_title(f"Age Distribution (sex={sex})")
        ax.set_xlabel("Age (years)")
        ax.set_ylabel("Count")
    fig.tight_layout()
    path = OUT / "ex4_sex_facet.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


if __name__ == "__main__":
    df = load_clean()
    outputs = [
        ex1_bp_boxplot(df),
        ex2_corr_heatmap_300dpi(df),
        ex3_bmi_glucose_reg(df),
        ex4_sex_facet(df),
    ]
    print("已生成以下练习图片：")
    for p in outputs:
        print(f"  ✅ {p}")
