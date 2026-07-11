# 第 03 集《200 个患者，我数到崩溃》

> 🎯 **本集痛点**：Excel 里手动数"心内科有几个人""高血压占多少"，数着数着就串行、数着数着就被叫走，回来忘了数到哪。
> 🏆 **通关奖励**：一份脚本，把一张 200 行的患者表"读进来"，几行代码算出各科人数、男女比例、平均年龄、高血压占比，并自动写成一份汇总文件。
> ⏱️ **预计用时**：90–120 分钟（读 40 min + 动手 60 min）
> 🧰 **前置**：会写函数、会跑 `uv run`（第 02 集）。本集**故意不用 pandas**——先用标准库把底层数据结构摸熟，pandas 从第 04 集才登场。

---

## 剧情

小雨接到一个"简单"任务：统计科室里 200 个患者，心内科几个、内分泌几个、男女各多少、平均年龄多大、多少人有高血压。

她打开 Excel，用手指点着屏幕一个个数："心内科……1、2、3……"数到 137，被主任叫去看片子；回来盯着满屏数字，**完全忘了刚才数到哪**。重来。数到 89，微信弹窗，又断了。

代码搭子看不下去了：**"你这不是在做统计，你是在做记忆力训练。把表给我，我读一遍，什么都数清楚，还从不走神。"**

这一集，我们学会 Python 怎么把一张表"读进脑子"（数据结构），怎么"数数"（Counter），怎么"挑人"（列表推导式），怎么"排队"（sorted），最后把结论"写下来"（写文件）。**核心心法：先把现实世界的东西，映射成 Python 的四种收纳盒。**

---

## 你要学的（本集知识地图）

| 概念 | 一句话理解 | 医学类比 |
|---|---|---|
| **列表 list** `[]` | 有顺序、可重复、能改的一排东西 | 按挂号顺序排队的患者队列 |
| **字典 dict** `{}` | 用"键"查"值"，像查字典 | 一份病历：`{"姓名":..., "年龄":...}` |
| **元组 tuple** `()` | 定死了不能改的一小组值 | 一次血压读数 `(120, 80)`，收缩/舒张成对且固定 |
| **集合 set** `{}` | 无序、自动去重的一堆 | "得过高血压的患者 ID"名单，不关心顺序也不会重复 |
| **`csv.DictReader`** | 把 CSV 每行读成字典 | 把体检表的每一行，变成一份结构化病历 |
| **`collections.Counter`** | 自动计数的字典 | "各科室来了几个人"的正字计数板 |
| **列表推导式** | 一行筛选/变换出新列表 | "把所有高血压患者挑出来" |
| **`sorted` + `lambda`** | 按你指定的规则排序 | 按年龄给患者排队 |
| **写文件** | 把结果落盘成 txt | 把统计结论打印成一张交班报告 |

---

## 一、数据结构四件套：先想清楚"用什么盒子装"

编程处理数据的第一步，永远是：**这堆东西，该用哪种收纳盒？** 选对了，后面的代码顺理成章；选错了，处处别扭。

### 1. 列表 list —— 有顺序的一排

```python
patients = ["P0001", "P0002", "P0003"]   # 中括号，元素有先后顺序
patients.append("P0004")                 # 末尾加一个
print(patients[0])                        # 用"下标"取第 1 个（从 0 开始数！）-> P0001
print(len(patients))                      # 有几个 -> 4
```

- **有顺序**：`patients[0]` 是第一个，`patients[-1]` 是最后一个。
- **可重复**：同一个值可以出现多次。
- **可修改**：能 `append`（加）、能改、能删。
- **医学类比**：挂号排队的患者队列——有先后，同名的可以有俩，队伍随时能加人。

### 2. 字典 dict —— 用"键"查"值"

```python
patient = {                 # 大括号，键: 值 一对一对写
    "patient_id": "P0001",
    "age": 32,
    "department": "神经内科",
}
print(patient["age"])         # 用"键"取"值" -> 32
patient["sbp"] = 130          # 加一个新字段
print("age" in patient)       # 判断有没有这个键 -> True
```

