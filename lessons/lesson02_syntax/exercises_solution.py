"""第 02 课 课后练习 · 参考答案。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson02_syntax/exercises_solution.py
"""


# 练习 1：eGFR -> CKD 分期
def map_egfr(egfr: float) -> str:
    """从大往小排：一旦命中就返回，逻辑最清晰。"""
    if egfr >= 90:
        return "G1"
    elif egfr >= 60:
        return "G2"
    elif egfr >= 30:
        return "G3"
    elif egfr >= 15:
        return "G4"
    else:
        return "G5"


# 练习 2：带 emoji 的 BMI 分类
def bmi_category_emoji(bmi: float) -> str:
    if bmi < 18.5:
        return "偏瘦 🍃"
    elif bmi < 24:
        return "正常 ✅"
    elif bmi < 28:
        return "超重 ⚠️"
    else:
        return "肥胖 🔴"


# 练习 4：健壮的 BMI（身高非法时抛异常）
def calc_bmi_safe(weight_kg: float, height_m: float) -> float:
    if height_m <= 0:
        raise ValueError("身高必须为正数（单位：米）")
    return weight_kg / (height_m ** 2)


# 练习 3：循环接收多个患者，直到输入 q
def loop_demo() -> None:
    """演示 while True + break。此处用内置数据模拟，避免自动运行时卡在 input。"""
    demo_inputs = ["1.75 70", "1.60 82", "q"]
    for raw in demo_inputs:
        print(f"> {raw}")
        if raw.lower() == "q":
            print("退出循环")
            break
        h, w = raw.split()
        bmi = calc_bmi_safe(float(w), float(h))
        print(f"  BMI={bmi:.1f} -> {bmi_category_emoji(bmi)}")


if __name__ == "__main__":
    print("=== 练习1：eGFR 分期 ===")
    for e in (105, 75, 45, 20, 8):
        print(f"  eGFR {e} -> {map_egfr(e)}")

    print("\n=== 练习2：emoji 分类 ===")
    for b in (17.0, 22.0, 26.0, 31.0):
        print(f"  BMI {b} -> {bmi_category_emoji(b)}")

    print("\n=== 练习3：循环录入（模拟）===")
    loop_demo()

    print("\n=== 练习4：健壮性 ===")
    try:
        calc_bmi_safe(70, 0)
    except ValueError as e:
        print(f"  捕获到预期错误：{e}")
