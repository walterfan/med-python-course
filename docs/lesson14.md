# 第 14 集（大结局）《终极形态：科研自动化助手》

> 🎯 **本集痛点**：检索 → 下载 → 读 → 总结 → 整理，全程手动，一天没了；而且每次做新课题又要从头来一遍。
> 🏆 **通关奖励**：把前 13 集的能力串成一个端到端"科研小助手"，一条命令跑完全流程，还学会用 AI 结对迭代真实项目。
> ⏱️ **预计用时**：150–180 分钟（读透架构 + 亲手扩展一个功能）
> 🧰 **前置**：跑通过第 08–11 集（检索、PDF、LLM、RAG）。API Key 可选——**没有也能跑**。

---

## 剧情

两周前的小雨，做一次文献调研的流程是这样的：PubMed 搜关键词 → 一篇篇点开 → 复制标题 → 下载能拿到的全文 → 复制正文丢进翻译 → 手动记要点 → 整理成 Word。一个下午，处理 8 篇，腰酸背痛。

现在的小雨，在终端敲一行：

```bash
uv run python lessons/lesson14_capstone/research_assistant.py "AI radiology"
```

去接了杯咖啡回来，`report.md` 已经躺在那里：检索到的论文清单、能拿到的全文摘要、AI 生成的中文要点，整整齐齐。

**这就是"让代码替我干活"的终极形态**——不是某个孤立的小工具，而是把它们**编排成流水线**。这一集，我们不写很多新代码，而是学一件更重要的事：**如何把小零件组装成一个健壮的系统，以及如何用 AI 帮你持续迭代它。**

---

## 你要学的（本集知识地图）

| 概念 | 一句话理解 | 前置课 |
|---|---|---|
| **Pipeline（流水线）** | 把多个步骤按顺序串起来，上一步的输出是下一步的输入 | 08→09→10 |
| **模块化** | 每个功能拆成独立文件，各管一摊，方便测试和复用 | — |
| **优雅降级** | 某一环失败了不崩溃，退而求其次继续出结果 | 10、11 |
| **CLI 入口** | 用命令行参数控制程序行为（`sys.argv`） | 08 |
| **单元测试** | 用 `pytest` 给代码上"保险"，改动后自动验证没改坏 | 本集 |
| **工程化** | README / `.env` / `.gitignore` / Git 提交，让项目专业可交付 | 01 |
| **AI 结对编程** | 用 opencode + 大模型分步扩展真实项目 | 全程 |

---

## 一、系统架构：五个模块各管一摊

这一集的科研助手**已经是完整可运行的参考实现**，拆成 5 个 Python 文件（都在 `lessons/lesson14_capstone/` 下）：

```
research_assistant.py   ← CLI 入口：编排全流程 + 分层降级
├── search.py           ← ① PubMed 检索（复用第 08 集）
├── acquire.py          ← ② 开放获取全文下载 + PDF 提取（复用第 09 集）
├── summarize.py        ← ③ LLM 翻译总结，无 Key 优雅降级（复用第 10 集）
└── report.py           ← ④ 生成 Markdown「文献速览报告」
```

**为什么要拆成模块？** 想象一下把 5 个功能全塞进一个 500 行的文件：改一处怕碰坏另一处，想单独测试检索功能都难。拆开后：

- 每个模块**职责单一**（只做一件事，做好一件事）；
- 可以**单独测试**（`test_search.py` 只测检索）；
- 可以**单独复用**（哪天只想检索，直接 `from search import search_pubmed`）。

> 💡 **capstone 的一个特殊约定**：这些模块用**裸模块名**互相导入（`from search import ...` 而不是 `from .search import ...`）。所以脚本要么在 `lessons/lesson14_capstone/` 目录**里面**运行，要么靠测试里的 `sys.path` 处理。这是为了让教学脚本更简单，但**不是**大型项目的推荐做法（正规项目应该做成可安装的包）。

---

## 二、数据流：一篇论文的旅程

跟着 `process_one()` 走一遍，看单篇论文如何被逐步"加工"：

```python
def process_one(record: dict) -> dict:
    """处理单篇，任何失败都降级而非崩溃。"""
    result = dict(record)          # 拷贝一份，不改原始数据
    text = ""
    source = "仅摘要（无开放获取全文）"
    try:
        pdf = find_oa_pdf(record, OUT_DIR / "downloads")   # 试着找开放获取 PDF
        if pdf:
            text = extract_text(pdf)                       # 抠出正文
            source = "开放获取全文" if text else "全文为扫描件（需 OCR），仅摘要"
    except Exception as exc:  # noqa: BLE001
        result["missing_reason"] = f"下载/提取失败：{exc}"  # 失败也不崩，记下原因
    result["source_note"] = source

    try:
        summary = summarize(text)                          # 送给 LLM 总结
        if summary == NO_LLM_PLACEHOLDER:
            result["missing_reason"] = "未配置 API Key，跳过 LLM 总结"
        else:
            result["summary"] = summary
    except Exception as exc:  # noqa: BLE001
        result["missing_reason"] = f"总结失败：{exc}"
    return result
```