- **靠键取值**，不靠位置。`patient["age"]` 比"第 2 列"直观多了。
- **一份病历就是一个字典**：字段名（键）→ 内容（值）。这是本集最重要的结构——`csv.DictReader` 读出来的每一行，就是这样一个字典。

> ⚠️ 用 `patient["体重"]` 取一个**不存在的键**会直接 `KeyError` 崩溃。想安全一点用 `patient.get("体重", 0)`——取不到就返回默认值 0，不报错。

### 3. 元组 tuple —— 定死不能改的一组

```python
bp = (120, 80)               # 小括号，一次血压：收缩压、舒张压
print(bp[0], bp[1])          # 120 80
# bp[0] = 130                # ❌ 报错！元组一旦创建就不能改
sbp, dbp = bp                # "解包"：一次把两个值拆给两个变量
```

- **不可变**：适合装"逻辑上就该绑在一起、且不该被改"的东西，比如一对经纬度、一次成对的血压读数。
- **医学类比**：一次血压读数 `(收缩压, 舒张压)`——两个数是一体的，不该拆开也不该偷偷改掉。
- 本集我们会用元组存 `(patient_id, age)` 这样的小组合。

### 4. 集合 set —— 自动去重、无序

```python
ht_ids = {"P0003", "P0006", "P0003"}     # 大括号但没有"键:值"
print(ht_ids)                             # {'P0003', 'P0006'}——重复的自动没了
print("P0006" in ht_ids)                  # 判断在不在，非常快 -> True

a = {"P0001", "P0002", "P0003"}
b = {"P0002", "P0003", "P0004"}
print(a & b)   # 交集：两边都有 -> {'P0002', 'P0003'}
print(a | b)   # 并集：两边合起来
print(a - b)   # 差集：a 有 b 没有 -> {'P0001'}
```

- **自动去重**、**无顺序**、**判断"在不在"极快**。
- **医学类比**："得过高血压的患者名单"——不关心顺序，同一个人不会记两次；想知道"既高血压又高血糖的人"，就是两个名单取**交集**（第 4 题会用到）。

> 💡 一句话选盒子：**要顺序/能重复 → list；要按名字查 → dict；一组定死的值 → tuple；去重 + 集合运算 → set。**

---

## 二、用 `csv.DictReader` 把表读进来

我们的数据在 `data/patients_sample.csv`，列是：
`patient_id, age, sex, department, sbp, dbp, glucose, bmi, hypertension`，共 200 行（真实数据里**故意埋了脏数据**：8 个性别空值、6 个血糖空值、5 个 age=-1 的异常值，后面要处理它们）。

```python
import csv
from pathlib import Path

# 关键：用相对路径定位，绝不硬编码 /Users/xxx 这种绝对路径
# parents[2] = 从本文件往上数两层，到项目根目录
DATA = Path(__file__).resolve().parents[2] / "data" / "patients_sample.csv"

with open(DATA, encoding="utf-8") as f:      # encoding="utf-8" 处理中文，必写
    reader = csv.DictReader(f)               # 把每一行读成字典
    rows = list(reader)                      # 一次性读进一个"列表"

print(len(rows))          # 200
print(rows[0])            # 第一条记录（一个字典）
print(rows[0]["department"])   # 神经内科
```

逐行拆解：

- `Path(__file__).resolve().parents[2]`：`__file__` 是当前脚本路径，`.resolve()` 变成绝对路径，`.parents[2]` 往上跳两层到项目根。**这样脚本在任何电脑上都能找到数据**，不用改路径。
- `open(..., encoding="utf-8")`：打开文件。中文数据**一定要指定 utf-8**，否则可能 `UnicodeDecodeError`。
- `csv.DictReader(f)`：读表头当"键"，之后每行变成 `{列名: 值}` 的字典。
- `list(reader)`：`reader` 只能遍历一次，`list(...)` 把它固化成列表，方便反复用。
- **最大的坑**：CSV 读出来**所有值都是字符串**！`rows[0]["age"]` 是 `"32"` 不是 `32`。要比大小、算平均，必须先 `int(...)` 或 `float(...)` 转换。

