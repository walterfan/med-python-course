"""第 12 课 课后练习 · 参考答案。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson12_ml_train/exercises_solution.py

本文件**不保存** model.joblib（也不覆盖 train.py 的产物），只在终端打印结果。
每道练习封装成一个函数，互不干扰。
"""

from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"
LABEL = "hypertension"
RANDOM_STATE = 42


def load_clean() -> pd.DataFrame:
    """读取原始数据并做最小清洗，返回可建模的 DataFrame。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")
    return df


# ---------------------------------------------------------------------------
# 练习 1：加入更多特征（sbp/dbp 除外，想想为什么不能直接用）
# ---------------------------------------------------------------------------
def exercise1_more_features() -> None:
    """在 age/glucose/bmi 基础上再加 sex（编码为 0/1），比较准确率。

    注意：**仍然不用 sbp/dbp**——它们是标签的来源，用了就是作弊（见练习 4）。
    """
    print("=== 练习1：加入更多特征（不含 sbp/dbp）===")
    df = load_clean()

    # sex 是文本，模型只吃数字，先做最简单的 0/1 编码
    df["sex_code"] = (df["sex"] == "男").astype(int)

    base = ["age", "glucose", "bmi"]
    more = ["age", "glucose", "bmi", "sex_code"]

    for name, feats in [("仅 age/glucose/bmi", base), ("再加 sex", more)]:
        sub = df.dropna(subset=feats)
        X, y = sub[feats], sub[LABEL]
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
        )
        scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
        print(f"  {name}：5 折平均准确率 = {scores.mean():.3f}")
    print("  结论：加了 sex 准确率几乎没变——说明这些特征本就和血压关系不强，")
    print("        这正符合'标签根本没用这些特征生成'的事实（详见练习 4）。")


# ---------------------------------------------------------------------------
# 练习 2：换成随机森林 RandomForestClassifier，比准确率
# ---------------------------------------------------------------------------
def exercise2_random_forest() -> None:
    """用同样特征，对比逻辑回归和随机森林的表现。"""
    print("\n=== 练习2：逻辑回归 vs 随机森林 ===")
    df = load_clean()
    feats = ["age", "glucose", "bmi"]
    sub = df.dropna(subset=feats)
    X, y = sub[feats], sub[LABEL]

    # 逻辑回归需要标准化；随机森林是树模型，对量纲不敏感，可不标准化
    logreg = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
    )
    forest = RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE)

    for name, model in [("逻辑回归", logreg), ("随机森林", forest)]:
        scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
        print(f"  {name}：5 折平均准确率 = {scores.mean():.3f}（±{scores.std():.3f}）")
    print("  结论：本例两者差不多——特征信息量有限时，换更复杂的模型也救不回来。")
    print("        '换个高级模型'常常不如'找到更好的特征'。")


# ---------------------------------------------------------------------------
# 练习 3：处理类别不平衡 class_weight
# ---------------------------------------------------------------------------
def exercise3_class_imbalance() -> None:
    """正类占比约 73%，演示 class_weight='balanced' 对少数类的影响。"""
    print("\n=== 练习3：处理类别不平衡（class_weight）===")
    df = load_clean()
    feats = ["age", "glucose", "bmi"]
    sub = df.dropna(subset=feats)
    X, y = sub[feats], sub[LABEL]

    # 先看基线：无脑全猜多数类能到多少准确率
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=RANDOM_STATE, stratify=y
    )
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit(X_tr, y_tr)
    print(f"  基线（全猜多数类）测试准确率 = {dummy.score(X_te, y_te):.3f}")

    for name, weight in [("默认（不加权）", None), ("balanced 加权", "balanced")]:
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(
                max_iter=1000, random_state=RANDOM_STATE, class_weight=weight
            ),
        )
        model.fit(X_tr, y_tr)
        acc = model.score(X_te, y_te)
        # 单独看少数类（0=非高血压）被识别出多少：召回率
        pred = model.predict(X_te)
        minority = y_te == 0
        recall_0 = (pred[minority] == 0).mean() if minority.sum() else 0.0
        print(f"  {name}：准确率 = {acc:.3f}，少数类(0)召回率 = {recall_0:.3f}")
    print("  结论：balanced 会牺牲一点整体准确率，去换少数类召回率的提升——")
    print("        医学里'漏诊'代价高时，宁可要更高的少数类召回率。")


# ---------------------------------------------------------------------------
# 练习 4：标签定义问题——直接用血压特征会"作弊"到近 100%
# ---------------------------------------------------------------------------
def exercise4_label_leakage() -> None:
    """用代码证明：把 sbp/dbp 当特征，准确率会飙到接近 100%（因为标签就是它算的）。

    这就是**标签泄漏 / 数据泄漏**：特征里混进了"答案本身"，
    模型在测试集上也表现惊艳，但换到真实场景毫无意义。
    """
    print("\n=== 练习4：标签泄漏演示（直接用血压特征会作弊）===")
    df = load_clean()

    combos = [
        ("正常特征 age/glucose/bmi", ["age", "glucose", "bmi"]),
        ("偷偷加入 sbp/dbp", ["age", "glucose", "bmi", "sbp", "dbp"]),
    ]
    # 用随机森林：它能拟合"sbp>=140 或 dbp>=90"这种非线性的 OR 规则，
    # 从而更直白地暴露泄漏——把答案喂进去，准确率就飙到接近 1.0。
    for name, feats in combos:
        sub = df.dropna(subset=feats)
        X, y = sub[feats], sub[LABEL]
        model = RandomForestClassifier(
            n_estimators=200, random_state=RANDOM_STATE
        )
        scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
        print(f"  {name}：5 折平均准确率 = {scores.mean():.3f}")
    print("  结论：一旦把 sbp/dbp 放进特征，准确率逼近 1.0——")
    print("        因为 hypertension 本就是拿血压卡阈值（sbp≥140 或 dbp≥90）算出来的，")
    print("        模型只是在'抄答案'。这种'好到不真实'的结果，")
    print("        往往是数据泄漏的红灯，而不是模型有多厉害。")


if __name__ == "__main__":
    exercise1_more_features()
    exercise2_random_forest()
    exercise3_class_imbalance()
    exercise4_label_leakage()
