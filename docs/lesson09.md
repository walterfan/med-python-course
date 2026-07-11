# 第 09 集《PDF 里的字，我要抠出来》

> 🎯 **本集痛点**：一篇篇下载 PDF、手动复制粘贴正文，Ctrl+C/Ctrl+V 点到手酸，还经常粘出乱序的段落。
> 🏆 **通关奖励**：一个"自动下载开放获取论文 + 抽取正文文本 + 存成 txt"的小工具，为第 10 集喂给 AI 做总结备好料。
> ⏱️ **预计用时**：90–120 分钟（读 40 min + 动手 50 min）
> 🧰 **前置**：会写函数（第 02 集）、会用 `Path` 处理路径（第 03/04 集）、会在终端跑 `uv run`（第 01 集）。本集新面孔：`requests`（下载）、`PyMuPDF/fitz`（读 PDF）。

---

## 剧情

小雨的导师甩过来一句话："把这 30 篇综述的正文都整理一下，我要做个文献综述表。"

小雨点开第一篇 PDF，全选、复制，粘到 Word——段落错乱，两栏排版粘成了"左一句右一句"的天书；图注、页眉、参考文献编号全混在一起。她手动删删改改，弄完一篇花了 20 分钟。抬头一看，还有 29 篇。

**"30 篇 × 20 分钟 = 10 个小时。"** 她默默算了一下，感觉这个周末没了。

代码搭子探过头："复制粘贴一时爽，但你这是把机器最擅长的事，用人肉在干。**下载、翻页、抠字、存文件——这四步全都能让 Python 一次跑完，30 篇也就几分钟。** 而且它抠出来的文本，是你后面喂给 AI 做总结、做词频分析的原料。"

这一集，我们就把"下载论文 → 打开 PDF → 抽取文字 → 清洗保存"这条流水线搭起来。学完你会发现：**PDF 不是一堵墙，只要它是"文本型"的，里面的字就能被程序一把抠出来。**

---

## 你要学的（本集知识地图）

| 概念 | 一句话理解 | 科研类比 |
|---|---|---|
| **`requests`** | Python 下载网络文件的标准库 | 你的自动"下载器" |
| **流式下载** `stream=True` | 大文件一块块下，不撑爆内存 | 输液：一滴滴进，而不是一桶灌 |
| **超时** `timeout` | 网络卡住就放弃，不无限等 | 检查有时限，不能一直占着机器 |
| **`raise_for_status()`** | 服务器报错（403/404）就抛异常 | 化验单异常值自动标红 |
| **开放获取（OA）** | 可免费合法下载的文献 | 只拿"公开摆出来"的样本 |
| **`PyMuPDF` / `fitz`** | Python 读 PDF 的高性能库 | PDF 的"读片机" |
| **`page.get_text()`** | 把一页 PDF 的文字抠出来 | 从影像里读出报告文字 |
| **元数据（metadata）** | PDF 自带的标题/作者/页数 | 文献的"身份证" |
| **扫描件 vs 文本型** | 图片型 PDF 抠不出字，需 OCR | 纸质拍照 vs 电子病历 |
| **文本清洗** | 去掉多余空行、首尾空白 | 把杂乱的原始记录理顺 |

---

## 一、下载文件：让 Python 替你点"下载"

科研第一步常常是"把文献弄到本地"。手动点浏览器一篇篇下，能下，但没法批量、没法复现。Python 用 `requests` 库一行就能下：

```python
import requests
r = requests.get("https://arxiv.org/pdf/1706.03762", timeout=60)
r.raise_for_status()          # 万一 404/403，这里就报错
open("paper.pdf", "wb").write(r.content)   # r.content 是二进制内容
```

这对小文件够用，但**PDF 常常几十上百 MB**。`r.content` 会把**整个文件一次性读进内存**——文件一大，内存就吃紧甚至崩溃。所以正经做法是**流式下载（streaming）**。