关键设计：**每一步都包在 `try/except` 里**。这不是偷懒，而是刻意的健壮性设计——见下一节。

---

## 三、灵魂设计：分层降级（永远能出东西）

真实的科研工具会遇到各种"意外"：网络断了、这篇没有开放全文、PDF 是扫描件抠不出字、没配 API Key……**新手写的程序遇到任何一个都会崩溃**。这个助手不会——它**分层降级**：

| 遇到的问题 | 降级策略 | 结果 |
|---|---|---|
| 没配 API Key | 跳过 LLM 总结 | 只出检索报告 + 标注"未配置 Key" |
| 这篇没有开放获取全文 | 用摘要代替全文 | 用摘要去总结 |
| 全文是扫描件（抠不出字） | 退回用摘要 | 标注"需 OCR" |
| 单篇下载/提取失败 | 跳过这篇，记下原因 | 其余照常，报告里标注哪篇失败 |
| PubMed 检索都失败了 | 这是硬失败 | 友好报错退出（无米之炊） |

**核心哲学**：工具"永远能出东西"。哪怕什么都没配、网络半通不通，它至少给你一份检索清单，而不是甩你一脸红色 traceback。这是**工程成熟度**的体现，也是科研工具好不好用的分水岭。

---

## 四、CLI 入口：一条命令跑全流程

```python
def main() -> None:
    term = sys.argv[1] if len(sys.argv) > 1 else "artificial intelligence radiology"
    print(f"🔬 科研小助手启动，检索关键词：{term}\n")

    print("① 检索 PubMed ...")
    try:
        records = search_pubmed(term, retmax=5)
    except Exception as exc:  # noqa: BLE001
        print(f"检索失败：{exc}")
        sys.exit(1)
    print(f"   命中 {len(records)} 篇\n")

    processed = [process_one(r) for r in records]   # 逐篇加工

    print("\n③ 生成报告 ...")
    md = build_report(term, processed)
    out = write_report(md, str(OUT_DIR / "report.md"))
    print(f"✅ 完成！报告已生成：{out}")
```

- `sys.argv[1]` 取命令行第一个参数（关键词），没传就用默认值。
- 用带序号的 `print` 打印进度，用户知道程序跑到哪一步了（好工具会"说话"）。

---

## 动手

```bash
# ① 完整版科研助手（检索→下载→提取→总结→报告）
uv run python lessons/lesson14_capstone/research_assistant.py "AI radiology"
#   无 API Key 也能跑：自动降级，只出检索报告
#   生成的 report.md 就在 lessons/lesson14_capstone/ 下

# ② 跑单元测试（全 mock，无需 Key/网络，秒出结果）
uv run pytest lessons/lesson14_capstone/tests -q
```

**预期**：终端逐步打印 ①②③ 进度，最后生成 `report.md`；测试全部通过（`passed`）。

---

## 五、单元测试：给代码上保险

`tests/` 目录里有 4 个测试文件，用 `pytest` + **mock（打桩）** 技术，**不需要真的联网或调 LLM** 就能验证逻辑：

```python
# 简化示意：把"真的联网检索"替换成假的返回值
def test_search(monkeypatch):
    def fake_get(*args, **kwargs):
        return FakeResponse({"esearchresult": {"idlist": ["123"]}})
    monkeypatch.setattr("search.requests.get", fake_get)
    ...
```

**为什么科研代码也要写测试？** 因为你会不断改它。今天加个功能，明天调个参数——测试就像"回归检查"，改完跑一遍，绿了就说明老功能没被改坏。审稿人问"你的分析可复现吗"，一套能跑通的测试就是最硬的底气。

> 💡 mock 的精髓：把"不可控的外部依赖"（网络、API、时间）换成"可控的假货"，这样测试**快、稳、不花钱、不看网络脸色**。

---

## 六、工程化：让项目像个"作品"

一个能交付的科研项目，不只是能跑的 `.py`，还要：

