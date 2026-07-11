# ⚡ 速查表（Cheatsheet）

> "忘了语法就来查"的代码速查表。全中文注释，能跑、与本课程已装依赖一致。
>
> 用法：`Ctrl+F` 搜你要的操作（如"缺失""ROC""下载"），直接抄改。
>
> 相关：术语解释见 [`glossary.md`](glossary.md)；终端/Git 见 [`appendix.md`](appendix.md)。
>
> 铁律：本课所有脚本一律用 `uv run python ...` 跑，别直接 `python`（否则可能跑到系统解释器、少库报错）。

---

## 一、命令行（uv）

```bash
# —— 环境 ——
uv sync                       # 照 pyproject.toml + uv.lock 配齐环境（首次进项目必跑）
uv add rich                   # 加一味新库（自动更新 pyproject.toml 和 uv.lock）
uv remove rich                # 撤掉一个库
uv --version                  # 验证 uv 装好了
uv python install 3.11        # 让 uv 自动装指定版本 Python

# —— 跑普通脚本（第 01–06、08–12、14 集）——
uv run python lessons/lesson01_setup/hello.py
uv run python lessons/lesson02_syntax/bmi.py
uv run python lessons/lesson02_syntax/bmi_pro.py --interactive   # 逐个输入患者
uv run python lessons/lesson03_files/read_patients.py
uv run python lessons/lesson04_pandas_clean/clean.py             # 产出 patients_clean.csv
uv run python lessons/lesson05_pandas_stats/stats.py             # 产出 summary_stats.csv
uv run python lessons/lesson06_viz/plots.py                      # 产出 5 张 png
uv run python lessons/lesson08_pubmed/search.py "diabetes"       # 检索文献
uv run python lessons/lesson08_pubmed/search.py "diabetes machine learning" 20 5  # 20 篇、近 5 年
uv run python lessons/lesson09_pdf/extract.py                    # 下载 OA PDF + 抽正文（联网）
uv run python lessons/lesson10_llm/translate_summarize.py        # 调 LLM（无 Key 也能跑，降级）
uv run python lessons/lesson11_rag/mini_rag.py                   # RAG 检索（无 Key 也能跑）
uv run python lessons/lesson12_ml_train/train.py                 # 训模型，产出 model.joblib
uv run python lessons/lesson13_ml_eval/evaluate.py               # 评估，产出 roc.png / pr_curve.png
uv run python lessons/lesson14_capstone/research_assistant.py "AI radiology"  # 大结局：端到端助手

# —— 跑 Streamlit 网页（第 07 集，注意：不是 python！）——
uv run streamlit run lessons/lesson07_streamlit/dashboard.py
uv run streamlit run site/Home.py                                # 课程网站
# 停止：回到该终端按 Ctrl + C

# —— 测试与代码质量（第 14 集）——
uv run pytest lessons/lesson14_capstone/tests -q                 # 跑单元测试（全 mock，无需网络/Key）
uv run pytest -q                                                 # 跑全部测试
uv run ruff check .                                              # 代码检查（lint）
uv run ruff format .                                             # 代码格式化（行长 100）
```

---

## 二、Python 基础语法

