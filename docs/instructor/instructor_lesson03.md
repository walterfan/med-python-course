# 讲师手册 · 第 03 课《200 个患者，我数到崩溃》

## 🎯 教学目标
- 掌握列表、字典两种数据结构
- 会用标准库 `csv` 读文件、用 `Counter` 计数
- 理解"先懂底层，再用 pandas"的教学顺序

## ⏱️ 时间分配
钩子8 / 概念25 / 演示25 / 练习42 / AI 10 / 收尾10

## 🎬 钩子
"用手指头数患者，数到 137 被叫走，回来忘了数到哪——机器不会忘。"

## 🧠 讲解要点
1. **列表**（有序、可重复）vs **字典**（键值对，像病历号→病历）。
2. `csv.DictReader`：每行变成字典，用列名取值 `row["department"]`。
3. `Counter`：一行完成分组计数，`.most_common()` 排序。
4. **为什么先用 csv 不直接上 pandas**：让学生理解数据在内存里长什么样，pandas 才不是黑魔法。

## ⚠️ 易错点
- 文件路径问题 → 讲解 `Path(__file__).resolve().parents[2]` 的用意（脱离当前工作目录也能找到数据）
- 编码问题 → 一律 `encoding="utf-8"`
- CSV 里数字读出来是字符串，需要 `int()` 转换

## ❓ 常见学生问题
- **Q: parents[2] 是什么意思？** A: 从当前文件往上跳 2 层目录，定位到项目根。
- **Q: Counter 和字典啥关系？** A: Counter 是字典的"计数特化版"。

## 🖊️ 演示脚本
```bash
uv run python lessons/lesson03_files/read_patients.py
```

## ✅ 练习答案要点
1. 男女比例：`Counter(r["sex"] for r in rows)`
2. 最大最小年龄：`max/min(rows, key=lambda r: int(r["age"]))`（注意过滤 -1）
3. 写文件：`open("summary.txt","w").write(...)`
