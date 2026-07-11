"""可交互 demo · 临床数据看板（第 07 课，读合成数据）。"""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "patients_sample.csv"

st.set_page_config(page_title="临床数据看板", page_icon="📊", layout="wide")
st.title("📊 临床数据看板")
st.caption("对应第 07 课《我做了个网站，同事都惊了》—— 数据为 200 条合成假患者，零隐私风险。")


@st.cache_data
def load_data():
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    return df


if not DATA.exists():
    st.error(f"未找到数据文件：{DATA}")
    st.stop()

df = load_data()

depts = st.sidebar.multiselect(
    "选择科室", sorted(df["department"].unique()),
    default=sorted(df["department"].unique()),
)
age_range = st.sidebar.slider(
    "年龄范围", int(df["age"].min()), int(df["age"].max()),
    (int(df["age"].min()), int(df["age"].max())),
)

view = df[
    df["department"].isin(depts)
    & df["age"].between(age_range[0], age_range[1])
]

c1, c2, c3 = st.columns(3)
c1.metric("患者数", len(view))
c2.metric("平均年龄", f"{view['age'].mean():.1f}" if len(view) else "—")
c3.metric("高血压比例", f"{view['hypertension'].mean():.1%}" if len(view) else "—")

st.subheader("年龄分布")
if len(view):
    st.bar_chart(view["age"].value_counts().sort_index())

st.subheader("各科室平均血压")
if len(view):
    st.dataframe(
        view.groupby("department")[["sbp", "dbp"]].mean().round(1),
        use_container_width=True,
    )

st.subheader("数据明细")
st.dataframe(view, use_container_width=True, height=300)

st.download_button(
    "⬇️ 下载筛选后的数据 (CSV)",
    view.to_csv(index=False).encode("utf-8-sig"),
    "filtered_patients.csv",
    "text/csv",
)
