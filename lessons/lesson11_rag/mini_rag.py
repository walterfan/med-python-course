"""第 11 课：文献综述助手（RAG 雏形）。

RAG（检索增强生成）= 让 AI 开卷考试：先从资料里检索相关段落，
再让 LLM「仅根据这些资料」回答，从而大幅减少「一本正经胡说八道」的幻觉。

完整链路：文档切块(chunk) -> 向量化(TF-IDF) -> 检索(余弦相似度 top-k)
          -> 拼进 prompt 增强 -> LLM 生成答案。

本示例用最朴素的 TF-IDF 检索，便于理解原理（第 14 课再升级为向量嵌入）。
无 API Key 也能跑：检索部分始终工作，生成部分优雅降级（打印将发送的 prompt）。

运行： uv run python lessons/lesson11_rag/mini_rag.py
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()

# ---------------------------------------------------------------------------
# 一、知识库：模拟从论文/指南里切出来的段落（chunk）
# 真实场景里，这些块来自你的文献 PDF、笔记、综述——切块后逐块检索。
# ---------------------------------------------------------------------------
CHUNKS = [
    "二甲双胍是 2 型糖尿病的一线用药，通过减少肝糖输出降低血糖，且不易引起低血糖。",
    "SGLT2 抑制剂除降糖外还有心肾保护作用，尤其适用于合并心力衰竭或慢性肾病的患者。",
    "GLP-1 受体激动剂能降糖并减重，对合并肥胖或动脉粥样硬化性心血管病的患者获益明显。",
    "生活方式干预（合理饮食 + 规律运动 + 控制体重）是所有糖尿病管理的基石。",
    "胰岛素适用于 1 型糖尿病，以及口服药控制不佳或急性并发症期的 2 型糖尿病患者。",
    "糖尿病患者应定期监测糖化血红蛋白（HbA1c），一般控制目标为低于 7%，需个体化。",
    "高血压的一线降压药包括 ACEI、ARB、钙通道阻滞剂和噻嗪类利尿剂。",
    "合并糖尿病的高血压患者优先选用 ACEI 或 ARB，兼有肾脏保护、减少蛋白尿的作用。",
    "高血压患者的生活方式干预包括限盐、减重、戒烟限酒和规律有氧运动。",
    "顽固性高血压指使用 3 种及以上降压药（含利尿剂）仍未达标，需排查继发性病因。",
]

# ⚠️ 中文分词坑：TfidfVectorizer 默认按空格/英文单词切词，中文没空格会被
# 当成一个巨大的 token，导致检索全 0。这里用 token_pattern 把「每个汉字」或
# 「一串英文/数字」各当一个词（最朴素的「单字分词」），检索立刻能用。
# 第 14 课换成向量嵌入后不再需要它；更好的做法是用 jieba 分词，见课后练习。
CN_TOKEN_PATTERN = r"[\u4e00-\u9fff]|[a-zA-Z0-9]+"


def retrieve(query: str, k: int = 2) -> list[tuple[str, float]]:
    """检索：返回与 query 最相关的 k 个段落及其相似度分数。

    - 把所有 CHUNKS 和 query 一起做 TF-IDF 向量化；
    - 用余弦相似度衡量 query 与每个 chunk 的相关程度；
    - 按分数从高到低取前 k 个。
    返回 [(段落, 相似度), ...]，相似度越接近 1 越相关。
    """
    # 一次性对「所有资料 + 问题」做向量化，问题排在最后一行
    vectorizer = TfidfVectorizer(token_pattern=CN_TOKEN_PATTERN)
    matrix = vectorizer.fit_transform(CHUNKS + [query])

    # 最后一行是 query 向量，前面所有行是各 chunk 向量
    query_vec = matrix[-1]
    chunk_vecs = matrix[:-1]

    # 余弦相似度：ravel() 把结果拉平成一维数组，每个元素对应一个 chunk 的分数
    sims = cosine_similarity(query_vec, chunk_vecs).ravel()

    # argsort 默认从小到大，[::-1] 反转成从大到小，取前 k 个下标
    top_idx = sims.argsort()[::-1][:k]
    return [(CHUNKS[i], float(sims[i])) for i in top_idx]


def build_prompt(query: str, retrieved: list[tuple[str, float]]) -> str:
    """把检索结果拼进 prompt，并约束 LLM「仅根据资料回答」。"""
    context = "\n".join(f"- {chunk}" for chunk, _score in retrieved)
    return (
        "你是一名严谨的医学助手。请【仅根据】下面提供的资料回答问题，"
        "不要使用资料以外的知识，也不要编造。若资料不足以回答，请明确说"
        "「资料中未提及」。\n\n"
        f"【资料】\n{context}\n\n"
        f"【问题】{query}\n\n"
        "【回答】"
    )


def answer(query: str, k: int = 2) -> str:
    """RAG 完整链路：检索 -> 拼 prompt -> 调 LLM 生成。

    无有效 API Key 时优雅降级：不调用网络，返回检索到的资料 + 将发送的
    prompt + 提示语，让你即使没配 Key 也能看清 RAG 的每一步。
    """
    retrieved = retrieve(query, k=k)
    prompt = build_prompt(query, retrieved)

    api_key = os.getenv("OPENAI_API_KEY", "")
    # 判断是否配置了「看起来真实」的 Key：空或占位符都算未配置
    if not api_key or api_key.startswith("sk-demo"):
        lines = ["⚠️ 未检测到有效的 OPENAI_API_KEY，仅演示检索部分（不调用 LLM）。", ""]
        lines.append("检索到的资料（相似度）：")
        for chunk, score in retrieved:
            lines.append(f"  [{score:.3f}] {chunk}")
        lines.append("")
        lines.append("配置 Key 后将发送给 LLM 的完整 prompt：")
        lines.append("-" * 60)
        lines.append(prompt)
        lines.append("-" * 60)
        lines.append("👉 在项目根目录建 .env 并填入 OPENAI_API_KEY，即可看到真实答案。")
        return "\n".join(lines)

    # 有 Key 才真正调用 LLM（延迟导入，避免无 Key 时也要求网络/依赖就绪）
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL"))
        resp = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        content = resp.choices[0].message.content.strip()
        return content + "\n\n（⚠️ 本答案由 AI 基于检索资料生成，仍需人工核实，勿作临床决策依据）"
    except Exception as exc:  # noqa: BLE001 —— 教学脚本：任何异常都优雅提示，不崩溃
        return f"⚠️ 调用 LLM 失败（{type(exc).__name__}: {exc}），请检查 Key/网络/额度。"


if __name__ == "__main__":
    q = "合并心衰的糖尿病人用什么药好？"
    print(f"❓ 问题：{q}\n")

    # 第一步：检索（始终能跑，无需 Key）
    print("🔍 检索到的资料（相似度从高到低）：")
    for chunk, score in retrieve(q, k=3):
        print(f"  [{score:.3f}] {chunk}")

    # 第二步：生成（有 Key 才真调，无 Key 优雅降级演示 prompt）
    print("\n🤖 生成答案：")
    print(answer(q, k=3))
