"""第 12 课：机器学习分类 —— 用临床指标预测高血压。
运行： uv run python lessons/lesson12_ml_train/train.py
"""
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import joblib

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
FEATURES = ["age", "glucose", "bmi"]


def load():
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    df = df.dropna(subset=FEATURES)
    return df


def main() -> None:
    df = load()
    X, y = df[FEATURES], df["hypertension"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_tr, y_tr)
    print(f"训练集准确率: {model.score(X_tr, y_tr):.3f}")
    print(f"测试集准确率: {model.score(X_te, y_te):.3f}")

    out = Path(__file__).parent / "model.joblib"
    joblib.dump(model, out)
    print(f"模型已保存: {out}")


if __name__ == "__main__":
    main()
