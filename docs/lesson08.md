# 第 08 集《文献看不完？让爬虫先帮你挑》

> 🎯 **本集痛点**：PubMed 一搜几千篇，一篇篇点开看到眼瞎，还没读完导师又发来三个新关键词。
> 🏆 **通关奖励**：一个输入关键词就自动拉回论文清单（PMID+标题+期刊+年份+作者）、还能只挑近几年、一键存成 CSV 的检索小工具。
> ⏱️ **预计用时**：100–130 分钟（读 40 min + 动手 60 min）
> 🧰 **前置**：会写函数（第 02 集）、会读写 CSV（第 03 集）、会在终端跑 `uv run`（第 01 集）。本集 `requests` 首次登场。

---

## 剧情

小雨的导师在微信上甩来一句话：**"帮我把'糖尿病 + 机器学习'近五年的文献捋一捋，下周组会讲。"**

她打开 PubMed，输入 `diabetes machine learning`，回车——**结果 8000 多篇**。她认命地开始一页一页翻，翻到第 3 页就发现不对劲：有的是十几年前的老文章，有的压根跟机器学习不沾边（只是摘要里提了一句），还有的标题一模一样点进去是同一篇。翻了一小时，Excel 里手抄了 20 条，手指头都快抄断了，还老是把期刊名和年份贴错列。

代码搭子探过头来：**"你在干一件机器最擅长的事——重复地问同一个网站要数据、再抄下来。PubMed 官方早就开了一个免费接口，专门给程序用。你告诉它关键词，它把论文的编号、标题、期刊、年份一股脑吐给你，还能只要近五年的。抄写？那是上个世纪的活儿。"**

这一集，我们就学会让 Python **替你上网检索文献**：用 `requests` 敲开 PubMed 的官方 API 大门，两步就把成百上千篇论文的清单拉回来，存成 CSV，剩下的时间你用来**读该读的那几篇**就好。

> 🩺 **划重点**：这不是"爬虫"——我们走的是 PubMed **官方公开的 E-utilities 接口**，合规、免费、稳定。真正违规的爬取（绕过登录、无视 robots.txt、高频轰炸网站）我们**坚决不碰**，本集最后的科研视角会专门讲清这条红线。

---

## 你要学的（本集知识地图）

| 概念 | 一句话理解 | 医学类比 |
|---|---|---|
| **HTTP 请求** | 程序"上网"要数据的标准动作 | 你去检验科开单子取化验结果 |
| **`requests` 库** | Python 里最好用的"上网"工具 | 帮你跑腿取结果的规培生 |
| **GET / params** | 带着参数去问服务器要东西 | 单子上写清"查什么项目" |
| **`status_code`** | 服务器回你的"状态码" | 200=正常出报告，429=你催太急了 |
| **`timeout`** | 等太久就别死等 | 结果半天不出，先干别的别干等 |
| **API / REST** | 程序之间对话的"接口" | 医院信息系统之间的标准数据接口 |
| **JSON** | 一种结构化的数据格式 | 结构化电子病历，字段清清楚楚 |
| **E-utilities** | PubMed 官方免费检索接口 | 官方授权的"文献批发窗口" |
| **esearch → esummary** | 先拿编号、再取详情两步走 | 先拿一串病历号，再逐个调病历 |
| **NCBI 礼仪** | 别把免费服务器当苦力 | 排队别插队，取报告别催太狠 |
| **字段/日期检索** | `[Title]`、date range 精确检索 | 精确检索：只查这个字段、这段时间 |

---

## 一、HTTP 与 `requests`：程序是怎么"上网"的？

你每天在浏览器里访问网页，背后其实就一件事：**你的电脑向某个服务器发了个"请求（request）"，服务器回你一个"响应（response）"**。这套对话规则就叫 **HTTP**。

程序上网也一样，只是不用浏览器，而用代码。Python 里最顺手的工具是 **`requests`** 库（本课已装好）：

```python
import requests

r = requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                 params={"db": "pubmed", "term": "diabetes", "retmode": "json"},
                 timeout=20)
```

逐个拆解这行里的关键概念：

