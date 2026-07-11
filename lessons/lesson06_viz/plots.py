"""第 06 课：数据可视化 —— matplotlib / seaborn。

运行： uv run python lessons/lesson06_viz/plots.py

会生成 5 张图（均在本脚本同目录下）：
  age_dist.png            年龄分布直方图
  corr_heatmap.png        指标相关性热图
  bp_boxplot.png          各科室收缩压箱线图
  bmi_glucose_scatter.png BMI vs 血糖 散点图 + 回归线
  hypertension_bar.png    各科室高血压比例柱状图

注意：本脚本所有标题/坐标轴标签都用【英文】。
原因：matplotlib 默认字体不含中文字形，直接写中文标题会显示成一串“豆腐块”（□□□）。
如果你确实要出中文图，有两种做法（任选其一，放在 import pyplot 之后）：
  1) 指定系统里已有的中文字体，例如 macOS 的“PingFang SC”、Windows 的“SimHei”：
         plt.rcParams["font.sans-serif"] = ["PingFang SC"]   # Windows 改成 ["SimHei"]
         plt.rcParams["axes.unicode_minus"] = False           # 负号也要单独修，否则显示成方框
  2) 用 matplotlib.font_manager 加载一个 .ttf 字体文件后再引用。
教学示例统一用英文标签，是为了保证任何电脑上跑出来都不乱码。
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 必须在 import pyplot 之前设置：无界面/服务器环境也能出图

import matplotlib.pyplot as plt  # noqa: E402  （Agg 后端要先于 pyplot 设置，故此处顺序不可调）
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
OUT = Path(__file__).parent

# 科室中文名 -> 英文缩写。因为科室名会被画到坐标轴上，而 matplotlib 默认字体不含中文，
# 直接用中文当刻度标签会触发 “Glyph missing” 告警并显示成方块。教学示例统一转英文。
DEPT_EN = {
    "神经内科": "Neurology",
    "呼吸科": "Respiratory",
    "内分泌科": "Endocrine",
    "心内科": "Cardiology",
    "消化科": "Gastro",
}
SEX_EN = {"男": "Male", "女": "Female"}


def load_clean() -> pd.DataFrame:
    """读入原始数据并做最小清洗：去掉年龄非法行、把血糖强制转成数字、科室/性别转英文。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()  # 剔除 age<=0 的录入错误行
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")  # 坏值 -> NaN
    # 转英文标签（未在映射表中的值保持原样，避免丢数据）
    df["department"] = df["department"].map(lambda x: DEPT_EN.get(x, x))
    df["sex"] = df["sex"].map(lambda x: SEX_EN.get(x, x))
    return df


def plot_age_dist(df: pd.DataFrame) -> Path:
    """年龄分布直方图：一眼看清研究人群的年龄结构（是否偏老/偏年轻）。"""
    plt.figure(figsize=(6, 4))
    sns.histplot(df["age"], bins=20, kde=True)  # kde 叠一条平滑密度曲线
    plt.title("Age Distribution")
    plt.xlabel("Age (years)")
    plt.ylabel("Count")
    plt.tight_layout()  # 自动收紧留白，防止标签被裁掉
    path = OUT / "age_dist.png"
    plt.savefig(path, dpi=150)
    plt.close()  # 关掉当前 figure，否则下一张图会叠在这张上
    return path


def plot_corr_heatmap(df: pd.DataFrame) -> Path:
    """相关性热图：数值指标两两之间的线性相关强弱，找“谁和谁一起动”。"""
    plt.figure(figsize=(6, 5))
    corr = df[["age", "sbp", "dbp", "glucose", "bmi"]].corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1)
    plt.title("Correlation Heatmap")
    plt.tight_layout()
    path = OUT / "corr_heatmap.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_bp_boxplot(df: pd.DataFrame) -> Path:
    """各科室收缩压箱线图：比较不同科室 SBP 的中位数与离散度，箱线图能同时看到异常点。"""
    plt.figure(figsize=(7, 4))
    # hue=department 并 legend=False，是为了兼容新版 seaborn（避免 palette 无 hue 的告警）
    sns.boxplot(data=df, x="department", y="sbp", hue="department", palette="Set2", legend=False)
    plt.title("Systolic Blood Pressure by Department")
    plt.xlabel("Department")
    plt.ylabel("SBP (mmHg)")
    plt.xticks(rotation=20)  # 科室名较长，稍微转个角度免得挤在一起
    plt.tight_layout()
    path = OUT / "bp_boxplot.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_bmi_glucose_scatter(df: pd.DataFrame) -> Path:
    """BMI vs 血糖 散点图 + 回归线：看两者是否存在线性趋势（临床上肥胖常伴血糖升高）。"""
    plt.figure(figsize=(6, 4))
    sub = df.dropna(subset=["bmi", "glucose"])  # regplot 不接受 NaN，先丢掉缺失
    sns.regplot(
        data=sub,
        x="bmi",
        y="glucose",
        scatter_kws={"alpha": 0.5, "s": 20},  # 半透明+小点，密集处不糊成一团
        line_kws={"color": "red"},
    )
    plt.title("BMI vs Glucose (with regression line)")
    plt.xlabel("BMI (kg/m^2)")
    plt.ylabel("Glucose (mmol/L)")
    plt.tight_layout()
    path = OUT / "bmi_glucose_scatter.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_hypertension_bar(df: pd.DataFrame) -> Path:
    """各科室高血压比例柱状图：hypertension 是 0/1，取均值即“患病比例”。"""
    plt.figure(figsize=(7, 4))
    rate = df.groupby("department")["hypertension"].mean().reset_index()
    rate = rate.sort_values("hypertension", ascending=False)  # 从高到低排，一眼看出重灾区
    sns.barplot(
        data=rate, x="department", y="hypertension", hue="department", palette="Reds_r", legend=False
    )
    plt.title("Hypertension Prevalence by Department")
    plt.xlabel("Department")
    plt.ylabel("Hypertension Rate")
    plt.ylim(0, 1)
    plt.xticks(rotation=20)
    plt.tight_layout()
    path = OUT / "hypertension_bar.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def main() -> None:
    df = load_clean()
    outputs = [
        plot_age_dist(df),
        plot_corr_heatmap(df),
        plot_bp_boxplot(df),
        plot_bmi_glucose_scatter(df),
        plot_hypertension_bar(df),
    ]
    print("已生成以下图片：")
    for p in outputs:
        print(f"  ✅ {p}")


if __name__ == "__main__":
    main()
