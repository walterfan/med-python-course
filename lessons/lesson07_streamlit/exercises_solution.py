"""第 07 课·课后练习参考答案：整合练习 1-3 的完整看板。

练习 1：年龄范围滑块筛选
练习 2：下载按钮导出筛选后数据
练习 3：把第 06 课风格的图表（年龄分布直方图 + 相关性热图）嵌进看板

运行（务必用 streamlit run，别直接 python）：
    uv run streamlit run lessons/lesson07_streamlit/exercises_solution.py
浏览器会自动打开 http://localhost:8501
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # 无界面环境也能出图
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

# 让 matplotlib 图里的中文标题正常显示
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti SC", "STHeiti",
                                   "Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


@st.cache_data
def load_data():
    """读取并轻度清洗数据。缓存后，拖动滑块不会每次都重读磁盘。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    return df


st.set_page_config(page_title="看板练习答案", page_icon="🎓", layout="wide")
st.title("🎓 临床数据看板 · 练习参考答案")
st.caption("整合练习 1-3：年龄滑块 + 下载按钮 + 嵌入第 06 课风格图表。")

if not DATA.exists():
    st.error(f"未找到数据文件：{DATA}")
    st.stop()

df = load_data()

# ---------- 侧边栏筛选（练习 1：年龄滑块） ----------
st.sidebar.header("🔍 筛选条件")
dept = st.sidebar.multiselect(
    "选择科室（可多选）",
    sorted(df["department"].unique()),
    default=sorted(df["department"].unique()),
)
age_min, age_max = int(df["age"].min()), int(df["age"].max())
age_range = st.sidebar.slider("年龄范围", age_min, age_max, (age_min, age_max))

view = df[
    df["department"].isin(dept)
    & df["age"].between(age_range[0], age_range[1])
]

# ---------- 指标卡 ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("患者数", len(view))
c2.metric("平均年龄", f"{view['age'].mean():.1f}" if len(view) else "—")
c3.metric("平均血糖", f"{view['glucose'].mean():.1f}" if len(view) else "—")
c4.metric("高血压比例", f"{view['hypertension'].mean():.1%}" if len(view) else "—")

if len(view) == 0:
    st.warning("当前筛选条件下没有患者，请放宽条件。")
    st.stop()

# ---------- 练习 3：嵌入第 06 课风格的图表 ----------
left, right = st.columns(2)

with left:
    st.subheader("年龄分布（直方图 + KDE）")
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    sns.histplot(view["age"], bins=20, kde=True, ax=ax1)
    ax1.set_title("年龄分布")
    ax1.set_xlabel("年龄")
    ax1.set_ylabel("人数")
    fig1.tight_layout()
    st.pyplot(fig1)

with right:
    st.subheader("指标相关性热图")
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    corr = view[["age", "sbp", "dbp", "glucose", "bmi"]].corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", ax=ax2)
    ax2.set_title("相关性热图")
    fig2.tight_layout()
    st.pyplot(fig2)

# ---------- 数据表 ----------
st.subheader("📋 数据明细")
st.dataframe(view, use_container_width=True, height=300)

# ---------- 练习 2：下载按钮 ----------
st.download_button(
    label="⬇️ 下载筛选后的数据 (CSV)",
    data=view.to_csv(index=False).encode("utf-8-sig"),
    file_name="filtered_patients.csv",
    mime="text/csv",
)