### 1.1 流式下载：一块块地下，边下边写

看我们脚本里的 `download` 函数（`lessons/lesson09_pdf/extract.py`）：

```python
def download(url: str, dest: Path, chunk_size: int = 8192) -> Path:
    print(f"开始下载: {url}")
    with requests.get(url, stream=True, timeout=(10, 60)) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length", 0))
        downloaded = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=chunk_size):
                if not chunk:
                    continue
                f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = downloaded / total * 100
                    print(f"\r  已下载 {downloaded // 1024} KB / "
                          f"{total // 1024} KB ({pct:.0f}%)", end="")
    print()
    return dest
```

**逐行拆解：**

- `stream=True`：告诉 requests "别急着把整个文件塞进内存，我要一块块拿"。这是流式下载的开关。
- `timeout=(10, 60)`：超时传**元组**——连接阶段最多等 10 秒，之后每读一块最多等 60 秒。**网络永远可能卡**，不设超时程序会永远挂着。
- `with requests.get(...) as r:`：用 `with` 保证请求用完自动关闭连接（释放资源）。
- `r.raise_for_status()`：如果服务器返回 4xx/5xx（如 403 禁止、404 找不到），这行会**抛异常**，让你早点知道下载失败，而不是存下一个错误页面。
- `r.headers.get("Content-Length", 0)`：从响应头拿"文件总大小"。有它就能算百分比进度；服务器不给（返回 0）也不崩。
- `r.iter_content(chunk_size=8192)`：**核心**——每次迭代拿 8 KB 一块（chunk），循环读完整个文件。
- `f.write(chunk)`：每拿一块就写进磁盘，内存里始终只有一小块。
- `print(f"\r...", end="")`：`\r` 是"回车不换行"，让进度在**同一行**刷新，看起来像进度条。

> 💡 **`open(dest, "wb")` 的 `"wb"` 是什么？** `w` = 写入，`b` = 二进制（binary）。PDF 是二进制文件，不能用文本模式 `"w"` 写，否则会损坏。图片、Word、Excel 同理都用 `"wb"`。

### 1.2 保存路径：还是老规矩，别硬编码

```python
OUT = Path(__file__).parent          # 脚本所在目录
pdf_path = OUT / "paper.pdf"         # 存到脚本同目录
```

- `Path(__file__).parent` 拿到"这个脚本自己所在的文件夹"，把下载的 PDF 存在旁边。
- **`Path.write_bytes(data)`** 是"一步写二进制"的快捷方式（等价于 `open(...,"wb").write(data)`），适合小文件；大文件我们用上面的流式写法。

> ⚠️ **下载的文件别提交进 git！** `paper.pdf`、`paper_text.txt`、`pages/` 都已加进 `.gitignore`。原因：二进制大文件会把仓库撑肥，而且它们是"跑一下就能重新生成"的产物，没必要进版本库（回顾第 04 集"生成物不入库"的约定）。

---

## 二、开放获取（OA）与版权：为什么用 arXiv？

**能抠文字 ≠ 能随便下。** 版权是科研的红线，我们必须只碰**开放获取（Open Access, OA）**的文献。

- **开放获取（OA）**：作者/出版方**明确授权免费、合法获取**的文献。任何人都能下载、阅读、（在许可范围内）再利用。
- **arXiv**（读作 "archive"）：物理、数学、计算机、生物等领域的**预印本**开放平台，上面的论文都可自由下载。我们的示例用的就是 arXiv 上的经典论文 *Attention Is All You Need*（链接 `https://arxiv.org/pdf/1706.03762`）。
- 医学领域类似的 OA 来源：**PubMed Central (PMC) 的 Open Access 子集**、**bioRxiv/medRxiv** 预印本、以及标了 CC 许可的期刊文章。