```python
# —— 变量与类型 ——
weight: float = 70.0          # 类型注解（给人/编辑器看，不强制）
name = "张伟"                  # 字符串 str
age = 45                      # 整数 int
is_smoker = True              # 布尔 bool（只有 True / False）

# —— 函数：参数、返回值、docstring ——
def calc_bmi(weight_kg: float, height_m: float) -> float:
    """计算 BMI = 体重(kg) / 身高(m)^2"""     # 文档字符串，写清函数干嘛
    return weight_kg / (height_m ** 2)         # ** 是乘方，return 交出结果

bmi = calc_bmi(70, 1.75)                       # 调用

# —— 条件判断：从最严重往下排 ——
def bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "偏瘦"
    elif bmi < 24:          # elif = else if，否则再看下一个条件
        return "正常"
    elif bmi < 28:
        return "超重"
    else:                   # 以上都不满足
        return "肥胖"

# —— 循环 ——
for r in rows:                      # 遍历序列
    print(r)
while True:                         # 直到 break
    x = input("输入 q 退出：")
    if x == "q":
        break

# —— 推导式（一行筛选/变换）——
ht = [r for r in rows if r["hypertension"] == "1"]   # 注意 CSV 值是字符串 "1"
ids = [r["patient_id"] for r in rows]                # 边挑边变换

# —— 异常处理 ——
try:
    age = int(x)                    # 可能出错的代码
except ValueError:                  # 具体异常写前面
    print("不是数字")
except Exception as e:              # 兜底写最后
    print(f"出错：{e}")

# —— f-string 常用格式 ——
f"BMI = {bmi:.1f}"                  # 保留 1 位小数 -> 22.9
f"占比 {ratio:.1%}"                 # 百分比 1 位 -> 73.0%
f"AUC = {auc:.3f}"                  # 保留 3 位小数
f"人数 {n:,}"                        # 千分位 -> 1,024
f"{name:>10}"                       # 右对齐宽 10
```

---

## 三、文件与路径（Path）

```python
from pathlib import Path

# —— 本课程定位 data 的标准相对路径模式（务必用这个，别硬编码绝对路径）——
# parents[2] = 从本脚本往上数两层，到项目根
DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"

# —— 存到脚本同目录 ——
OUT = Path(__file__).resolve().parent / "summary.txt"
OUT = Path(__file__).parent / "model.joblib"        # 等价简写

# —— 读写文本（中文务必带 encoding）——
text = DATA.read_text(encoding="utf-8")             # 一步读
OUT.write_text("内容\n", encoding="utf-8")           # 一步写（覆盖）

# —— 读写二进制（PDF、图片）——
data = some_path.read_bytes()
some_path.write_bytes(data)

# —— 传统 open（读 CSV 用）——
with open(DATA, encoding="utf-8") as f:             # 中文必写 encoding
    ...
with open(dest, "wb") as f:                         # "wb" = 写二进制（PDF/图片）
    ...

# —— 目录操作 ——
(OUT.parent / "pages").mkdir(exist_ok=True)         # 建子目录，已存在不报错
```

---

## 四、pandas 常用操作

```python
import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"

# —— 读 / 写 CSV ——
df = pd.read_csv(DATA)
df.to_csv(out, index=False, encoding="utf-8-sig")   # index=False 不要行号；-sig 让 Excel 中文不乱码

# —— 初探四件套 ——
df.shape          # (200, 9) 行数列数
df.head()         # 前 5 行
df.info()         # 列名、非空数量、类型（看缺失）
df.describe()     # 数值列统计摘要（看 min/max 抓异常）
df.dtypes         # 每列类型
df.columns        # 列名

# —— 选列 / 选行 ——
df["age"]                     # 选一列（Series）
df[["age", "bmi"]]            # 选多列（双层方括号）
df.loc[df["age"] > 60, "sbp"] # 按条件选行 + 列（.loc 精准定位/赋值）
df.iloc[0:5, 0:3]             # 按位置选（前 5 行前 3 列）
df[df["department"].isin(["心内科", "呼吸科"])]     # 值在列表里
df[df["age"].between(50, 70)]                       # 区间

# —— 缺失值 ——
df.isna().sum()                                     # 每列缺几个
df["glucose"] = pd.to_numeric(df["glucose"], errors="coerce")  # 转数字，坏值→NaN
df.loc[df["age"] < 0, "age"] = pd.NA                # 异常值→缺失（用 .loc！）
med = df["glucose"].median()                        # 中位数（抗极端值，医学首选）
df["glucose"] = df["glucose"].fillna(med)           # 填充（记得赋值回去）
df["sex"] = df["sex"].replace("", pd.NA).fillna("未知")   # 分类列填"未知"
df = df.dropna(subset=["age", "bmi"])               # 删含缺失的行（建模前常用）
df = df.drop_duplicates()                           # 删重复行

# —— groupby / agg（分组统计）——
df.groupby("department")[["sbp", "dbp"]].mean().round(1)   # 各科平均血压
df.groupby("department")["hypertension"].mean()            # 0/1 列 mean = 患病率
df.groupby("department")["sbp"].agg(                       # 一次多个指标
    均值="mean", 中位数="median", 标准差="std", 人数="count"
).round(1)
df.groupby("department").agg(                              # 命名聚合：不同列不同方法
    人数=("patient_id", "count"),
    平均年龄=("age", "mean"),
    高血压患病率=("hypertension", "mean"),
).round(2)

# —— pivot_table / crosstab（透视）——
pd.pivot_table(df, index="age_group", columns="sex",
               values="glucose", aggfunc="mean", observed=True).round(2)
pd.crosstab(df["department"], df["hypertension"])          # 列联表（计数）

# —— cut（分箱）——
df["age_group"] = pd.cut(df["age"], bins=[0, 40, 60, 200],
                         labels=["青年", "中年", "老年"])   # labels 数 = bins 数 - 1

# —— 排序 ——
df.sort_values("age", ascending=False)                     # 降序
prevalence.sort_values(ascending=False)                    # 患病率从高到低
```

