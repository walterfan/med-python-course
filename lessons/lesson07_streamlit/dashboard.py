"""第 07 课：Streamlit 数据看板。
运行： uv run streamlit run lessons/lesson07_streamlit/dashboard.py
"""
from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    return df


st.title("🩺 临床数据看板")
df = load_data()

dept = st.sidebar.multiselect("选择科室", df["department"].unique(),
                              default=list(df["department"].unique()))
view = df[df["department"].isin(dept)]

col1, col2, col3 = st.columns(3)
col1.metric("患者数", len(view))
col2.metric("平均年龄", f"{view['age'].mean():.1f}")
col3.metric("高血压比例", f"{view['hypertension'].mean():.1%}")

st.subheader("年龄分布")
st.bar_chart(view["age"].value_counts().sort_index())

st.subheader("数据表")
st.dataframe(view)