> ⚠️ **合规红线（务必牢记）**：
> - **只下载明确开放获取的文献。** 受版权保护的全文（比如需要机构订阅才能看的）请通过图书馆、正规数据库等渠道获取，**不要写脚本去爬**。
> - **别用爬虫猛刷**。就算是 OA 站点，短时间大量请求也可能被封 IP，还给对方服务器添负担（详见文末"科研视角"的"礼貌爬取"）。
> - **记录数据来源 URL**。你下了哪篇、从哪个链接下的，都要记下来，这是可复现研究的基本功。

---

## 三、PyMuPDF 打开 PDF 与提取文本

下载好 PDF，接下来请出读 PDF 的主角：**PyMuPDF**。

> 🧩 **一个著名的坑：装的是 `pymupdf`，import 却写 `fitz`。**
> 你在 `pyproject.toml` 里装的包名叫 **`pymupdf`**，但在代码里导入时要写 **`import fitz`**（`fitz` 是它历史遗留的内部名字）。这个"名不对版"是新手最常见的困惑，记住即可：**装 pymupdf，用 fitz。**

### 3.1 打开与关闭

```python
import fitz               # PyMuPDF
doc = fitz.open(pdf_path) # 打开 PDF，得到一个"文档对象" doc
# ... 用完 ...
doc.close()               # 关闭，释放文件句柄
```

- `fitz.open(路径)` 返回一个 `Document` 对象 `doc`，它代表整个 PDF。
- `doc` 可以像"一叠页"一样操作：`doc.page_count` 是总页数，`doc[i]` 取第 i 页。
- **用完一定 `doc.close()`**，否则文件句柄不释放（Windows 上还可能导致文件删不掉）。我们脚本里用 `try/finally` 保证一定关闭。

### 3.2 提取文本：遍历每一页 `get_text()`

看脚本里的 `extract_text`：

```python
def extract_text(doc, max_pages=None):
    parts = []
    n_pages = doc.page_count if max_pages is None else min(max_pages, doc.page_count)
    for i in range(n_pages):
        page = doc[i]
        parts.append(page.get_text())
    return "".join(parts)
```

**逐行拆解：**

- `doc.page_count`：PDF 一共几页。
- `max_pages`：可选的"只取前几页"上限。`None` = 全部；给个数字（如 3）= 只取前 3 页做预览，省时间。
- `for i in range(n_pages):` + `page = doc[i]`：**一页一页地翻**。
- **`page.get_text()`**：本集最核心的一句——把**这一页的文字**抠出来，返回字符串。
- `"".join(parts)`：把每页的文本拼成完整全文。（用 `join` 比在循环里 `+=` 拼字符串更高效。）

> 💡 **为什么按页处理这么重要？** 论文动辄几十页，按页遍历让你能：只取前几页做快速预览、按页分别保存（练习 3）、或定位"某段话在第几页"。分页是处理长文档的基本思维。

---

## 四、元数据：读出这篇文献的"身份证"

PDF 文件里常自带一些描述信息，叫**元数据（metadata）**：标题、作者、创建软件等。脚本里的 `print_metadata`：

```python
def print_metadata(doc):
    meta = doc.metadata or {}
    title = meta.get("title") or "(无标题)"
    author = meta.get("author") or "(无作者)"
    print(f"  页数  : {doc.page_count}")
    print(f"  标题  : {title}")
    print(f"  作者  : {author}")
    print(f"  加密  : {'是' if doc.is_encrypted else '否'}")
```

- `doc.metadata` 返回一个字典（可能是 `None`，所以 `or {}` 兜底成空字典）。
- `meta.get("title") or "(无标题)"`：`.get` 取不到键返回 `None`，`or` 再兜底成友好文字。**很多 PDF 根本没填标题/作者**（比如我们的示例就显示"无标题"），这很正常。
- `doc.is_encrypted`：PDF 是否加密。**加密的 PDF 可能提取不出文字**，甚至打不开（见排查表）。

