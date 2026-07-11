"""第 13 课 课后练习 · 参考答案。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson13_ml_eval/exercises_solution.py

本文件生成的图片都带 ex_ 前缀，避免覆盖主脚本 evaluate.py 的 roc.png / pr_curve.png：
  ex2_pr_curve.png   练习2：Precision-Recall 曲线

各练习：
  练习1：手算灵敏度/特异度，与 classification_report 对照验证
  练习2：画 PR 曲线
  练习3：用 cross_val_score 一次跑多个指标（AUC / 召回 / 精确率）
  练习4：扫描不同阈值，做灵敏度 vs 特异度权衡表
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无界面环境也能出图，必须在 import pyplot 之前

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    PrecisionRecallDisplay,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import cross_val_score, train_test_split  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
FEATURES = ["age", "glucose", "bmi"]
OUT = Path(__file__).parent


def load_split():
    """读数据、清洗、划分训练/测试集（各练习共用）。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    df = df.dropna(subset=FEATURES)
    X, y = df[FEATURES], df["hypertension"]
    return train_test_split(X, y, test_size=0.25, random_state=42, stratify=y), X, y


def build_model():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))


# ============================================================
# 练习 1：手算灵敏度、特异度，和 classification_report 对照
# ============================================================
def ex1_manual_metrics(y_te, y_pred) -> None:
    print("=" * 56)
    print("练习1：手算灵敏度/特异度，与 classification_report 对照")
    print("=" * 56)

    cm = confusion_matrix(y_te, y_pred)
    tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]

    sensitivity = tp / (tp + fn) if (tp + fn) else 0.0  # 召回率 recall
    specificity = tn / (tn + fp) if (tn + fp) else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0  # PPV

    print(f"  混淆矩阵: TN={tn}  FP={fp}  FN={fn}  TP={tp}")
    print(f"  手算 灵敏度(召回) = TP/(TP+FN) = {sensitivity:.3f}")
    print(f"  手算 特异度       = TN/(TN+FP) = {specificity:.3f}")
    print(f"  手算 精确率(PPV)  = TP/(TP+FP) = {precision:.3f}")

    # 对照 sklearn 的报告：阳性类(1)的 recall 应等于我们手算的灵敏度
    report = classification_report(
        y_te, y_pred, output_dict=True, zero_division=0
    )
    sk_recall_pos = report["1"]["recall"]
    sk_precision_pos = report["1"]["precision"]
    print(f"  sklearn 阳性类 recall    = {sk_recall_pos:.3f}  （= 灵敏度 ✅）")
    print(f"  sklearn 阳性类 precision = {sk_precision_pos:.3f}  （= PPV ✅）")
    print("  💡 医学'特异度' = sklearn 里'阴性类(0)的 recall'，换个视角而已。\n")


# ============================================================
# 练习 2：画 Precision-Recall 曲线
# ============================================================
def ex2_pr_curve(y_te, y_proba) -> None:
    print("=" * 56)
    print("练习2：绘制 Precision-Recall 曲线")
    print("=" * 56)
    PrecisionRecallDisplay.from_predictions(y_te, y_proba)
    plt.title("Precision-Recall Curve (Exercise 2)")
    plt.tight_layout()
    out = OUT / "ex2_pr_curve.png"
    plt.savefig(out, dpi=120)
    plt.close()
    print(f"  已保存: {out}")
    print("  💡 类别越不平衡，PR 曲线比 ROC 更能暴露'阳性预测其实很差'的问题。\n")


# ============================================================
# 练习 3：cross_val_score 跑多个指标
# ============================================================
def ex3_cv_multi_metric(X, y) -> None:
    print("=" * 56)
    print("练习3：交叉验证跑多个指标（更稳的评估）")
    print("=" * 56)
    model = build_model()
    for scoring in ["roc_auc", "recall", "precision"]:
        scores = cross_val_score(model, X, y, cv=5, scoring=scoring)
        print(f"  {scoring:<10} 5折均值 = {scores.mean():.3f} ± {scores.std():.3f}")
    print("  💡 一次只报一个数字太脆弱；给出均值±标准差，审稿人才信服。\n")


# ============================================================
# 练习 4：不同阈值下的灵敏度 / 特异度权衡表
# ============================================================
def ex4_threshold_tradeoff(y_te, y_proba) -> None:
    print("=" * 56)
    print("练习4：调节阈值 —— 灵敏度 vs 特异度权衡表")
    print("=" * 56)
    print(f"  {'阈值':>6} {'灵敏度':>8} {'特异度':>8}   适用场景")
    y_te = np.asarray(y_te)
    for thr in [0.3, 0.4, 0.5, 0.6, 0.7]:
        y_hat = (y_proba >= thr).astype(int)
        cm = confusion_matrix(y_te, y_hat, labels=[0, 1])
        tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]
        sens = tp / (tp + fn) if (tp + fn) else 0.0
        spec = tn / (tn + fp) if (tn + fp) else 0.0
        if thr <= 0.3:
            note = "筛查：宁可错杀不可放过（高灵敏）"
        elif thr >= 0.7:
            note = "确诊：宁缺毋滥（高特异）"
        else:
            note = "平衡点附近"
        print(f"  {thr:>6.1f} {sens:>8.3f} {spec:>8.3f}   {note}")
    print("  💡 阈值下调 → 灵敏度升、特异度降（筛查）；上调 → 反之（确诊）。")
    print("     模型只有一个，临床用途不同，阈值就该不同。\n")


def main() -> None:
    (X_tr, X_te, y_tr, y_te), X, y = load_split()
    model = build_model()
    model.fit(X_tr, y_tr)
    y_pred = model.predict(X_te)
    y_proba = model.predict_proba(X_te)[:, 1]

    ex1_manual_metrics(y_te, y_pred)
    ex2_pr_curve(y_te, y_proba)
    ex3_cv_multi_metric(X, y)
    ex4_threshold_tradeoff(y_te, y_proba)


if __name__ == "__main__":
    main()
