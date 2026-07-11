"""第 11 课 · 课后练习参考答案（练习 1–4）。

练习 1：把自己整理的笔记放进 CHUNKS，试试问答。
练习 2：改 k 值（top-k），观察检索结果变化。
练习 3：加相似度阈值过滤，把不相关的段落丢掉。
练习 4：比较「有 RAG」与「无 RAG」两种 prompt 的差别。

无 API Key 也能跑：检索/prompt 拼接始终工作，生成部分优雅降级。
运行： uv run python lessons/lesson11_rag/exercises_solution.py
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()


# ---------------------------------------------------------------------------
# 练习 1：放入「你自己的笔记」作为知识库
# 真实用法：把综述/指南/PDF 切成一段段短文本，塞进这个列表。
# ---------------------------------------------------------------------------
MY_NOTES = [
    "笔记：二甲双胍禁用于 eGFR < 30 的重度肾功能不全患者，有乳酸酸中毒风险。",
    "笔记：SGLT2 抑制剂可能增加泌尿生殖道感染风险，用药前需向患者交代。",
    "笔记：GLP-1 受体激动剂常见副作用是恶心、腹泻，多在用药初期、可逐渐耐受。",
    "笔记：磺脲类促泌剂降糖强但易致低血糖和体重增加，老年人慎用。",
    "笔记：DPP-4 抑制剂耐受性好、低血糖风险低，但降糖幅度相对温和。",
    "笔记：糖尿病足预防重在每日检查双足、控制血糖、选择合适鞋袜。",
    "笔记：合并心衰的糖尿病患者首选 SGLT2 抑制剂，可降低心衰住院风险。",
    "笔记：妊娠期糖尿病优先用胰岛素控制，多数口服降糖药孕期不推荐。",
]

# 中文单字分词（详见 mini_rag.py 里的说明：默认分词器对中文无效）
CN_TOKEN_PATTERN = r"[\u4e00-\u9fff]|[a-zA-Z0-9]+"


def retrieve(query: str, chunks: list[str], k: int = 2) -> list[tuple[str, float]]:
    """通用检索：返回 [(段落, 相似度), ...]，按相似度从高到低。"""
    vectorizer = TfidfVectorizer(token_pattern=CN_TOKEN_PATTERN)
    matrix = vectorizer.fit_transform(chunks + [query])
    sims = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    top_idx = sims.argsort()[::-1][:k]
    return [(chunks[i], float(sims[i])) for i in top_idx]


# ---------------------------------------------------------------------------
# 练习 3：加相似度阈值过滤
# top-k 只看「排名」，可能把不相关的也硬塞进来；阈值则看「够不够像」。
# 两者结合：先取 top-k，再把分数低于阈值的丢掉。
# ---------------------------------------------------------------------------
def retrieve_with_threshold(
    query: str, chunks: list[str], k: int = 3, threshold: float = 0.05
) -> list[tuple[str, float]]:
    """先取 top-k，再过滤掉相似度低于 threshold 的段落。"""
    candidates = retrieve(query, chunks, k=k)
    return [(chunk, score) for chunk, score in candidates if score >= threshold]


# ---------------------------------------------------------------------------
# 练习 4：比较「有 RAG」与「无 RAG」的 prompt
# ---------------------------------------------------------------------------
def prompt_with_rag(query: str, retrieved: list[tuple[str, float]]) -> str:
    """有 RAG：把检索到的资料拼进去，约束仅据资料回答（开卷考试）。"""
    context = "\n".join(f"- {chunk}" for chunk, _ in retrieved)
    return (
        "请【仅根据】以下资料回答问题，不要编造；资料不足就说「资料中未提及」。\n\n"
        f"【资料】\n{context}\n\n【问题】{query}\n\n【回答】"
    )


def prompt_without_rag(query: str) -> str:
    """无 RAG：直接问 LLM，靠它「凭记忆」回答（闭卷考试，易幻觉）。"""
    return f"请回答下面的医学问题：\n{query}"


def maybe_call_llm(prompt: str) -> str:
    """有有效 Key 才真调 LLM，否则优雅降级返回提示。"""
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("sk-demo"):
        return "（未配置有效 OPENAI_API_KEY，此处仅展示 prompt，未真正调用 LLM）"
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL"))
        resp = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:  # noqa: BLE001 —— 教学脚本：优雅提示，不崩溃
        return f"⚠️ 调用 LLM 失败（{type(exc).__name__}: {exc}）。"


if __name__ == "__main__":
    query = "合并心衰的糖尿病人首选什么降糖药？"

    print("=" * 60)
    print("练习 1：用自己的笔记作为知识库")
    print("=" * 60)
    print(f"知识库共 {len(MY_NOTES)} 段笔记。\n❓ 问题：{query}")

    print("\n" + "=" * 60)
    print("练习 2：改 k 值观察检索结果（top-k 越大，召回越多但可能越杂）")
    print("=" * 60)
    for k in (1, 2, 4):
        print(f"\n--- k = {k} ---")
        for chunk, score in retrieve(query, MY_NOTES, k=k):
            print(f"  [{score:.3f}] {chunk}")

    print("\n" + "=" * 60)
    print("练习 3：加相似度阈值过滤（threshold=0.05，丢掉不够相关的）")
    print("=" * 60)
    filtered = retrieve_with_threshold(query, MY_NOTES, k=4, threshold=0.05)
    if filtered:
        for chunk, score in filtered:
            print(f"  [{score:.3f}] {chunk}")
    else:
        print("  （没有段落达到阈值——说明知识库里可能没有相关资料）")

    print("\n" + "=" * 60)
    print("练习 4：比较「有 RAG」vs「无 RAG」的 prompt")
    print("=" * 60)
    retrieved = retrieve(query, MY_NOTES, k=2)
    print("\n【无 RAG · 闭卷，靠模型记忆，易幻觉】")
    print(prompt_without_rag(query))
    print("\n【有 RAG · 开卷，基于检索资料，更可溯源】")
    print(prompt_with_rag(query, retrieved))

    print("\n【尝试调用 LLM（有 Key 才真调）】")
    print("无 RAG 答案：", maybe_call_llm(prompt_without_rag(query)))
    print("有 RAG 答案：", maybe_call_llm(prompt_with_rag(query, retrieved)))