> 💡 **别太信任元数据**。PDF 的标题字段经常是空的，或者是排版软件乱填的（比如显示成 "Microsoft Word - 未命名.doc"）。要拿真实标题，往往得从正文第一页的文本里去找。

---

## 五、文本型 PDF vs 扫描件：为什么有的 PDF 抠不出字？

这是本集最需要建立的**核心认知**：

| 类型 | 本质 | `get_text()` 能抠出字吗？ | 常见来源 |
|---|---|---|---|
| **文本型 PDF** | 里面的字是**真正的字符**（可选中、可复制） | ✅ 能 | Word/LaTeX 导出、arXiv 论文 |
| **扫描件（图片型）** | 里面是**一张张图片**，字只是图上的像素 | ❌ 抠出来是空的 | 纸质文献拍照/扫描、老病历 |

**判断方法很直观**：如果你在 PDF 阅读器里**能用鼠标选中文字**，它就是文本型；如果选不中（像在选一张图），就是扫描件。

我们的脚本会自动检测：

```python
if len(full_clean) < 50:
    print("⚠️ 几乎没提取到文字，这多半是扫描件（图片型 PDF）。")
    print("   文本型 PDF 才能直接 get_text()；扫描件需要 OCR（关键词：pytesseract）。")
```

### 扫描件怎么办？——OCR（本集只讲思路）

**OCR（Optical Character Recognition，光学字符识别）**：让程序"看图识字"，把图片里的文字识别成可编辑的字符。

- 常见方案：**Tesseract**（开源 OCR 引擎）+ Python 封装 **`pytesseract`**。
- 大致思路：`PyMuPDF` 先把 PDF 每页**渲染成图片** → 把图片喂给 `pytesseract` → 得到识别文本。
- 医学场景：老的纸质病历、扫描版指南、影像报告单，往往都是扫描件，需要 OCR 才能数字化。

> 🧭 **本集不实现 OCR**（`pytesseract` 还依赖系统装 Tesseract 引擎，配置略繁）。你只需**记住关键词 `pytesseract`**，知道"扫描件要走 OCR 这条路"即可。真要做时，搜"pytesseract PyMuPDF OCR"能找到成套教程。

---

## 六、文本清洗与保存

`get_text()` 抠出来的文本往往**很脏**：一堆零散换行、空行、行首行尾的空格（PDF 的排版换行会被原样保留）。直接用会影响后续处理（比如喂给 AI、做词频统计）。脚本里的 `clean_text` 做基础清洗：

```python
def clean_text(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines()]
    cleaned = []
    blank_run = 0
    for ln in lines:
        if ln == "":
            blank_run += 1
            if blank_run <= 1:          # 连续空行最多保留一个
                cleaned.append("")
        else:
            blank_run = 0
            cleaned.append(ln)
    return "\n".join(cleaned).strip()
```

**逐行拆解：**

- `text.splitlines()`：按换行把整段文本切成一行行的列表。
- `ln.strip()`：去掉每行**首尾**的空白（空格、Tab）。
- `blank_run` 计数器：**把连续多个空行压成最多一个**——PDF 里常有一大片空行，压缩后文本紧凑得多。
- `"\n".join(...)` + `.strip()`：重新拼回，并去掉整体首尾空白。

清洗完，存进 txt：

```python
txt_path = OUT / "paper_text.txt"
txt_path.write_text(full_clean, encoding="utf-8")
```

- **`Path.write_text(内容, encoding="utf-8")`**：一步把字符串写进文本文件。
- **`encoding="utf-8"` 不能省**！中文/特殊字符不指定编码，在某些系统上会乱码或报错（回顾第 04 集的编码坑）。

> 🧬 **为什么要存 txt？** PDF 是给人看的排版格式，txt 是给**程序**吃的纯文本。存成 txt 后，下一集就能直接把它读进来喂给 AI 做总结、或做关键词提取——**PDF → 文本，是所有"文献挖掘/AI 处理"的前置步骤。**

