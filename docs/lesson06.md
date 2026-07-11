# 第 06 集《一图胜千言（还不用 PPT 手画）》

> 🎯 **本集痛点**：组会要图，你在 PPT 里手画柱状图，画到手抖还不对齐。
> 🏆 **通关奖励**：代码自动出年龄分布图、指标相关性热图，随时可复现。

## 你要学的
- `matplotlib` 打底、`seaborn` 美颜。
- 直方图 `histplot`、热图 `heatmap`。
- 保存高清图 `savefig(dpi=120)` 直接进论文。

## 动手
```bash
uv run python lessons/lesson06_viz/plots.py
# 生成 age_dist.png 和 corr_heatmap.png
```

## 课后练习
1. 画一张"不同科室血压"的箱线图（`sns.boxplot`）。
2. 给热图换个配色，导出成论文要求的 300 dpi。
3. 画血糖 vs BMI 的散点图并加回归线（`sns.regplot`）。

## 彩蛋
审稿人最爱问"图能重画吗"。用代码的你：能，随便重画，还带源码。
