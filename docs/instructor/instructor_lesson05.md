# 讲师手册 · 第 05 课《主任要的汇总表，5 秒搞定》

## 🎯 教学目标
- 掌握 `groupby`、`pd.cut`、`pivot_table`
- 能把"按 X 分组算 Y"的需求翻译成代码

## ⏱️ 时间分配
钩子8 / 概念28 / 演示24 / 练习40 / AI 10 / 收尾10

## 🎬 钩子
"'按科室、性别、年龄段给我汇总一下'——听到这句想请假？今天让它变 5 秒的事。"

## 🧠 讲解要点
1. **groupby 三步曲**：分组(split) → 应用(apply) → 合并(combine)。
2. `pd.cut`：连续变量分箱，`bins` 定边界、`labels` 起名字。
3. `pivot_table`：Excel 数据透视表的代码版，`index/columns/values/aggfunc`。
4. `observed=True`：分类变量分组时避免空组警告（教学演示可提一句）。

## ⚠️ 易错点
- groupby 后忘了选列/聚合函数
- cut 的 bins 边界包含关系（默认左开右闭）
- 忘记过滤 age<0 的脏数据 → 结果被污染（呼应第4课）

## ❓ 常见学生问题
- **Q: groupby 和 pivot_table 有啥区别？** A: 一维分组用 groupby，二维交叉用 pivot_table，本质相通。
- **Q: 这不就是 SQL 吗？** A: 对！掌握它等于掌握半个 SQL。

## 🖊️ 演示脚本
```bash
uv run python lessons/lesson05_pandas_stats/stats.py
```

## ✅ 练习答案要点
1. 患病率排序：`groupby("department")["hypertension"].mean().sort_values()`
2. 透视表：`pivot_table(index="age_group",columns="sex",values="glucose",aggfunc="mean")`
3. 导出 Excel：`df.to_excel("out.xlsx")`（需 openpyxl，提醒 uv add）
