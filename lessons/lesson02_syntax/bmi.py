"""第 02 课：Python 语法速通 —— BMI 计算与血压分级。
运行： uv run python lessons/lesson02_syntax/bmi.py
"""


def calc_bmi(weight_kg: float, height_m: float) -> float:
    """计算 BMI = 体重(kg) / 身高(m)^2"""
    return weight_kg / (height_m ** 2)


def bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "偏瘦"
    elif bmi < 24:
        return "正常"
    elif bmi < 28:
        return "超重"
    else:
        return "肥胖"


def bp_grade(sbp: int, dbp: int) -> str:
    """中国高血压分级（教学简化版）"""
    if sbp >= 180 or dbp >= 110:
        return "3级高血压（重度）"
    elif sbp >= 160 or dbp >= 100:
        return "2级高血压（中度）"
    elif sbp >= 140 or dbp >= 90:
        return "1级高血压（轻度）"
    elif sbp >= 120 or dbp >= 80:
        return "正常高值"
    else:
        return "正常"


if __name__ == "__main__":
    bmi = calc_bmi(70, 1.75)
    print(f"BMI = {bmi:.1f} -> {bmi_category(bmi)}")
    print(f"血压 145/95 -> {bp_grade(145, 95)}")
    print(f"血压 118/76 -> {bp_grade(118, 76)}")