- **`requests.get(...)`** —— 发一个 **GET 请求**。GET 是最常见的动作，含义是"我只是来**取**数据的，不改你服务器上的东西"。（还有 POST 等，用于提交数据，本课用不上。）
- **`params={...}`** —— **查询参数**，就是你带给服务器的"条件单"。`requests` 会自动把它拼成网址后面 `?db=pubmed&term=diabetes...` 那一串。**好处**：你不用自己手拼这串乱码，尤其检索词里有空格、中文时，`requests` 会自动帮你做 URL 编码。
- **`timeout=20`** —— **超时**：最多等 20 秒。网络卡住时，没有它程序会**一直傻等**，卡死在那里。**任何网络请求都必须加 timeout**，这是铁律。

请求发出去，服务器会回一个 **响应对象 `r`**，它身上有两样最重要的东西：

```python
print(r.status_code)   # 状态码：200 表示成功
r.raise_for_status()   # 如果不是 2xx（成功），直接抛出异常
data = r.json()        # 把返回的 JSON 文本解析成 Python 字典
```

- **`status_code`（状态码）** —— 服务器用一个数字告诉你"办得怎么样"。你需要认识几个：

| 状态码 | 含义 | 常见场景 |
|---|---|---|
| **200** | 成功 | 一切正常，数据在响应里 |
| **404** | 找不到 | 网址写错了 |
| **429** | 请求太频繁 | **你催太急被限流了**（本课高频坑！） |
| **500 / 503** | 服务器出错/忙 | 对方服务器的问题，稍后重试 |

- **`raise_for_status()`** —— 一句话检查："状态码要是不正常（不是 2xx），就别往下走了，直接抛异常。" 这样你能**尽早发现问题**，而不是抱着一堆错误数据继续算。
- **`r.json()`** —— PubMed 返回的是 **JSON 格式**的文本，这一步把它解析成 Python 能直接用的**字典/列表**。（下一节细讲 JSON。）

> 💡 **临床类比**：发请求就像**去检验科开单子取结果**。`params` 是单子上写的"查什么项目"；`status_code` 200 是"报告正常出了"，429 是"别催了，你十分钟内来问了八回"；`timeout` 是"结果半小时不出我先回病房，不干等"。

---

## 二、API 与 JSON 是什么？

### API：程序之间对话的"标准接口"

**API（Application Programming Interface，应用程序接口）** 是一个服务专门开给**程序**用的入口。网页是给**人**看的（花花绿绿、要用眼睛读），API 是给**程序**用的（干干净净、结构化，方便代码解析）。

PubMed 的 API 叫 **E-utilities**，是一套 **REST 风格**的接口——你可以简单理解为：**用一个网址 + 一串参数，就能取到你要的数据**，规则统一、无需登录、免费。

> 🩺 **医学类比**：医院的 HIS、LIS、PACS 系统之间要交换数据（比如开了检验单，结果要自动回传到病历），靠的就是彼此约定好的接口。API 就是"系统与系统之间说话的普通话"。

### JSON：结构化的数据格式

**JSON** 长这样（PubMed 返回的简化示意）：

```json
{
  "result": {
    "uids": ["42430715", "42430536"],
    "42430715": {
      "title": "Machine learning for diabetes prediction",
      "fulljournalname": "JMIR research protocols",
      "pubdate": "2026 Jan 15",
      "authors": [{"name": "Zhang Y"}, {"name": "Li M"}]
    }
  }
}
```

- `{ }` 是**对象**（对应 Python 的**字典 dict**）：一堆"键: 值"。
- `[ ]` 是**数组**（对应 Python 的**列表 list**）：一串有序的值。
- 用 `r.json()` 解析后，取数据就跟操作字典一样：`data["result"]["42430715"]["title"]`。

> 💡 **为什么用 JSON 而不用网页 HTML？** 因为 JSON **结构清晰、字段明确**，程序取值稳定可靠。它就像**结构化电子病历**——主诉、现病史、既往史各在各的字段里，一查就到；而 HTML 网页像一张排版好的纸质报告，好看但程序不好"抠"数据。

---

## 三、PubMed E-utilities 工作流：两步走

PubMed 检索不是一步到位，而是**两步**（这也是 E-utilities 的经典模式）：

```
你的关键词
    │
    ▼
┌─────────────┐   返回一批 PMID（论文编号）
│  esearch    │ ─────────────────────────────►  ["42430715", "42430536", ...]
│  "找 ID"    │
└─────────────┘
    │  把这批 PMID 拿去
    ▼
┌─────────────┐   返回每篇的详情
│  esummary   │ ─────────────────────────────►  标题 / 期刊 / 年份 / 作者 ...
│  "取详情"   │
└─────────────┘
```