---

## 动手

```bash
uv run python lessons/lesson09_pdf/extract.py
```

> ⚠️ **这一步会联网下载一个约 2 MB 的 PDF**（存为 `lessons/lesson09_pdf/paper.pdf`）。请确保网络通畅；这个文件已被 gitignore，不会进仓库。

**预期输出（节选）：**

```
开始下载: https://arxiv.org/pdf/1706.03762
  已下载 2163 KB / 2163 KB (100%)
已保存: .../lessons/lesson09_pdf/paper.pdf (2163 KB)

=== PDF 元数据 ===
  页数  : 15
  标题  : (无标题)
  作者  : (无作者)
  加密  : 否

=== 正文前 3 页（清洗后，截取 1500 字）===
Attention Is All You Need
Ashish Vaswani...

✅ 全文已保存: .../lessons/lesson09_pdf/paper_text.txt（39497 字）
```

跑完看看目录里多出的 `paper_text.txt`——那就是你从 PDF 里"抠"出来的全文，第 10 集会拿它做 AI 总结。

再跑课后练习参考答案（会复用同一篇 PDF，并额外生成 `pages/` 分页文本）：

```bash
uv run python lessons/lesson09_pdf/exercises_solution.py
```

> 💡 **无网络时怎么办？** 脚本对网络异常做了优雅处理——下载失败会打印友好的中文提示（如"下载超时"）并平稳退出，**不会崩溃报一长串红字**。你也可以手动放一篇 OA 的 PDF 到该目录、命名为 `paper.pdf`，练习脚本会直接用它。

---

## 常见错误与排查

| 报错 / 现象 | 原因 | 怎么修 |
|---|---|---|
| `ModuleNotFoundError: No module named 'fitz'` | 以为包叫 fitz 去装 fitz | **装的是 `pymupdf`，import 写 `fitz`**；用 `uv add pymupdf` |
| `requests.exceptions.Timeout` | 网络慢/对方无响应 | 检查网络；适当加大 `timeout`；重试 |
| `403 Forbidden` / `404 Not Found` | 链接失效或对方禁止访问 | 确认链接有效且是**开放获取**；别爬受限资源 |
| 下载的文件打不开/损坏 | 没下完就用，或存成了文本模式 | 用 `"wb"` 二进制写；确认下载完整 |
| `fitz` 打开报 `password` / 加密错误 | PDF 被加密 | 需密码的用 `doc.authenticate("密码")`；无权限就别硬开 |
| 提取出来是**空字符串** | 这是**扫描件**（图片型 PDF） | 需要 OCR（关键词 `pytesseract`），文本型才能直接抠 |
| 中文/特殊字符**乱码** | 写文件没指定编码 | `write_text(..., encoding="utf-8")` |
| 文本里全是**零散换行/空行** | PDF 排版换行被原样保留 | 用 `clean_text` 清洗，压缩空行、去首尾空白 |
| 两栏论文文本**左右串行** | PDF 复杂排版，`get_text()` 按块读 | 可试 `page.get_text("blocks")` 按块排序；教学阶段够用即可 |

---

## 课后练习

分层练习，从"抠一段"到"综合思考"。**先自己写，再对答案。**

1. **提取参考文献段落（基础）**：从全文里找到 `References`（或 `Bibliography`）标题，把它之后的内容当作参考文献段落截取出来。提示：`re.search` 找标题位置，再用切片取后半段。
2. **统计高频词（基础）**：用 `collections.Counter` 统计全文出现最多的 20 个英文词。记得**过滤停用词**（the/of/and…）和太短的词，否则榜单全是虚词。
3. **按页保存（进阶）**：把 PDF 每一页的文本分别存成 `page_01.txt`、`page_02.txt`……到一个 `pages/` 子目录，便于按页定位内容。
4. **检测是否为扫描件（进阶）**：写一个函数——若提取到的文本长度极小（如 < 50 字），就判定"极可能是扫描件"并提示走 OCR；否则报告"文本型 PDF"。
5. **AI 协作（思辨）**：问 opencode——"我有一批**扫描版**的中文病历 PDF，想抽出文字，用 `pytesseract` + `PyMuPDF` 大致怎么做？中文识别要注意什么？" 让它给你讲清 OCR 的完整链路与中文语言包（`chi_sim`）的坑。