> 🐛 **亲手验证**：`print(type(rows[0]["age"]))` 会打印 `<class 'str'>`。记住这一点，本集一半的 bug 都来自"忘了把字符串转成数字"。

---

## 三、`Counter`：一行顶你数一小时

数"各科室有几个人"，手动要建一堆计数器。`collections.Counter` 专门干这个：

```python
from collections import Counter

dept_counter = Counter(r["department"] for r in rows)
print(dept_counter)
# Counter({'心内科': 48, '内分泌科': 43, '消化科': 43, '神经内科': 35, '呼吸科': 31})

for dept, n in dept_counter.most_common():   # most_common(): 从多到少排好
    print(f"  {dept}: {n}")
```

- `Counter(可迭代对象)`：把里面每个元素**自动计数**，结果是一个"值→次数"的特殊字典。
- `r["department"] for r in rows` 是**生成器表达式**：逐行取出科室名，喂给 Counter。
- `.most_common()`：直接按次数从高到低排好，省去自己排序。
- 想取某个值的次数：`dept_counter["心内科"]` → 48；取不到的键返回 0（不像普通字典会报错）。

统计男女比例同理，但要**跳过空值**：

```python
sex_counter = Counter(r["sex"] for r in rows if r["sex"])   # if r["sex"] 过滤掉空字符串
print(sex_counter.get("男", 0), sex_counter.get("女", 0))     # 93 99
```

- `if r["sex"]`：空字符串 `""` 在 Python 里判断为"假"，这一句就把 8 个空值筛掉了。

---

## 四、平均年龄：跳过异常值 + 字符串转数字

数据里有 5 个 `age = -1`（明显是录入错误）。算平均年龄前必须剔除，否则结果被污染。

```python
import statistics

age_values = []
for r in rows:
    age = int(r["age"])      # 字符串 "32" -> 整数 32
    if age >= 0:             # 只保留合法年龄
        age_values.append(age)

print(f"有效 {len(age_values)} 条，跳过 {len(rows) - len(age_values)} 条异常")
print(f"平均年龄 {statistics.mean(age_values):.1f} 岁")     # 54.3
print(f"中位数 {statistics.median(age_values):.1f} 岁")     # 53.0
```

- `int(r["age"])`：**必须转换**，否则 `"32" >= 0` 会直接 `TypeError`（字符串不能和数字比大小）。
- `statistics.mean / median`：标准库自带的均值、中位数，不用手写求和除以个数。
- `{...:.1f}`：保留一位小数。

---

## 五、列表推导式：一行"挑人"

想把"所有高血压患者"挑出来？传统写法要写循环 + append。**列表推导式**一行搞定：

```python
# 传统写法
ht_patients = []
for r in rows:
    if r["hypertension"] == "1":
        ht_patients.append(r)

# 列表推导式（等价，更 Pythonic）
ht_patients = [r for r in rows if r["hypertension"] == "1"]

print(f"高血压患者 {len(ht_patients)} 人，占比 {len(ht_patients)/len(rows)*100:.1f}%")
# 146 人，占比 73.0%
```

读法：`[要什么 for 每个元素 in 列表 if 满足条件]`——"从 rows 里，把满足 `hypertension == "1"` 的 r 挑出来"。

> ⚠️ 注意 `r["hypertension"] == "1"`，右边是**字符串 "1"** 不是数字 1，因为 CSV 读出来是字符串。写成 `== 1` 会永远不成立，一个都挑不出来。

也可以边挑边变换，比如只要 ID：

```python
ht_ids = [r["patient_id"] for r in rows if r["hypertension"] == "1"]
```

---

## 六、`sorted` + `lambda`：按你要的规则排队

`rows` 是列表，想按年龄排序，可用 `sorted` 配一个 `key`：