- **第一步 `esearch`（找 ID）**：你给它检索词，它回给你一批 **PMID**——PubMed 里每篇论文的唯一编号（就像**病历号**，短小、唯一、方便后续调取）。此时**还没有标题、摘要**，只有一串号码。
- **第二步 `esummary`（取详情）**：你把这批 PMID 拿去，它回给你每篇的**摘要信息**：标题、期刊、发表日期、作者等。

> 🩺 **医学类比**：这就像**先在系统里搜出一串符合条件的病历号，再拿着这串号去逐个调阅病历**。第一步定"是哪些"，第二步取"具体内容"。
>
> （还有个 `efetch` 接口能取更完整的内容，比如摘要全文、MeSH 词等，本课先用轻量的 `esummary`，进阶可自行探索 `efetch`。）

---

## 四、逐行拆解 `search.py`

打开 `lessons/lesson08_pubmed/search.py`，我们一段段看它怎么把上面两步落地。

### 4.1 两个接口地址与公共参数

```python
ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
```

- 把两个网址定义成**常量**（全大写命名），后面反复用，改起来只改一处。

```python
def base_params() -> dict:
    params = {"db": "pubmed", "retmode": "json"}
    email = os.getenv("NCBI_EMAIL")
    api_key = os.getenv("NCBI_API_KEY")
    if email:
        params["email"] = email
    if api_key:
        params["api_key"] = api_key
    return params
```

- 每个请求都要带的公共参数：`db=pubmed`（查 PubMed 库）、`retmode=json`（要 JSON 格式的返回）。
- `os.getenv("NCBI_EMAIL")` 从**环境变量**读 email/api_key，**读不到就返回 None**，于是 `if email:` 不成立、不带这个参数——**所以你没配置也照样能跑**。这两个是"NCBI 礼仪"，第五节细讲。

### 4.2 第一步：`search()` 拿 PMID

```python
def search(term: str, retmax: int = 10, reldate_years: int | None = None) -> list[str]:
    params = base_params()
    params.update({"term": term, "retmax": retmax})

    if reldate_years is not None:
        params["reldate"] = reldate_years * 365
        params["datetype"] = "pdat"

    r = requests.get(ESEARCH, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    return data["esearchresult"]["idlist"]
```

- **`term`**：检索词。**`retmax`**：最多返回几个 ID（默认 10）。
- **`reldate_years`**：可选的"近 N 年"过滤。`reldate` 以**天**为单位，所以 `年 × 365`；`datetype="pdat"` 表示按**出版日期（publication date）**算。传 `None` 就不加这两个参数 = 不限年份。
- `params.update({...})`：把检索相关参数追加进公共参数。
- 发 GET → `raise_for_status()` 检查 → `r.json()` 解析 → 从 `esearchresult.idlist` 取出那批 PMID 返回。

### 4.3 第二步：`fetch_summaries()` 取详情

```python
def fetch_summaries(ids: list[str]) -> list[dict]:
    if not ids:
        return []

    time.sleep(SLEEP_SECONDS)          # 礼貌歇一下再发第二个请求

    params = base_params()
    params.update({"id": ",".join(ids)})   # 多个 ID 用逗号拼成一串

    r = requests.get(ESUMMARY, params=params, timeout=20)
    r.raise_for_status()
    result = r.json()["result"]
    ...
```

- **`if not ids: return []`** —— 没搜到任何 ID，就没必要发第二个请求，直接返回空列表。
- **`time.sleep(SLEEP_SECONDS)`** —— 两个请求之间**歇一下**（本课 0.4 秒），这是礼仪也是防限流（下一节讲）。
- **`",".join(ids)`** —— E-utilities 支持**一次问一批**：把多个 PMID 用逗号拼起来，一个请求全取回，比一篇发一个请求高效得多、也更礼貌。

接着从返回里逐篇提取字段：

