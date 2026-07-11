"""科研助手 · LLM 翻译总结模块（重构自第 10 课）。
无 API Key 时优雅降级，返回占位说明。
"""
from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

DISCLAIMER = "（⚠️ 本总结由 AI 生成，需人工复核，勿作临床决策依据）"
NO_LLM_PLACEHOLDER = "未启用 LLM（未配置 OPENAI_API_KEY），仅提供检索信息。"


def summarize(text: str, client=None) -> str:
    """对文献文本做中文翻译 + 要点总结。

    - 无 OPENAI_API_KEY 且未注入 client：返回占位说明（不抛异常）。
    - 有 client（真实或 mock）：调用并附免责声明。
    """
    if client is None:
        if not os.getenv("OPENAI_API_KEY"):
            return NO_LLM_PLACEHOLDER
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"),
                        base_url=os.getenv("OPENAI_BASE_URL"))

    if not text.strip():
        return "（无可用全文/摘要文本，跳过总结）"

    prompt = (
        "请把下面的医学文献内容翻译成通顺中文，并用 3 条要点总结其研究目的、"
        f"方法与结论（面向临床医生）：\n\n{text[:3000]}"
    )
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip() + "\n\n" + DISCLAIMER
