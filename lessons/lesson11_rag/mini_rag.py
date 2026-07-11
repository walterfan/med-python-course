"""第 11 课：文献综述助手（RAG 雏形）。
思路：把文档切块 -> 用简单的关键词/嵌入检索 -> 把相关块喂给 LLM 回答。
本示例用最朴素的 TF-IDF 检索，便于理解原理（第 14 课可升级为向量嵌入）。
运行： uv run python lessons/lesson11_rag/mini_rag.py
"""
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# 模拟从论文里切出来的段落
CHUNKS = [
    "二甲双胍是 2 型糖尿病的一线用药，通过减少肝糖输出降低血糖。",
    "SGLT2 抑制剂除降糖外还有心肾保护作用，适用于合并心衰的患者。",
    "生活方式干预（饮食+运动）是所有糖尿病管理的基石。",
    "胰岛素适用于 1 型糖尿病及口服药控制不佳的 2 型糖尿病。",
]


def retrieve(query: str, k: int = 2) -> list[str]:
    vec = TfidfVectorizer()
    mat = vec.fit_transform(CHUNKS + [query])
    sims = cosine_similarity(mat[-1], mat[:-1]).ravel()
    top = sims.argsort()[::-1][:k]
    return [CHUNKS[i] for i in top]


def answer(query: str) -> str:
    context = "\n".join(f"- {c}" for c in retrieve(query))
    prompt = f"仅根据以下资料回答问题，不要编造：\n{context}\n\n问题：{query}"
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "sk-demo"),
                    base_url=os.getenv("OPENAI_BASE_URL"))
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}])
    return resp.choices[0].message.content


if __name__ == "__main__":
    q = "合并心衰的糖尿病人用什么药好？"
    print("检索到的资料：")
    for c in retrieve(q):
        print("  ", c)
    print("\n（需配置 API Key 才能看到 LLM 生成的答案）")
    # print(answer(q))