```python
    for pmid in result["uids"]:
        item = result[pmid]

        author_names = [a.get("name", "") for a in item.get("authors", [])]
        authors_str = ", ".join(author_names[:3])
        if len(author_names) > 3:
            authors_str += " 等"

        pubdate = item.get("pubdate", "")
        year = pubdate.split(" ")[0] if pubdate else ""

        rows.append({
            "pmid": pmid,
            "title": item.get("title", ""),
            "journal": item.get("fulljournalname", ""),
            "year": year,
            "authors": authors_str,
        })
```

- **`result["uids"]`** —— 保持相关性排序的 PMID 列表，照着它循环，顺序才对。
- **`.get("字段", 默认值)`** —— **关键防坑**！用 `item.get("title", "")` 而不是 `item["title"]`。因为**不是每篇论文都有全部字段**（有的没作者、有的日期缺），用 `[]` 直接取，缺字段就 `KeyError` 崩溃；用 `.get()` 缺了就给个空字符串，**程序稳如老狗**。
- **作者取前 3 位**：`author_names[:3]` 切片，超过 3 位补个"等"。论文动辄几十个作者，列全了没意义。
- **年份**：`pubdate` 形如 `"2026 Jan 15"`，`.split(" ")[0]` 取空格前的年份。

### 4.4 存 CSV 与串起来跑

```python
def save_csv(rows: list[dict], out_path: Path = OUT_CSV) -> None:
    if not rows:
        return
    fields = ["pmid", "title", "journal", "year", "authors"]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
```

- 用标准库 **`csv.DictWriter`** 写：`fieldnames` 定列顺序，`writeheader()` 写表头，`writerows()` 一次写完所有行。
- **`newline=""`** —— csv 模块的标准写法，避免 Windows 上每行之间多出空行。
- **`encoding="utf-8-sig"`** —— 带 BOM 的 UTF-8，**让 Excel 双击打开中文标题不乱码**（这是个实用小技巧）。
- 路径 `OUT_CSV = Path(__file__).parent / "results.csv"`，存到**脚本同目录**，绝不硬编码绝对路径。

最后 `run()` 把两步串起来，并**包在 try/except 里**（下一节的"优雅报错"细讲）。命令行入口：

```python
if __name__ == "__main__":
    term = sys.argv[1] if len(sys.argv) > 1 else "hypertension deep learning"
    retmax = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    reldate_years = int(sys.argv[3]) if len(sys.argv) > 3 else None
    run(term, retmax=retmax, reldate_years=reldate_years)
```

- `sys.argv` 是命令行参数列表：`sys.argv[1]` 是检索词，`[2]` 是 retmax，`[3]` 是近 N 年。都给了默认值，**啥都不传也能跑**。

---

## 五、NCBI 使用礼仪：别把免费服务器用崩了

E-utilities 免费、不用登录，但 NCBI 有明确的**使用规范**，违反了轻则被限流（429），重则**你的 IP 被临时封禁**。三条底线：

### 1. 控制频率：不带 API Key 每秒 ≤ 3 次

- 不带 API Key：**每秒最多 3 个请求**。
- 带 API Key：提升到**每秒 10 个**。

我们的做法是在请求之间 `time.sleep()`：

```python
SLEEP_SECONDS = 0.4
...
time.sleep(SLEEP_SECONDS)   # 每次网络请求之间歇一下
```

> ⚠️ **最容易踩的坑**：写个 `for` 循环，对 100 个关键词**连珠炮**似地发请求，不歇气——分分钟收到一串 **429 Too Many Requests**，甚至被短暂封 IP。**循环里一定要 sleep。**

### 2. 表明身份：带上 email（和可选的 API Key）

NCBI 建议每个请求带上 `email`，出问题时他们能联系到你（而不是直接封）。有 API Key 更好：

```bash
# 在项目根目录的 .env 里（参考 .env.example）
NCBI_EMAIL=you@example.com
NCBI_API_KEY=你在 NCBI 官网免费申请的 key   # 可选
```

代码用 `os.getenv` 读取，**没配也不影响运行**，只是频率上限低一点：

```python
email = os.getenv("NCBI_EMAIL")
if email:
    params["email"] = email
```

> 💡 API Key 免费申请：登录 NCBI 账号 → Account Settings → API Key Management。做**大规模检索**（几百上千次）时强烈建议配上。

### 3. 错峰、别滥用

大批量任务尽量放在**非高峰时段**（如美国夜间），别拿免费接口当生产数据库狂刷。**你省下的每一分算力，都是给全球科研同行留的余量。**