> 参考答案见 `lessons/lesson09_pdf/exercises_solution.py`（练习 1–4），**先自己写再对答案**。

---

## 🔬 科研视角：从"抠一篇"到"可信的文献挖掘"

### 1. 合规是不可退让的红线

- **只处理开放获取（OA）文献**。受版权保护的全文，抠文字用于个人阅读或许可范围内的分析尚可讨论，但**批量下载、再分发、商用**极易踩线。拿不准就问图书馆或版权页的许可协议（找 CC-BY 等标识）。
- **患者数据永不外传**：如果你处理的是含 PII（可识别个人信息）的病历 PDF，**绝不能把原文喂给在线 LLM**（回顾 AGENTS.md 的铁律）。要么本地处理，要么先彻底脱敏。

### 2. 礼貌爬取：别把对方服务器刷崩

批量下载多篇时：

- **加间隔**（如每篇之间 `time.sleep(1~3)` 秒），别并发猛刷。
- **认响应头**：遵守 `robots.txt`、`Retry-After`；遇到 429（请求过多）就退避重试。
- **设 User-Agent、留联系方式**，让对方知道你是谁。这既是礼貌，也避免 IP 被封。

### 3. PDF → 文本是文献挖掘/AI 总结的"地基"

你今天做的"抠文字"，是一整条科研自动化流水线的第一环：

```
下载 OA 论文 → 抽取文本 → 清洗 → (存 txt) → 喂给 AI 总结 / 做词频/主题分析 / 建文献库
```

第 10 集就会拿这份 txt 去调 AI 做自动总结。**没有干净的文本，后面全是空中楼阁。**

### 4. 记录数据来源，保证可复现

- 每篇文献都记下：**来源 URL、下载日期、版本/DOI**。
- 把这些写进一个清单（CSV/表格），别只存在脑子里。审稿人问"你的语料哪来的"，你要能一条条答出来。
- **可复现的文献挖掘 = 别人拿你的 URL 清单 + 你的脚本，能重跑出同样的文本库。**

---

## 术语卡

- **`requests`**：Python 下载/访问网络资源的标准库。
- **流式下载（streaming）**：`stream=True` + `iter_content`，大文件一块块下，省内存。
- **超时（timeout）**：网络请求的最长等待时间，防止无限挂起。
- **开放获取（Open Access, OA）**：可免费、合法获取的文献（如 arXiv、PMC OA、bioRxiv/medRxiv）。
- **PyMuPDF / fitz**：读写 PDF 的高性能 Python 库；**装 `pymupdf`，import 写 `fitz`**。
- **`get_text()`**：把一页 PDF 的文字抠成字符串。
- **元数据（metadata）**：PDF 自带的标题/作者/页数等描述信息。
- **文本型 PDF**：文字是真正的字符，可选中、可 `get_text()`。
- **扫描件（图片型 PDF）**：字是图片像素，抠不出，需 OCR。
- **OCR / pytesseract**：光学字符识别，把图片里的字识别成文本。
- **文本清洗**：去掉多余换行、空行、首尾空白，让文本更规整。

---

## 彩蛋

复制粘贴一时爽，自动抽取一直爽。

你今天写的这个小工具，处理 1 篇和处理 300 篇，命令是同一行。等第 10 集把它和 AI 接起来——**下载、抠字、总结**一条龙，导师那句"整理 30 篇综述"的活儿，你一杯咖啡的功夫就能交差。这，就是"让代码替我读文献"的开始。
