# 讲师手册 · 第 07 课《我做了个网站，同事都惊了》

## 🎯 教学目标
- 用 Streamlit 把脚本变交互网页，无需前端知识
- 掌握组件、筛选、缓存

## ⏱️ 时间分配
钩子8 / 概念25 / 演示30 / 练习37 / AI 10 / 收尾10

## 🎬 钩子
"你想把工具给不会写代码的同事——总不能教他敲命令行。发个网页链接谁都会点。"

## 🧠 讲解要点
1. Streamlit 运行方式特殊：`streamlit run`，不是 `python`。**每次交互整个脚本重跑**（关键心智模型）。
2. 常用组件：`st.title/metric/dataframe/bar_chart`，侧边栏 `st.sidebar`。
3. `@st.cache_data`：缓存数据加载，避免每次交互都重读。
4. 从上到下顺序执行 = 页面布局顺序。

## ⚠️ 易错点
- 用 `python dashboard.py` 运行（报错）→ 必须 `streamlit run`
- 不理解"脚本重跑"模型 → 以为变量会保留
- 端口占用 → 换端口 `--server.port 8502`

## ❓ 常见学生问题
- **Q: 为什么每次点一下整个脚本重跑？** A: Streamlit 的设计哲学，简单但要注意性能（用 cache）。
- **Q: 能部署到网上吗？** A: 能，Streamlit Community Cloud 免费，可留作拓展。

## 🖊️ 演示脚本
```bash
uv run streamlit run lessons/lesson07_streamlit/dashboard.py
```
现场拖动筛选器，让学生看指标卡实时变化。

## ✅ 练习答案要点
1. 滑块：`st.sidebar.slider("年龄",min,max,(low,high))`
2. 下载：`st.download_button("下载", df.to_csv(), "data.csv")`
3. 嵌图：`st.pyplot(fig)` 或 `st.image("age_dist.png")`