```python
# 先做成 (患者ID, 年龄) 的元组列表，并跳过异常年龄
ages = [(r["patient_id"], int(r["age"])) for r in rows if int(r["age"]) >= 0]

# 按元组第 2 个元素（年龄）排序
oldest = max(ages, key=lambda x: x[1])     # ('P0038', 89)
youngest = min(ages, key=lambda x: x[1])   # ('P0020', 18)
print(f"最年长 {oldest[0]}，{oldest[1]} 岁")
print(f"最年轻 {youngest[0]}，{youngest[1]} 岁")

# 从大到小排序，取前 3
top3 = sorted(ages, key=lambda x: x[1], reverse=True)[:3]
```

- `lambda x: x[1]`：一个**匿名小函数**，意思是"给我元组 x，我返回它的第 2 个元素（年龄）"。`sorted/max/min` 拿它当"比大小的依据"。
- `key=` 就是告诉排序函数：**别按整个元组比，按我指定的这部分比**。
- `reverse=True` 从大到小；`[:3]` 取前三个（切片）。

---

## 七、把结果写进文件

统计完了，得留个交班记录。用 `write_text` 把文本写进 `summary.txt`：

```python
from pathlib import Path

SUMMARY = Path(__file__).resolve().parent / "summary.txt"   # 写在脚本同目录

report = "共 200 条记录\n心内科: 48\n..."     # 拼好的报告文本
SUMMARY.write_text(report + "\n", encoding="utf-8")         # 覆盖式写入
```

- `Path(...).parent`：脚本所在目录。
- `write_text(内容, encoding="utf-8")`：一句话把字符串写进文件（自动打开/关闭）。中文务必带 `encoding="utf-8"`。
- 想拼多行文本，最顺手的是先把每行放进一个列表，再 `"\n".join(lines)` 用换行拼起来。

这就是本集主程序 `read_patients.py` 干的全部事：读表 → 统计（科室/性别/年龄/高血压）→ 打印 → 写文件。

---

## 动手

```bash
uv run python lessons/lesson03_files/read_patients.py
```

**预期输出：**

```
共 200 条记录

【各科室人数】
  心内科: 48
  内分泌科: 43
  消化科: 43
  神经内科: 35
  呼吸科: 31

【男女比例】
  男: 93   女: 99   缺失: 8
  男/女 比例约为 0.94 : 1

【年龄统计】（已跳过 age<0 的异常值）
  有效记录: 195   跳过异常: 5
  平均年龄: 54.3 岁
  年龄中位数: 53.0 岁

【年龄极值】
  最年长: P0038，89 岁
  最年轻: P0020，18 岁

【高血压】
  高血压患者: 146 人   占比: 73.0%

✅ 汇总已写入：.../lessons/lesson03_files/summary.txt
```

跑完去看看同目录下多出来的 `summary.txt`——那就是你不再需要手指头的证据。

---

## 常见错误与排查

| 报错 / 现象 | 原因 | 怎么修 |
|---|---|---|
| `KeyError: '体重'` | 取了 CSV 里不存在的列名（或拼错了列名） | 核对表头列名；不确定用 `r.get("体重", 0)` |
| `UnicodeDecodeError` | 打开中文文件没指定编码 | `open(path, encoding="utf-8")` |
| `FileNotFoundError` | 路径写错 / 没用相对路径 | 用 `Path(__file__).resolve().parents[2] / "data" / ...` |
| `TypeError: '>=' not supported between 'str' and 'int'` | 拿字符串直接和数字比大小 | CSV 值都是字符串，先 `int()` / `float()` 转换 |
| 高血压一个都没挑出来 | 写成 `== 1`（数字） | CSV 值是字符串，应写 `== "1"` |
| 平均年龄偏小/很怪 | 没剔除 `age=-1` 的异常值 | 转成 int 后 `if age >= 0` 过滤 |
| `ValueError: could not convert string to float: ''` | 对空值（如空的 glucose）直接 `float()` | 先判断非空 `if r["glucose"]:` 再转换 |
| `summary.txt` 中文乱码 | 写文件没指定编码 | `write_text(..., encoding="utf-8")` |

