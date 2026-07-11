"""第 13 课：模型评估与可解释性 —— 混淆矩阵 / 灵敏度特异度 / ROC / PR / 系数。

运行： uv run python lessons/lesson13_ml_eval/evaluate.py
产物： roc.png（ROC 曲线）、pr_curve.png（Precision-Recall 曲线）

教学主线：为什么"准确率会骗人"，以及医学生熟悉的灵敏度/特异度/PPV/NPV
如何直接对应到机器学习的混淆矩阵。
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无界面环境也能出图，必须在 import pyplot 之前

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    PrecisionRecallDisplay,
    RocCurveDisplay,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import cross_val_score, train_test_split  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
FEATURES = ["age", "glucose", "bmi"]
OUT = Path(__file__).parent


def diagnostic_metrics(cm) -> dict:
    """从 2x2 混淆矩阵手算诊断学四大指标。

    sklearn 的 confusion_matrix 布局（标签按 0,1 升序）：
        cm[0][0]=TN  cm[0][1]=FP
        cm[1][0]=FN  cm[1][1]=TP
    这里"阳性"= 患高血压(1)，正好对应诊断学 2x2 表。
    """
    tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]

    # 灵敏度（召回率）：真正患病的人里，被揪出来的比例  TP/(TP+FN)
    sensitivity = tp / (tp + fn) if (tp + fn) else 0.0
    # 特异度：真正没病的人里，被正确排除的比例  TN/(TN+FP)
    specificity = tn / (tn + fp) if (tn + fp) else 0.0
    # 阳性预测值（精确率）：预测为阳性的人里，真的有病的比例  TP/(TP+FP)
    ppv = tp / (tp + fp) if (tp + fp) else 0.0
    # 阴性预测值：预测为阴性的人里，真的没病的比例  TN/(TN+FN)
    npv = tn / (tn + fn) if (tn + fn) else 0.0

    return {
        "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "灵敏度(召回)": sensitivity,
        "特异度": specificity,
        "阳性预测值(PPV/精确率)": ppv,
        "阴性预测值(NPV)": npv,
    }


def main() -> None:
    # ---------- 1. 读数据、简单清洗 ----------
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    df = df.dropna(subset=FEATURES)
    X, y = df[FEATURES], df["hypertension"]

    # ---------- 2. 先看类别是否平衡（准确率会不会骗人的前提）----------
    pos_rate = y.mean()
    print("=== 数据概览 ===")
    print(f"样本数: {len(y)}    阳性(高血压)占比: {pos_rate:.1%}")
    print(f"如果闭着眼睛把所有人都判为'多数类'，准确率就能到 "
          f"{max(pos_rate, 1 - pos_rate):.1%} —— 却毫无临床价值。")

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    # ---------- 3. 训练逻辑回归 ----------
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_tr, y_tr)
    y_pred = model.predict(X_te)  # 默认 0.5 阈值
    y_proba = model.predict_proba(X_te)[:, 1]  # 预测为阳性的概率

    # ---------- 4. 分类报告 ----------
    print("\n=== 分类报告 ===")
    print(classification_report(y_te, y_pred, digits=3, zero_division=0))
    print("⚠️ 教学看点：不要只盯着 accuracy！类别不平衡时，一个'把所有人都判为")
    print("   多数类'的懒模型也能刷出高准确率，但它对少数类的召回率是 0 —— 毫无用处。")

    # ---------- 5. 混淆矩阵 + 手算诊断学指标 ----------
    cm = confusion_matrix(y_te, y_pred)
    print("\n=== 混淆矩阵（行=真实, 列=预测；顺序 0,1）===")
    print("            预测阴性  预测阳性")
    print(f"  真实阴性     {cm[0][0]:>4}     {cm[0][1]:>4}   (TN / FP)")
    print(f"  真实阳性     {cm[1][0]:>4}     {cm[1][1]:>4}   (FN / TP)")

    m = diagnostic_metrics(cm)
    print("\n=== 诊断学四大指标（从混淆矩阵手算，医学生的主场）===")
    print(f"  灵敏度 Sensitivity(召回)      = TP/(TP+FN) = {m['灵敏度(召回)']:.3f}")
    print(f"  特异度 Specificity            = TN/(TN+FP) = {m['特异度']:.3f}")
    print(f"  阳性预测值 PPV(精确率)        = TP/(TP+FP) = {m['阳性预测值(PPV/精确率)']:.3f}")
    print(f"  阴性预测值 NPV                = TN/(TN+FN) = {m['阴性预测值(NPV)']:.3f}")
    print("  💡 灵敏度/特异度是模型固有属性；PPV/NPV 会随患病率(阳性占比)变化。")

    # ---------- 6. AUC（区分能力，与阈值无关）----------
    auc = roc_auc_score(y_te, y_proba)
    print("\n=== AUC（ROC 曲线下面积）===")
    print(f"  测试集 AUC = {auc:.3f}")
    print("  含义：随机取一个阳性、一个阴性，模型给阳性打分更高的概率。")
    print("  0.5=瞎猜；0.7~0.8=还行；0.8~0.9=不错；>0.9=优秀（但要警惕数据泄漏）。")

    # ---------- 7. 交叉验证 AUC（更稳的评估）----------
    cv_auc = cross_val_score(model, X, y, cv=5, scoring="roc_auc")
    print("\n=== 5 折交叉验证 AUC（比单次划分更稳）===")
    print(f"  各折: {', '.join(f'{v:.3f}' for v in cv_auc)}")
    print(f"  平均: {cv_auc.mean():.3f}  ±  {cv_auc.std():.3f}")
    print("  单次 train/test 划分'手气'成分大；交叉验证给出均值±波动，更可信。")

    # ---------- 8. ROC 曲线 ----------
    RocCurveDisplay.from_predictions(y_te, y_proba)
    plt.plot([0, 1], [0, 1], "k--", alpha=0.4)  # 对角线=瞎猜基准
    plt.title(f"ROC Curve (AUC = {auc:.3f})")
    plt.tight_layout()
    plt.savefig(OUT / "roc.png", dpi=120)
    plt.close()
    print(f"\nROC 曲线已保存: {OUT / 'roc.png'}")

    # ---------- 9. PR 曲线（类别不平衡时更能看清问题）----------
    PrecisionRecallDisplay.from_predictions(y_te, y_proba)
    plt.title("Precision-Recall Curve")
    plt.tight_layout()
    plt.savefig(OUT / "pr_curve.png", dpi=120)
    plt.close()
    print(f"PR 曲线已保存: {OUT / 'pr_curve.png'}")

    # ---------- 10. 系数解释（可解释性）----------
    coefs = model.named_steps["logisticregression"].coef_[0]
    print("\n=== 特征系数（标准化后，可比较大小）===")
    for f, c in sorted(zip(FEATURES, coefs), key=lambda t: abs(t[1]), reverse=True):
        direction = "↑ 升高 → 更可能患病" if c > 0 else "↓ 升高 → 更不易患病"
        print(f"  {f:<8} 系数 {c:+.3f}   {direction}")
    print("  💡 因为已标准化，系数绝对值越大 = 该指标对预测的贡献越大（重要性）。")


if __name__ == "__main__":
    main()