---

## 五、画图（matplotlib + seaborn）

```python
import matplotlib
matplotlib.use("Agg")            # 无界面后端，必须在 import pyplot 之前！  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import seaborn as sns            # noqa: E402

# —— 中文字体（要出中文标签时；本课主脚本多用英文标签绕开此坑）——
plt.rcParams["font.sans-serif"] = ["PingFang SC"]  # macOS；Win 用 ["SimHei"]；Linux ["WenQuanYi Micro Hei"]
plt.rcParams["axes.unicode_minus"] = False          # 负号也别变方块

# —— 直方图：看单变量分布 ——
plt.figure(figsize=(6, 4))
sns.histplot(df["age"], bins=20, kde=True)
plt.title("Age Distribution"); plt.xlabel("Age (years)"); plt.ylabel("Count")
plt.tight_layout(); plt.savefig("age.png", dpi=150); plt.close()   # 存完必 close！

# —— 箱线图：看分组分布 ——
plt.figure(figsize=(7, 4))
sns.boxplot(data=df, x="department", y="sbp",
            hue="department", palette="Set2", legend=False)   # hue+legend=False 兼容新版
plt.xticks(rotation=20); plt.tight_layout(); plt.savefig("box.png"); plt.close()

# —— 散点 + 回归线：看两变量关系 ——
sub = df.dropna(subset=["bmi", "glucose"])                 # regplot 不吃 NaN
sns.regplot(data=sub, x="bmi", y="glucose",
            scatter_kws={"alpha": 0.5, "s": 20}, line_kws={"color": "red"})

# —— 相关性热图 ——
corr = df[["age", "sbp", "dbp", "glucose", "bmi"]].corr()
sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1)

# —— 保存出片 ——
plt.savefig("fig.png", dpi=300)                    # 位图，投稿常要 ≥300 dpi
plt.savefig("fig.pdf")                             # 矢量图，放多大都不糊
plt.savefig("fig.png", dpi=300, transparent=True)  # 透明底
```

---

## 六、调 LLM（OpenAI SDK）

```python
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()   # 读项目根的 .env，把 OPENAI_* 灌进环境变量

# —— 从 .env 读 Key / 地址 / 模型（绝不硬编码 Key！）——
api_key = os.getenv("OPENAI_API_KEY", "").strip()      # .strip() 去复制粘贴带的空格
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# —— 建 client：base_url 换地址即可切换 OpenAI / 国产 / 自建 ——
client = OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL") or None)

# —— messages：system 定角色，user 提请求 ——
messages = [
    {"role": "system", "content": "你是一名严谨的医学翻译，只输出通顺准确的中文。"},
    {"role": "user", "content": "把下面这段英文摘要翻译成中文：\n" + ABSTRACT},
]

# —— 发起调用 ——
resp = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    temperature=0.0,          # 0=确定（翻译/提取/总结）；1=发散（起标题/头脑风暴）
)
answer = resp.choices[0].message.content   # 回答藏在这里

# —— 无 Key 优雅降级（本课铁律：绝不崩溃）——
PLACEHOLDER = {"", "sk-demo", "sk-你的key", "your-api-key"}
if api_key in PLACEHOLDER:
    print("未检测到有效 API Key，跳过调用。cp .env.example .env 后填入即可。")
```

