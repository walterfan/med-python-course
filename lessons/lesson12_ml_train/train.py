"""第 12 课：机器学习分类 —— 用临床指标预测高血压。

运行： uv run python lessons/lesson12_ml_train/train.py

本脚本演示监督学习最基础的一条流水线：
    特征 X -> 训练/测试划分 -> 标准化 + 逻辑回归（Pipeline）-> 评估 -> 保存模型

⚠️ 方法学提醒：本例标签 hypertension 由血压阈值直接生成，而特征里**故意不含**
   sbp/dbp。这是为了演示"标签泄漏"的概念（详见讲义），本身**不是**真实预测任务。
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"

# 特征选择：故意**不用** sbp / dbp。
# 因为标签 hypertension 就是拿收缩压/舒张压卡阈值算出来的，
# 若把 sbp/dbp 当特征喂进去，模型等于"抄答案"——这就是典型的**标签泄漏**。
# 这里只用 age / glucose / bmi 这些"和血压相关但不等于血压"的指标，才有学习的意义。
FEATURES = ["age", "glucose", "bmi"]
LABEL = "hypertension"
RANDOM_STATE = 42  # 固定随机种子：保证每次划分、每次训练结果都可复现


def load() -> pd.DataFrame:
    """读取原始数据并做最小清洗，返回可直接建模的 DataFrame。"""
    df = pd.read_csv(DATA)
    df = df[df["age"] > 0].copy()  # 去掉年龄异常（-1 等录入错误）
    df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")  # 坏值转 NaN
    df = df.dropna(subset=FEATURES)  # 模型不能吃 NaN，含缺失的行先剔除
    return df


def describe_data(df: pd.DataFrame) -> None:
    """打印数据准备过程：样本量、特征、正负类比例（是否不平衡）。"""
    print("=" * 48)
    print("【第 1 步】数据准备")
    print(f"  可用样本量：{len(df)} 行")
    print(f"  使用特征（{len(FEATURES)} 个）：{FEATURES}")
    print(f"  标签列：{LABEL}（1=高血压，0=非高血压）")

    counts = df[LABEL].value_counts().sort_index()
    n_neg = int(counts.get(0, 0))
    n_pos = int(counts.get(1, 0))
    pos_ratio = n_pos / len(df) * 100
    print(f"  类别分布：0（非高血压）={n_neg} 例，1（高血压）={n_pos} 例")
    print(f"  正类占比：{pos_ratio:.1f}%")
    if pos_ratio >= 65 or pos_ratio <= 35:
        # 提示类别不平衡：多数类占比过高时，"无脑猜多数类"就能拿到虚高准确率
        major_ratio = max(pos_ratio, 100 - pos_ratio)
        print(
            f"  ⚠️ 类别不平衡：只要全猜多数类，准确率就能到 {major_ratio:.1f}%。"
        )
        print("     所以光看准确率会骗人，真实科研要看 AUC / 敏感度 / 特异度。")


def main() -> None:
    df = load()
    describe_data(df)

    X, y = df[FEATURES], df[LABEL]

    # 训练/测试划分：类比"考前复习 vs 考试"——
    # 训练集用来复习（拟合模型），测试集是从没见过的考卷（评估泛化）。
    # 留出测试集，才能知道模型是真会了，还是只是背下了训练集。
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=RANDOM_STATE, stratify=y
    )
    print("=" * 48)
    print("【第 2 步】训练 / 测试划分")
    print(f"  训练集：{len(X_tr)} 行（复习用）")
    print(f"  测试集：{len(X_te)} 行（考试用，训练时绝不能看）")

    # Pipeline：把"标准化 + 逻辑回归"串成一条龙。
    # 关键好处——StandardScaler 只在 fit 时用训练集算均值/方差，
    # 绝不会偷看测试集，从根源上防止**数据泄漏**。
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
    )
    model.fit(X_tr, y_tr)

    print("=" * 48)
    print("【第 3 步】评估：训练集 vs 测试集准确率")
    train_acc = model.score(X_tr, y_tr)
    test_acc = model.score(X_te, y_te)
    print(f"  训练集准确率：{train_acc:.3f}")
    print(f"  测试集准确率：{test_acc:.3f}")
    # 训练集明显高于测试集 = 过拟合（把训练集"背"下来了，换考卷就露馅）
    gap = train_acc - test_acc
    if gap > 0.1:
        print(f"  ⚠️ 训练比测试高 {gap:.3f}，有过拟合迹象（模型太贴合训练集）。")
    else:
        print(f"  训练与测试差距 {gap:.3f}，泛化尚可（没有明显过拟合）。")

    # 交叉验证：单次划分可能"运气好/运气坏"，5 折交叉验证给出更稳的估计。
    print("=" * 48)
    print("【第 4 步】5 折交叉验证（更稳的估计）")
    scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
    print(f"  各折准确率：{[round(float(s), 3) for s in scores]}")
    print(f"  平均准确率：{scores.mean():.3f}（±{scores.std():.3f}）")

    # 保存模型：joblib 把整条 Pipeline（含标准化参数）打包存盘，
    # 下次直接 load 就能预测，无需重新训练。
    out = Path(__file__).parent / "model.joblib"
    joblib.dump(model, out)
    print("=" * 48)
    print(f"【第 5 步】模型已保存：{out}")
    print("  （model.joblib 已在 .gitignore 中，不会被提交）")


if __name__ == "__main__":
    main()
