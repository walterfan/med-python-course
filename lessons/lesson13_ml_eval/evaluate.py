"""第 13 课：模型评估与解释 —— ROC / 混淆矩阵 / 系数。
运行： uv run python lessons/lesson13_ml_eval/evaluate.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (RocCurveDisplay, confusion_matrix,
                             classification_report)

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
FEATURES = ["age", "glucose", "bmi"]
OUT = Path(__file__).parent


def main() -> None:
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    df = df.dropna(subset=FEATURES)
    X, y = df[FEATURES], df["hypertension"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_tr, y_tr)
    y_pred = model.predict(X_te)

    print("=== 分类报告 ===")
    print(classification_report(y_te, y_pred, digits=3, zero_division=0))
    print("\n⚠️ 教学看点：如果模型把所有人都预测为'高血压'，准确率看起来还行，")
    print("   但对'非高血压'那一类的召回率是 0 —— 这就是为什么不能只看准确率！")
    print("=== 混淆矩阵 ===")
    print(confusion_matrix(y_te, y_pred))

    RocCurveDisplay.from_estimator(model, X_te, y_te)
    plt.title("ROC Curve")
    plt.savefig(OUT / "roc.png", dpi=120)
    print(f"\nROC 曲线已保存: {OUT / 'roc.png'}")

    coefs = model.named_steps["logisticregression"].coef_[0]
    print("\n=== 特征系数（标准化后）===")
    for f, c in zip(FEATURES, coefs):
        print(f"  {f}: {c:+.3f}")


if __name__ == "__main__":
    main()
