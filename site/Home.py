"""课程网站 · 首页（Streamlit 多页应用入口）。
运行： uv run streamlit run site/Home.py
"""
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

st.set_page_config(
    page_title="给医学生的 Python 求生指南",
    page_icon="🩺",
    layout="wide",
)

st.title("🩺 给医学生的 Python 求生指南")
st.subheader("两周 · 14 堂课 · 从「背不完的书」到「让代码替我干活」")

st.markdown(
    """
> 你已经背了那么多年书，是时候让机器帮你背一点了。
>
> 这门课不讲枯燥的语法，而是解决你**真实的痛**：熬夜整理 Excel、文献看不完、
> 英文摘要读到头秃、统计不会做、想搞点 AI 又无从下手。
>
> 每堂课 = **一个真实痛点 + 一个能跑的小工具 + 一点会心一笑的梗**。
"""
)

col1, col2, col3 = st.columns(3)
col1.metric("课时", "14 堂")
col2.metric("周期", "2 周")
col3.metric("工具链", "uv · opencode · LLM")

st.divider()

st.header("🎬 剧情线（课程总览）")

LESSONS = [
    ("01", "环境配好，人生开挂", "用 uv 一键搞定环境，告别「我电脑上是好的」"),
    ("02", "让电脑替你算 BMI", "输入身高体重血压，秒出 BMI 和血压分级"),
    ("03", "200 个患者，我数到崩溃", "一行代码统计全院数据"),
    ("04", "这数据也太脏了吧", "一键清洗「脏」临床表"),
    ("05", "主任要的汇总表，5 秒搞定", "按科室/性别/年龄分组统计"),
    ("06", "一图胜千言", "自动出年龄分布图、相关性热图"),
    ("07", "我做了个网站，同事都惊了", "Streamlit 交互式临床看板"),
    ("08", "文献看不完？让爬虫先帮你挑", "关键词自动检索 PubMed 论文"),
    ("09", "PDF 里的字，我要抠出来", "批量下载论文 + 自动抽正文"),
    ("10", "英文摘要？AI 三秒翻译+划重点", "LLM 翻译 + 自动总结要点"),
    ("11", "我问它，它从论文里找答案", "文献问答助手（RAG 雏形）"),
    ("12", "我训了个模型预测高血压", "sklearn 逻辑回归分类器"),
    ("13", "这模型靠谱吗？ROC 说了算", "ROC 曲线 + 混淆矩阵 + 可解释性"),
    ("14", "终极形态：科研自动化助手", "端到端 pipeline + AI 结对编程"),
]

week1 = [x for x in LESSONS if int(x[0]) <= 7]
week2 = [x for x in LESSONS if int(x[0]) > 7]

c1, c2 = st.columns(2)
with c1:
    st.markdown("### 📗 第一周 · 菜鸟规培")
    for num, title, reward in week1:
        st.markdown(f"**第 {num} 课 · {title}**  \n:gray[🏆 {reward}]")
with c2:
    st.markdown("### 📘 第二周 · 住院总的自我修养")
    for num, title, reward in week2:
        st.markdown(f"**第 {num} 课 · {title}**  \n:gray[🏆 {reward}]")

st.divider()
st.info(
    "👈 用左侧边栏进入 **课程讲义**（逐课阅读+看源码）、"
    "**BMI 计算器** 和 **临床数据看板** 两个可交互 demo。"
)

st.caption(
    "⚠️ 数据伦理红线：本课全用合成假数据。真实科研中处理患者数据务必脱敏、"
    "遵守伦理审查，绝不外传或上传至在线大模型。"
)