---

## 六、优雅报错：没网也别甩用户一脸 traceback

网络请求**天生不可靠**：可能没网、可能被限流、可能对方服务器抽风。一个好脚本不该在这些时候直接崩出一屏红色 traceback 吓到用户，而应**打印一句人话、正常退出**。这就是 `run()` 里那一大坨 `try/except` 干的事：

```python
def run(term, retmax=10, reldate_years=None):
    print(f"🔍 搜索：{term} ...")
    try:
        ids = search(term, retmax=retmax, reldate_years=reldate_years)
        rows = fetch_summaries(ids)
        print_rows(rows)
        save_csv(rows)
    except requests.exceptions.Timeout:
        print("⏱️ 请求超时：网络太慢或不稳定，稍后重试，或检查是否需要代理。")
    except requests.exceptions.ConnectionError:
        print("📡 连不上 NCBI：请检查网络连接 / 代理设置。")
    except requests.exceptions.HTTPError as e:
        print(f"🚧 服务器返回错误：{e}。若是 429，说明太频繁，歇几秒或配 API Key。")
    except (KeyError, ValueError) as e:
        print(f"🧩 解析返回内容失败：{e}。")
    except requests.exceptions.RequestException as e:
        print(f"❗ 网络请求出错：{e}")
```

逐个 `except` 对应一类现实故障：

- **`Timeout`** —— 等超过 timeout 秒，网络太慢。
- **`ConnectionError`** —— 压根连不上（没网、DNS 挂了、要代理却没配）。
- **`HTTPError`** —— `raise_for_status()` 抛出的，比如 429（太频繁）、503（服务器忙）。
- **`KeyError` / `ValueError`** —— 解析出问题：`ValueError` 覆盖 JSON 解析失败，`KeyError` 覆盖返回结构和预期不符。
- **`RequestException`** —— **兜底**：requests 所有异常的"祖宗类"，前面没接住的都归它。

> 🩺 **临床思维**：这就像给患者做**风险预案**。不能只想着"一切顺利"的路径，还得预设"如果检验设备坏了 / 患者过敏 / 停电了怎么办"。**代码的健壮性，体现在它怎么面对'不顺利'。**
>
> 💡 **顺序有讲究**：具体的异常（Timeout、ConnectionError）要写在**前面**，笼统的兜底（RequestException）写在**最后**。因为 Python 从上往下匹配，兜底写前面会把具体异常都"抢走"。

---

## 七、检索语法进阶：日期、字段、布尔

同样一个关键词，**检索式写得好不好，结果天差地别**。PubMed 的检索语法很强大，掌握三招就够用：

### 7.1 字段检索：`[Title]`、`[Author]` 等

在词后面加 `[字段标签]`，就能限定**只在某个字段里匹配**：

```
CRISPR[Title]                   只匹配标题里有 CRISPR 的
Smith J[Author]                 按作者检索
"Lancet"[Journal]               限定期刊
diabetes[MeSH Terms]            按 MeSH 主题词（更精准的规范词）
```

> 💡 **查准利器**：`diabetes` 全字段检索会捞回一堆只是摘要里顺嘴提了一句的文章；`diabetes[Title]` 则只要**标题**里出现的——**查准率（precision）立刻飙升**。

### 7.2 日期范围：date range

```
2020:2024[dp]                   出版日期在 2020–2024（dp = Date of Publication）
2023/01/01:2023/12/31[dp]       精确到天
```

代码里我们用的是更简便的 `reldate`（近 N 天）+ `datetype=pdat`，效果类似"近 N 年"。

### 7.3 布尔组合：AND / OR / NOT

```
diabetes AND (machine learning OR deep learning)   两个主题都要，且第二个主题任一即可
covid NOT vaccine                                   要 covid，但排除疫苗相关
```

- **`AND`**：两个条件都满足（缩小范围）。
- **`OR`**：任一满足（扩大范围），常用来把同义词都网罗进来（如 `neoplasm OR cancer OR tumor`）。
- **`NOT`**：排除（小心用，容易误删有用文献）。
- **括号 `( )`** 控制优先级，跟数学一样。

> 🩺 **一句话记忆**：**AND 收窄、OR 撒网、NOT 剔除**。做系统综述时，一条严谨的检索式往往是这三者的精心组合（第八节详述）。

---