- **`README`**：别人（和三个月后的你）怎么用它。
- **`.env` + `.env.example`**：Key 放 `.env`（**绝不进 Git**），给个 `.env.example` 模板告诉别人要配什么。
- **`.gitignore`**：把生成物（`*.pdf`、`report.md`、`downloads/`、`__pycache__`）挡在版本库外，只提交源码。
- **Git 提交**：`git add` → `git commit`，给你的作品存档、可回溯。

这些不是"额外负担"，而是让你的科研**可复现、可协作、可传承**的基础设施。

---

## 常见错误与排查

| 报错 / 现象 | 原因 | 怎么修 |
|---|---|---|
| `ModuleNotFoundError: No module named 'search'` | 没在 capstone 目录里跑，裸模块名找不到 | 从 `lessons/lesson14_capstone/` 目录运行，或用文档给的完整命令 |
| 检索失败退出 | 网络不通 / NCBI 限流 | 检查网络；稍后重试；参考第 08 集加 email/sleep |
| 报告里全是"未配置 API Key" | 没配 `.env` 或 Key 无效 | 正常降级行为；配好 `OPENAI_API_KEY` 即可出总结 |
| 某篇标注"下载/提取失败" | 该篇无开放全文 / PDF 异常 | 正常降级，其余照常；这正是分层降级的价值 |
| 测试报 `fixture not found` | pytest 版本或路径问题 | 从项目根目录跑 `uv run pytest lessons/lesson14_capstone/tests -q` |

---

## 课后练习 · 学生可拓展方向（加分项）

1. **网页化**：把报告做成 Streamlit 网页（复用第 07 集），输入关键词点按钮出报告。
2. **排序去重**：报告按年份 / 相关性排序，PMID 去重。
3. **真 RAG**：接入向量嵌入（sentence-transformers 或 embedding API）升级第 11 集的检索，做成"问答你的文献库"。
4. **导出格式**：报告同时导出 PDF / Word（提示：`markdown` + `weasyprint` 或 `python-docx`）。
5. **AI 协作题**：用 opencode 给 `process_one` 加一个"并发下载"版本（`concurrent.futures`），并解释为什么要控制并发数（NCBI 礼仪）。

> 参考起点见现有 5 个模块源码；扩展时**先跑测试确认没改坏，再加新测试**。

---

## 用 opencode 迭代的示范

真实项目不是一次写成的，是**迭代**出来的。让 AI 当你的结对搭子：

```bash
opencode
# 好的提问姿势（给上下文、分步骤、要解释）：
# "这是我的 research_assistant.py [粘贴]。帮我扩展成：检索后自动下载前 3 篇
#  开放获取 PDF，提取正文，调用 LLM 生成中文摘要，写入 report.md。
#  请分步实现，每步解释为什么这么写，并为新功能补一个 pytest 测试。"
```

**AI 结对三原则（还记得吗）**：先自己读报错 → 让它解释而不只给答案 → 不懂的代码不要跑。

---

## 🔬 科研视角：自动化的边界与责任

- **自动化提效，但不替代判断**：AI 生成的摘要**可能有幻觉**，纳入综述前**必须核对原文**。工具帮你筛选和初读，最终的学术判断永远是你的。
- **可复现性**：把检索式、日期、工具版本、prompt 都记录进报告或代码，这样半年后你（或审稿人）能复现同样的结果。
- **合规红线**：只下载开放获取（OA）文献；受版权保护的全文走正规渠道；**真实患者数据绝不喂给在线大模型**（脱敏、去标识化、过伦理审查）。
- **学术诚信**：用 AI 辅助写作 / 分析需按期刊要求**声明**；绝不能用 LLM 编造数据、结果或参考文献。

---

## 术语卡

- **Pipeline（流水线）**：多个处理步骤串联，前一步输出即后一步输入。
- **模块化（modularity）**：把系统拆成职责单一、可独立测试/复用的模块。
- **优雅降级（graceful degradation）**：部分失败时退而求其次继续出结果，而非整体崩溃。
- **mock / monkeypatch**：测试中把外部依赖替换成可控假货。
- **CLI（命令行接口）**：通过命令行参数驱动程序的入口。

---

## 结业寄语

两周前你怕代码，现在代码怕你。

你已经拥有一整套"科研 + 日常"的自动化工具：算指标、洗数据、出图表、建看板、检索文献、抠 PDF、调大模型、做 RAG、训模型、评模型，最后把它们编排成一个端到端的助手。更重要的是，你学会了**用 AI 当搭子持续迭代**。

记住那句正经话：**工具替你省时间、少犯错，是为了让你把精力留给真正需要"人"的临床判断和科研思考。工具再香，医生还是你。**

下课。🎓
