"""第 10 课：调用大模型 —— 翻译英文摘要 + 生成中文要点。
运行： uv run python lessons/lesson10_llm/translate_summarize.py
需在项目根目录建 .env 文件： OPENAI_API_KEY=xxx  (可选 OPENAI_BASE_URL=...)
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "sk-demo"),
    base_url=os.getenv("OPENAI_BASE_URL"),  # 兼容国产/自建 OpenAI 协议接口
)
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

ABSTRACT = """
Background: Machine learning models have shown promise in predicting
cardiovascular risk. We developed a gradient boosting model using routine
clinical variables to estimate 10-year risk of major adverse cardiac events.
"""


def ask(prompt: str) -> str:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    return resp.choices[0].message.content


if __name__ == "__main__":
    print("=== 中文翻译 ===")
    print(ask(f"把下面的医学英文摘要翻译成通顺的中文：\n{ABSTRACT}"))
    print("\n=== 三条要点 ===")
    print(ask(f"用 3 条要点总结这段摘要，面向临床医生：\n{ABSTRACT}"))
