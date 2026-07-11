"""第 07 课：Streamlit 交互式临床数据看板。

运行（务必用 streamlit run，别直接 python）：
    uv run streamlit run lessons/lesson07_streamlit/dashboard.py
浏览器会自动打开 http://localhost:8501
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # 无界面环境也能出图（Streamlit 里不弹窗，交给 st.pyplot）
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# 让 matplotlib 图里的中文标题正常显示（macOS 常用苹方，缺失时退回其它中文字体）
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti SC", "STHeiti",
                                   "Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False  # 负号正常显示

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


@st.cache_data
def load_data():
    """读取并轻度清洗数据。用 @st.cache_data 缓存：只在第一次跑，后续交互直接复用。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()  # 顺手去掉年龄异常（<=0）的脏行
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    return df


# ---------- 页面头 ----------
st.set_page_config(page_title="临床数据看板", page_icon="🩺", layout="wide")
st.title("🩺 临床数据看板")
st.caption("对应第 07 课《我做了个网站，同事都惊了》。数据为 200 条合成假患者，零隐私风险。")

if not DATA.exists():
    st.error(f"未找到数据文件：{DATA}")
    st.stop()

df = load_data()

# ---------- 侧边栏：筛选器 ----------
st.sidebar.header("🔍 筛选条件")

dept = st.sidebar.multiselect(
    "选择科室（可多选）",
    sorted(df["department"].unique()),
    default=sorted(df["department"].unique()),
)

age_min, age_max = int(df["age"].min()), int(df["age"].max())
age_range = st.sidebar.slider(
    "年龄范围",
    min_value=age_min,
    max_value=age_max,
    value=(age_min, age_max),  # 默认全选
)

sex_options = ["全部"] + sorted(df["sex"].unique())
sex_choice = st.sidebar.selectbox("性别", sex_options, index=0)

# ---------- 应用筛选 ----------
view = df[
    df["department"].isin(dept)
    & df["age"].between(age_range[0], age_range[1])
]
if sex_choice != "全部":
    view = view[view["sex"] == sex_choice]

# ---------- 指标卡 ----------
st.subheader("📈 关键指标")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("患者数", len(view))
c2.metric("平均年龄", f"{view['age'].mean():.1f}" if len(view) else "—")
c3.metric("高血压比例", f"{view['hypertension'].mean():.1%}" if len(view) else "—")
c4.metric("平均血糖", f"{view['glucose'].mean():.1f}" if len(view) else "—")
c5.metric("平均 BMI", f"{view['bmi'].mean():.1f}" if len(view) else "—")

if len(view) == 0:
    st.warning("当前筛选条件下没有患者，请放宽条件。")
    st.stop()

# ---------- 内置图表 ----------
left, right = st.columns(2)

with left:
    st.subheader("年龄分布")
    st.bar_chart(view["age"].value_counts().sort_index())

with right:
    st.subheader("各科室平均血糖")
    st.bar_chart(view.groupby("department")["glucose"].mean().round(2))

# ---------- 嵌入 matplotlib 图：各科室高血压比例 ----------
st.subheader("各科室高血压比例（matplotlib 图）")
hyp_rate = view.groupby("department")["hypertension"].mean().sort_values()

fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(hyp_rate.index, hyp_rate.values, color="#d9534f")
ax.set_xlabel("高血压比例")
ax.set_title("各科室高血压比例")
for i, v in enumerate(hyp_rate.values):  # 在每根柱子末尾标百分比
    ax.text(v, i, f" {v:.0%}", va="center")
fig.tight_layout()
st.pyplot(fig)  # 把 matplotlib 图对象交给 streamlit 渲染

# ---------- 数据表 ----------
st.subheader("📋 数据明细")
st.dataframe(view, use_container_width=True, height=300)

# ---------- 下载按钮 ----------
st.download_button(
    label="⬇️ 下载筛选后的数据 (CSV)",
    data=view.to_csv(index=False).encode("utf-8-sig"),  # utf-8-sig 防 Excel 打开中文乱码
    file_name="filtered_patients.csv",
    mime="text/csv",
)