## 动手

先跑最简单的检索（**无需 API Key**，有频率限制但足够用）：

```bash
uv run python lessons/lesson08_pubmed/search.py "diabetes"
```

**预期输出（内容随时间变化，格式如下）：**

```
🔍 搜索：diabetes ，最多 10 篇

1. [42430715] Machine learning-based prediction of ... diabetes ...
    期刊：JMIR research protocols（2026）
    作者：Zhang Y, Li M, Wang H 等

2. [42430536] ...
    期刊：...（2026）
    作者：...

...
✅ 已存 10 条到 .../lessons/lesson08_pubmed/results.csv
```

跑完看看脚本同目录下多出来的 **`results.csv`**——用 Excel 打开就是一张干净的文献清单。

再试试进阶参数（拉 20 篇、只要近 5 年）：

```bash
uv run python lessons/lesson08_pubmed/search.py "diabetes machine learning" 20 5
```

- 第 2 个参数 `20` = 最多 20 篇；第 3 个参数 `5` = 近 5 年。

想更快更稳？在项目根 `.env` 里加一行 `NCBI_EMAIL=你的邮箱`（可选再加 `NCBI_API_KEY=...`），脚本会自动带上——**不加也能跑**。

> 📡 **如果这一步报"连不上 NCBI"**：说明你当前没网或需要代理。**这不是 bug**——正是我们第六节做的"优雅报错"。脚本会打印友好提示、正常退出，而不是崩一屏红字。

再跑课后练习参考答案：

```bash
uv run python lessons/lesson08_pubmed/exercises_solution.py
```

---

## 常见错误与排查

| 报错 / 现象 | 原因 | 怎么修 |
|---|---|---|
| `429 Too Many Requests` | 请求太频繁被限流（最常见！） | 请求间加 `time.sleep()`；循环里更要加；配 API Key 提升上限 |
| `requests.exceptions.Timeout` | 网络太慢或不稳定 | 已有优雅提示；重试；把 `timeout` 调大一点；检查代理 |
| `requests.exceptions.ConnectionError` | 没网 / DNS 挂了 / 需要代理没配 | 确认能访问外网；公司/校园网常需配代理 |
| `KeyError: 'title'`（或别的字段） | 某篇论文缺这个字段，用 `[]` 硬取 | 一律改用 `item.get("title", "")`，缺了给默认值 |
| 搜出来是空的 / 0 篇 | 检索词太窄、拼写错、年份过滤太狠 | 放宽关键词、检查拼写、去掉近 N 年限制先看看 |
| 中文检索词报错或乱码 | 手拼 URL 时没做编码 | **用 `params={}` 交给 requests 自动编码**，别手拼网址 |
| Excel 打开 CSV 中文乱码 | 存的时候编码不对 | 存盘用 `encoding="utf-8-sig"`（带 BOM） |
| `SSLError` / 证书错误 | 公司网络中间人代理 | 配好代理证书；实在不行问 IT（别随便关 SSL 校验） |

---

## 课后练习

分层练习，从"改参数"到"综合思考"。**先自己写，再对答案。**

1. **只看近 5 年（基础）**：用第 3 个命令行参数或 `reldate_years=5`，检索你方向的关键词，对比"限年份"与"不限年份"的篇数差异。
2. **存成 CSV（基础）**：把检索结果存成一个 CSV（换个文件名，别覆盖 `results.csv`），用 Excel 打开检查中文是否正常。
3. **多关键词批量计数（进阶）**：给一个关键词列表，循环检索并统计各自命中情况，**记得循环里 `time.sleep()`** 别被限流。想想：要拿"总命中数"，该读 `idlist` 的长度还是 `esearchresult["count"]`？
4. **字段检索提查准（进阶）**：同一个词，比较"全字段"和 `词[Title]` 的结果差异，体会 `[Title]` 对查准率的提升。
5. **AI 协作（思辨）**：问 opencode——"帮我用 PubMed 检索语法写一条'2 型糖尿病 且（机器学习 或 深度学习）、近三年、英文'的检索式，并解释每一部分。" 让它教你 AND/OR/NOT + 字段标签 + 日期的组合。

> 参考答案见 `lessons/lesson08_pubmed/exercises_solution.py`（练习 1–4），**先自己写再对答案**。

---

## 🔬 科研视角：从"搜到"到"搜得可信、可复现"

