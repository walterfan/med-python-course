# 讲师手册 · 第 06 课《一图胜千言》

## 🎯 教学目标
- 掌握 matplotlib 打底 + seaborn 美化
- 会画直方图、热图并导出高清图进论文

## ⏱️ 时间分配
钩子8 / 概念25 / 演示28 / 练习39 / AI 10 / 收尾10

## 🎬 钩子
"组会要图，你在 PPT 里手画柱状图对不齐——代码画的图能一键重现、还带源码。"

## 🧠 讲解要点
1. `matplotlib.use("Agg")`：无界面环境也能出图（服务器/CI）。上课本地可省略。
2. figure → 画 → `savefig(dpi=120)` → `close()` 的标准流程。
3. seaborn 是 matplotlib 的"美颜滤镜"，一行 `histplot/heatmap` 顶十行。
4. **相关性热图 ≠ 因果**：反复强调，医学生尤其要警惕。
5. 论文出图 dpi 至少 300。

## ⚠️ 易错点
- 中文乱码 → 需设置中文字体（可留作加分项，示例用英文标题规避）
- 忘记 close 导致图叠在一起
- 保存路径搞错，找不到图

## ❓ 常见学生问题
- **Q: matplotlib 和 seaborn 用哪个？** A: seaborn 出好看的统计图，matplotlib 做精细调整，配合用。
- **Q: 相关性 0.7 算强吗？** A: 看领域，但记住相关不等于因果。

## 🖊️ 演示脚本
```bash
uv run python lessons/lesson06_viz/plots.py
open lessons/lesson06_viz/age_dist.png   # macOS 打开图
```

## ✅ 练习答案要点
1. 箱线图：`sns.boxplot(data=df,x="department",y="sbp")`
2. 300dpi：`savefig(...,dpi=300)`
3. 回归线：`sns.regplot(data=df,x="bmi",y="glucose")`
