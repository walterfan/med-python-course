"""课程讲义浏览页 —— 渲染每堂课的学生讲义 + 展示示例源码。"""
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
LESSONS = ROOT / "lessons"

st.set_page_config(page_title="课程讲义", page_icon="📖", layout="wide")
st.title("📖 课程讲义")

# 每课编号 -> (标题, 示例代码相对路径)
CATALOG = {
    "01": ("环境配好，人生开挂", "lesson01_setup/hello.py"),
    "02": ("让电脑替你算 BMI", "lesson02_syntax/bmi.py"),
    "03": ("200 个患者，我数到崩溃", "lesson03_files/read_patients.py"),
    "04": ("这数据也太脏了吧", "lesson04_pandas_clean/clean.py"),
    "05": ("主任要的汇总表，5 秒搞定", "lesson05_pandas_stats/stats.py"),
    "06": ("一图胜千言", "lesson06_viz/plots.py"),
    "07": ("我做了个网站，同事都惊了", "lesson07_streamlit/dashboard.py"),
    "08": ("文献看不完？让爬虫先帮你挑", "lesson08_pubmed/search.py"),
    "09": ("PDF 里的字，我要抠出来", "lesson09_pdf/extract.py"),
    "10": ("英文摘要？AI 三秒翻译+划重点", "lesson10_llm/translate_summarize.py"),
    "11": ("我问它，它从论文里找答案", "lesson11_rag/mini_rag.py"),
    "12": ("我训了个模型预测高血压", "lesson12_ml_train/train.py"),
    "13": ("这模型靠谱吗？ROC 说了算", "lesson13_ml_eval/evaluate.py"),
    "14": ("终极形态：科研自动化助手", "lesson14_capstone/research_assistant.py"),
}

options = [f"第 {num} 课 · {title}" for num, (title, _) in CATALOG.items()]
choice = st.sidebar.radio("选择一堂课", options, index=0)
num = choice.split(" ")[1]  # "第 01 课..." -> "01"
title, code_rel = CATALOG[num]

tab_doc, tab_code, tab_teacher = st.tabs(["📄 学生讲义", "💻 示例代码", "👨‍🏫 讲师手册"])

with tab_doc:
    doc_path = DOCS / f"lesson{num}.md"
    if doc_path.exists():
        st.markdown(doc_path.read_text(encoding="utf-8"))
    else:
        st.warning(f"未找到讲义：{doc_path.name}")

with tab_code:
    code_path = LESSONS / code_rel
    if code_path.exists():
        st.caption(f"`lessons/{code_rel}`")
        st.code(code_path.read_text(encoding="utf-8"), language="python")
        st.info(f"运行： `uv run python lessons/{code_rel}`")
    else:
        st.warning(f"未找到示例代码：{code_rel}")

with tab_teacher:
    t_path = DOCS / "instructor" / f"instructor_lesson{num}.md"
    if t_path.exists():
        st.markdown(t_path.read_text(encoding="utf-8"))
    else:
        st.warning(f"未找到讲师手册：{t_path.name}")