会调 API 只是入门。做**严肃科研**（尤其系统综述/meta 分析），检索本身就是一门方法学。

### 1. 系统综述的检索策略与 PRISMA

系统综述（systematic review）要求检索**可复现、可审查、无偏**。国际通行的报告规范 **PRISMA** 明确要求：**完整报告你的检索式、检索的数据库、检索日期、命中与筛选流程（PRISMA 流程图）**。审稿人会逐字审你的检索式。

> 一条严谨的检索式往往长这样：把每个概念的**同义词/MeSH 词用 OR 撒网**，概念之间用 **AND 收窄**，再加**语言、日期限制**。你今天学的 esearch，正是把它自动化的第一步。

### 2. 检索式要可复现地记录下来

**"我搜了糖尿病相关文献"是不合格的描述。** 合格的是：

- **完整检索式**（一字不差）、**数据库**（PubMed/Embase/Cochrane…）、**检索日期**（数据库天天更新，日期决定结果）、**命中数**。
- 把检索式和参数**写进代码/脚本**（就像本课），比手动在网页点选更可复现——**别人跑你的脚本，能得到（几乎）一样的清单**。这正是第 04 集"可复现"精神在文献检索上的延续。

### 3. 查全 vs 查准：一对永恒的权衡

- **查全率（recall / sensitivity）**：该找到的文献有没有漏。系统综述**极重查全**——漏掉关键研究，结论就可能偏。
- **查准率（precision）**：找回来的有多少是真相关。查准低意味着你要人工筛掉大量无关文献。
- **二者往往此消彼长**：`OR` 撒大网提高查全但降查准；`[Title]`、AND 收窄提高查准但可能漏。**综述阶段通常先保查全（宁滥勿缺），再靠人工/工具筛**。

### 4. 合规红线：只走官方 API，不做违规爬取

- ✅ **PubMed E-utilities 是官方、免费、鼓励使用的合规途径**——这也是本课教它的原因。
- 🚫 **不要**去爬取那些**明确禁止抓取**的站点：绕过登录墙、无视 `robots.txt`、高频轰炸出版商网站抓全文 PDF……这些可能**违反服务条款（ToS）、甚至侵犯版权**，学术不端与法律风险都沾。
- 🩺 **原则**：**能用官方 API 就用官方 API**；拿全文请走机构订阅、图书馆传递、作者索取等正规渠道。**便利不能凌驾于合规之上**——这和临床上"操作再方便也不能违规用药"是一个道理。

---

## 术语卡

- **HTTP**：浏览器/程序与服务器对话的协议，一问（request）一答（response）。
- **`requests`**：Python 最常用的 HTTP 客户端库，`get()` 发请求。
- **GET / params**：只取数据的请求动作；`params` 是带给服务器的查询条件。
- **状态码（status_code）**：服务器回的数字，200=成功，429=太频繁，5xx=服务器错。
- **`timeout`**：请求最长等待时间，防止网络卡住时程序死等。
- **API**：程序之间对话的标准接口；**REST** 是一种常见风格。
- **JSON**：结构化数据格式，对应 Python 的字典/列表，`r.json()` 解析。
- **E-utilities**：NCBI/PubMed 官方免费检索接口套件。
- **PMID**：PubMed 里每篇论文的唯一编号，像"病历号"。
- **esearch / esummary**：先按词拿 ID、再按 ID 取详情的两步接口。
- **NCBI 礼仪**：控频（≤3 次/秒）、带 email、错峰，避免被限流封禁。
- **查全率 / 查准率**：找全 vs 找准，系统综述里的核心权衡。
- **PRISMA**：系统综述/meta 分析的报告规范，要求检索可复现。

---

## 彩蛋

真正的文献高手，不是"读得快"，而是**知道'哪些不用读'**。

你今天学的这套两步检索，本质上是把导师那句"帮我捋一捋文献"翻译成了机器能重复执行的步骤——**输入关键词，输出一张干净清单，年份、期刊、作者一目了然**。下次组会再被临时点名找文献，你 30 秒跑个脚本，剩下的时间用来**认真读那几篇真正重要的**。

下一集，我们把目光转向**已经下载到手的 PDF 论文**——教 Python 把里面的文字、表格"抠"出来，让你连读 PDF 都能开外挂。
