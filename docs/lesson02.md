# 第 02 集《让电脑替你算 BMI》

> 🎯 **本集痛点**：值班时手动算 BMI、判断血压分级，算到怀疑人生。
> 🏆 **通关奖励**：一个输入身高体重血压、秒出结论的小工具。

## 剧情
凌晨三点，小雨盯着一堆体检表手算 BMI。旁边的代码搭子幽幽地说：
"这活儿，我 0.001 秒能干完 300 个。"

## 你要学的
- 变量、函数、条件判断（`if/elif/else`）——用医学场景学，不枯燥。
- 类型注解 `weight: float`，让代码自己写"说明书"。

## 关键代码
```python
def calc_bmi(weight_kg: float, height_m: float) -> float:
    return weight_kg / (height_m ** 2)

def bp_grade(sbp, dbp):
    if sbp >= 180 or dbp >= 110: return "3级高血压"
    ...
```

## 动手
```bash
uv run python lessons/lesson02_syntax/bmi.py
```

## 课后练习
1. 加一个函数 `map_egfr()`，根据 eGFR 值判断 CKD 分期。
2. 把 BMI 分类的中文改成带 emoji（如 正常 ✅ / 肥胖 ⚠️）。
3. 让程序循环接收多个患者输入，直到你输入 "q" 退出。

## 彩蛋
函数就像"医嘱模板"：写一次，到处开。
