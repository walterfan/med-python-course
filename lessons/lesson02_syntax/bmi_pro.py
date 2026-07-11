"""第 02 课（进阶）：批量 BMI/血压分级 + 交互输入 + eGFR CKD 分期。

在基础版 bmi.py 之上，演示三件"更接近真实工作"的事：
  1. 参数校验（身高非法时报错，而不是算出离谱结果）
  2. 批量处理一整张体检表（列表 + 字典 + for 循环）
  3. 交互模式：逐个录入患者，直到输入 q 退出

运行：
  uv run python lessons/lesson02_syntax/bmi_pro.py                # 跑内置示例表
  uv run python lessons/lesson02_syntax/bmi_pro.py --interactive  # 逐个手动录入
"""
from __future__ import annotations

import sys


def calc_bmi(weight_kg: float, height_m: float) -> float:
    """计算 BMI = 体重(kg) / 身高(m)^2。身高非法时抛出 ValueError。"""
    if height_m <= 0:
        raise ValueError(f"身高必须为正数（单位：米），收到 {height_m}")
    if height_m > 3:
        # 常见错误：把厘米当成米传进来（如 175）
        raise ValueError(f"身高看起来像厘米？请用米，例如 1.75（收到 {height_m}）")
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
    """中国高血压分级（教学简化版）。必须从最严重往下判断。"""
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


def map_egfr(egfr: float) -> str:
    """按 eGFR 判断 CKD 分期（KDIGO 教学简化版）。"""
    if egfr >= 90:
        return "G1（正常或偏高）"
    elif egfr >= 60:
        return "G2（轻度下降）"
    elif egfr >= 30:
        return "G3（中度下降）"
    elif egfr >= 15:
        return "G4（重度下降）"
    else:
        return "G5（肾衰竭）"


def assess(patient: dict) -> dict:
    """对单个患者做一次完整评估，返回带结论的新字典。"""
    bmi = calc_bmi(patient["weight"], patient["height"])
    return {
        "name": patient.get("name", "匿名"),
        "bmi": round(bmi, 1),
        "bmi_cat": bmi_category(bmi),
        "bp": bp_grade(patient["sbp"], patient["dbp"]),
    }


# 内置示例体检表：一个"列表"，里面每个元素是一个"字典"（一条记录）
SAMPLE_TABLE = [
    {"name": "张伟", "weight": 70.0, "height": 1.75, "sbp": 118, "dbp": 76},
    {"name": "李娜", "weight": 82.0, "height": 1.60, "sbp": 152, "dbp": 96},
    {"name": "王强", "weight": 95.0, "height": 1.72, "sbp": 190, "dbp": 118},
    {"name": "赵敏", "weight": 48.0, "height": 1.65, "sbp": 108, "dbp": 68},
]


def run_batch() -> None:
    print("=== 批量体检报告 ===")
    print(f"{'姓名':<6}{'BMI':>6}  {'体型':<6}{'血压分级'}")
    for p in SAMPLE_TABLE:
        r = assess(p)
        print(f"{r['name']:<6}{r['bmi']:>6}  {r['bmi_cat']:<6}{r['bp']}")

    print("\n=== eGFR / CKD 分期示例 ===")
    for egfr in (105, 75, 45, 20, 8):
        print(f"  eGFR {egfr:>3} -> {map_egfr(egfr)}")


def run_interactive() -> None:
    print("逐个录入患者（输入 q 退出）")
    while True:
        raw = input("\n身高(m) 体重(kg) 收缩压 舒张压，空格分隔（q 退出）: ").strip()
        if raw.lower() == "q":
            print("再见 👋")
            break
        try:
            h, w, sbp, dbp = raw.split()
            r = assess({"height": float(h), "weight": float(w),
                        "sbp": int(sbp), "dbp": int(dbp)})
            print(f"  BMI={r['bmi']}（{r['bmi_cat']}），血压：{r['bp']}")
        except ValueError as e:
            print(f"  ⚠️ 输入有误：{e}")


if __name__ == "__main__":
    if "--interactive" in sys.argv:
        run_interactive()
    else:
        run_batch()