---

## 课后练习

1. **各科室高血压比例**：算出每个科室的高血压占比（该科高血压人数 ÷ 该科总人数），并按比例从高到低打印。提示：用两个 `Counter`（一个数总人数，一个只数高血压的），再相除。
2. **按年龄分组计数**：把患者分成"少年(0-17) / 中青年(18-59) / 老年(60+)"三组分别计数（记得跳过 `age<0`）。提示：写一个 `age_group(age)` 函数返回组名，再用 `Counter` 累加。
3. **导出科室名单**：写一个函数，把指定科室（如"心内科"）的所有患者写进一个 txt 文件，每行一个患者的 ID / 年龄 / 性别（性别为空时显示"缺失"）。提示：列表推导式筛选 + `write_text`。
4. **集合找高危**：用**集合交集**找出"既是高血压、血糖又 ≥ 7.0"的高危患者，数一数有多少人（注意 glucose 有空值，转 float 前先判空）。提示：两个集合推导式 + `&`。
5. **AI 协作**：问 opencode——"我想把 `summary.txt` 里各科室人数改成写成 CSV 文件，用 `csv.writer` 怎么写？"体会一下"写 CSV"和"读 CSV"的对称。

> 前 4 题参考答案见 `lessons/lesson03_files/exercises_solution.py`，**先自己写再对答案**。跑一下：
> ```bash
> uv run python lessons/lesson03_files/exercises_solution.py
> ```

---

## 🔬 科研视角：为什么要先懂底层数据结构

- **pandas 很爽，但它是"黑盒糖衣"**：第 04 集你会发现 `df["department"].value_counts()` 一行就能出各科人数，比今天写的舒服十倍。但如果你**没先理解**"一行是一个字典、一列是一个序列、计数本质是遍历+累加"，遇到 pandas 报错就会一脸懵、只会复制粘贴 Stack Overflow。**今天的辛苦是给第 04 集打地基。**
- **标准库 vs pandas 的取舍**：几百行、几千行的小数据（多数临床科研的样本量就这么大），用 `csv` + `dict` + `Counter` **足够快、零依赖、易读、好审查**。真到了几十万行、要做复杂透视和合并，才轮到 pandas 出场。**别一上来就 `import pandas`——杀鸡不用牛刀。**
- **数据清洗从"承认脏数据存在"开始**：真实医疗数据永远有空值、异常值、录入错误（我们的 `age=-1`、空性别就是模拟这个）。**能不能在统计前意识到并处理它们，是"能跑的代码"和"结论可信的代码"的分水岭。** 今天你学会的"跳过 age<0""过滤空值"，就是最朴素的数据清洗。
- **可复现**：把统计逻辑写成脚本（而不是在 Excel 里点点点），意味着换一批数据、重跑一遍，结论稳定、可追溯、可给审稿人看。

---

## 术语卡

- **列表 list**：有序、可变、可重复的元素序列，用 `[]`。
- **字典 dict**：键→值映射，用 `{}`，靠键取值。
- **元组 tuple**：不可变的有序序列，用 `()`，适合成对/成组的固定数据。
- **集合 set**：无序、去重的元素集合，用 `{}`，支持交/并/差运算。
- **`csv.DictReader`**：把 CSV 每行读成字典的读取器。
- **`Counter`**：`collections` 里的计数字典，`.most_common()` 按次数排序。
- **列表推导式**：`[表达式 for 元素 in 序列 if 条件]`，一行生成新列表。
- **`lambda`**：匿名小函数，常做 `sorted/max/min` 的 `key`。

---

## 彩蛋

`Counter` 一行，顶你用手指数一小时——而且它数到第 137 个不会被主任叫走，回来也绝不会忘了数到哪。

更妙的是：今天你亲手把一行 CSV 变成一个字典、把一列变成一个 Counter，**下一集 pandas 登场时，你会秒懂它每个方法背后到底在干什么**。别人用 pandas 是"念咒语"，你用 pandas 是"知道咒语怎么写的"。