> ⚠️ **数据红线**：姓名、住院号等任何能对上具体人的 PII，**绝不能发给在线 LLM**。只发公开文献摘要，或改用院内自建模型（`base_url` 指向内网）。

---

## 七、sklearn（训练 + 评估）

```python
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# —— 准备 X / y ——
X, y = df[["age", "glucose", "bmi"]], df["hypertension"]   # 特征表 / 标签列

# —— 划分训练 / 测试集 ——
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y      # 固定种子可复现；stratify 保持类别比例
)

# —— Pipeline：标准化 + 模型串一起（自动防数据泄漏）——
model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000, random_state=42),
)
model.fit(X_tr, y_tr)

# —— 预测 / 打分 ——
y_pred = model.predict(X_te)                 # 0/1 预测（默认阈值 0.5）
y_proba = model.predict_proba(X_te)[:, 1]    # 阳性概率（算 AUC/画 ROC 要用它，别用 0/1！）
model.score(X_te, y_te)                      # 准确率（类别不平衡时会骗人）

# —— 交叉验证（更稳）——
scores = cross_val_score(model, X, y, cv=5, scoring="roc_auc")   # 也可 "accuracy"/"recall"/"precision"
print(f"平均 AUC = {scores.mean():.3f} ± {scores.std():.3f}")

# —— 保存 / 加载模型 ——
joblib.dump(model, "model.joblib")           # 存整条 Pipeline（别提交 git）
model = joblib.load("model.joblib")

# —— 评估：分类报告 + 混淆矩阵 ——
from sklearn.metrics import classification_report, confusion_matrix
print(classification_report(y_te, y_pred, digits=3))
cm = confusion_matrix(y_te, y_pred, labels=[0, 1])    # 行=真实、列=预测
tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]

# —— 诊断学四大指标（从混淆矩阵手算）——
sensitivity = tp / (tp + fn) if (tp + fn) else 0.0    # 灵敏度=召回率
specificity = tn / (tn + fp) if (tn + fp) else 0.0    # 特异度
ppv = tp / (tp + fp) if (tp + fp) else 0.0            # 阳性预测值=精确率
npv = tn / (tn + fn) if (tn + fn) else 0.0            # 阴性预测值

# —— AUC + ROC / PR 曲线 ——
from sklearn.metrics import roc_auc_score, RocCurveDisplay, PrecisionRecallDisplay
auc = roc_auc_score(y_te, y_proba)                    # 传概率，不是 0/1
RocCurveDisplay.from_predictions(y_te, y_proba); plt.savefig("roc.png"); plt.close()
PrecisionRecallDisplay.from_predictions(y_te, y_proba); plt.savefig("pr.png"); plt.close()

# —— 看逻辑回归系数（须标准化后才可比大小）——
coefs = model.named_steps["logisticregression"].coef_[0]
for f, c in zip(["age", "glucose", "bmi"], coefs):
    print(f"{f}: {c:+.3f}")    # 正=正相关升高患病概率，绝对值大=更重要
```

---

## 八、TF-IDF 检索（RAG 第一步，第 11 集）

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CN_TOKEN = r"[\u4e00-\u9fff]|[a-zA-Z0-9]+"    # 中文单字分词（默认按空格切词对中文无效！）

def retrieve(query, chunks, k=3):
    vec = TfidfVectorizer(token_pattern=CN_TOKEN)
    matrix = vec.fit_transform(chunks + [query])   # 资料 + 问题一起 fit（共享词表才能比）
    sims = cosine_similarity(matrix[-1], matrix[:-1]).ravel()   # 问题 vs 各段相似度
    top = sims.argsort()[::-1][:k]                 # 取相似度最高的 k 段
    return [(chunks[i], float(sims[i])) for i in top]
```

---

## 九、网络请求 / 下载（requests，第 08–09 集）

```python
import requests, time

