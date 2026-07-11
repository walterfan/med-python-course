"""可交互 demo · BMI 计算器 + 血压分级（第 02 课）。"""
from pathlib import Path
import sys
import streamlit as st

# 复用第 02 课的函数，避免重复实现
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lessons" / "lesson02_syntax"))
from bmi import calc_bmi, bmi_category, bp_grade  # noqa: E402

st.set_page_config(page_title="BMI 计算器", page_icon="🧮", layout="centered")
st.title("🧮 BMI 计算器 + 血压分级")
st.caption("对应第 02 课《让电脑替你算 BMI》—— 这就是你两周后能做出的小工具。")

col1, col2 = st.columns(2)
with col1:
    weight = st.number_input("体重 (kg)", 20.0, 200.0, 70.0, 0.5)
    height = st.number_input("身高 (cm)", 100.0, 220.0, 175.0, 0.5)
with col2:
    sbp = st.number_input("收缩压 SBP (mmHg)", 60, 260, 120, 1)
    dbp = st.number_input("舒张压 DBP (mmHg)", 30, 160, 78, 1)

if st.button("计算", type="primary"):
    bmi = calc_bmi(weight, height / 100)
    cat = bmi_category(bmi)
    grade = bp_grade(int(sbp), int(dbp))

    m1, m2 = st.columns(2)
    m1.metric("BMI", f"{bmi:.1f}", cat)
    m2.metric("血压分级", grade)

    if cat in ("超重", "肥胖") or "高血压" in grade:
        st.warning("⚠️ 指标偏高，仅供演示，具体请遵医嘱。")
    else:
        st.success("✅ 指标在演示范围内的正常区间。")

with st.expander("看看背后的代码（第 02 课示例）"):
    code = (Path(__file__).resolve().parents[2]
            / "lessons" / "lesson02_syntax" / "bmi.py").read_text(encoding="utf-8")
    st.code(code, language="python")