# —— GET 请求（PubMed 检索）——
r = requests.get(
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
    params={"db": "pubmed", "term": "diabetes", "retmode": "json"},   # 交给 requests 自动编码
    timeout=20,                                                       # 必加 timeout！
)
r.raise_for_status()          # 非 2xx 抛异常（429=太频繁，需 sleep）
data = r.json()               # 解析 JSON
time.sleep(0.4)               # NCBI 礼仪：请求间歇一下，别被限流

# —— 流式下载大文件（PDF）——
with requests.get(url, stream=True, timeout=(10, 60)) as resp:   # (连接超时, 读取超时)
    resp.raise_for_status()
    with open(dest, "wb") as f:                                  # "wb" 二进制写
        for chunk in resp.iter_content(chunk_size=8192):         # 一块块下，省内存
            if chunk:
                f.write(chunk)

# —— 读 PDF（装 pymupdf，import 写 fitz！）——
import fitz
doc = fitz.open(pdf_path)
try:
    text = "".join(doc[i].get_text() for i in range(doc.page_count))
finally:
    doc.close()               # 用完一定关
```

---

## 十、排错口诀

**读报错的顺序（红字里藏着答案）**：
1. **先看最后一行**——异常类型 + 消息（如 `KeyError: 'age'`），90% 的答案在这。
2. **再看倒数第二段**——出错的**文件名 + 行号**，直接跳过去看那行。
3. **从下往上读 traceback**——最下面是"直接现场"，往上是"谁调用了它"。
4. **看不懂就整段复制**（报错 + 相关代码）发给 AI 搭子，别只截半句。

**常见报错速查（一句话怎么办）**：

| 报错 | 一句话怎么办 |
|---|---|
| `ModuleNotFoundError: No module named 'xxx'` | 先 `uv sync`，之后一律用 `uv run python ...`（别直接 python）；缺的库 `uv add xxx` |
| `ModuleNotFoundError: No module named 'fitz'` | 装的是 `pymupdf`、import 写 `fitz`——这是对的，先 `uv add pymupdf` |
| `KeyError: 'age'` | 取了不存在/拼错的键；核对列名，字典改用 `d.get("age", 默认值)` |
| `IndentationError` | 缩进不一致（混用 Tab/空格）；函数体统一 4 个空格 |
| `FileNotFoundError` | 路径写错或没用相对路径；用 `Path(__file__).resolve().parents[2] / "data" / ...` |
| `TypeError: '>=' not supported between 'str' and 'int'` | CSV 值都是字符串，比大小前先 `int()` / `float()` |
| `ValueError: could not convert string to float: ''` | 对空值直接转数字；先判非空，或 `pd.to_numeric(..., errors="coerce")` |
| `UnicodeDecodeError` / 中文乱码 | 读写加 `encoding="utf-8"`；给 Excel 看的 CSV 用 `utf-8-sig` |
| `SettingWithCopyWarning`（pandas） | 别用 `df[cond]["col"]=x`，改 `df.loc[cond, "col"]=x` |
| `SyntaxError: invalid syntax`（指向冒号处） | `if`/`def`/`for` 行末忘了 `:`，下一行记得缩进 |
| `429 Too Many Requests` | 请求太频繁被限流；请求间加 `time.sleep()`，配 NCBI API Key |
| `AuthenticationError` / 401（LLM） | Key 无效/是占位符/带空格；检查 `.env` 里 `OPENAI_API_KEY`，`.strip()` 去空格 |
| Streamlit 满屏 `missing ScriptRunContext` | 用错命令了；Streamlit 必须 `uv run streamlit run ...`，不能 `python` |
| 图里中文全是方块 `□□□` | matplotlib 默认字体无中文；设 `plt.rcParams["font.sans-serif"]` + `axes.unicode_minus=False` |
| 准确率高得离谱（>0.99） | 十有八九是**数据泄漏**；逐个查特征是否混进了答案/未来信息 |

> 🩺 **终极口诀**：报错不是敌人，是**已经把答案写给你的朋友**——先读最后一行，再看行号，读不懂再问 AI。90% 的问题，红字里都说清楚了。
