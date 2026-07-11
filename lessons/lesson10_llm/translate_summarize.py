"""第 10 课：调用大模型 —— 翻译英文摘要 + 生成中文要点。

运行： uv run python lessons/lesson10_llm/translate_summarize.py

先在项目根目录准备 .env：
    cp .env.example .env    # 然后填入你的 OPENAI_API_KEY
可选：OPENAI_BASE_URL（国产/自建 OpenAI 兼容接口）、OPENAI_MODEL。

★ 本脚本的核心设计：**无 API Key 也能跑通**。
  没配置有效 Key 时，不真调用、不崩溃，而是打印清晰中文提示，
  并把"本该发给模型的 messages"展示出来，让你先看懂流程再花钱。
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

# 读取项目根目录的 .env，把里面的 OPENAI_* 灌进环境变量
load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# 占位/示例 Key 集合：命中其一即视为"没有真正配置 Key"
PLACEHOLDER_KEYS = {"", "sk-demo", "sk-你的key", "sk-xxx", "your-api-key"}

# 一段脱敏的公开摘要（不含任何真实患者隐私信息）
ABSTRACT = """
Background: Machine learning models have shown promise in predicting
cardiovascular risk. We developed a gradient boosting model using routine
clinical variables to estimate 10-year risk of major adverse cardiac events.
Methods: We retrospectively enrolled 1,024 adults (mean age 58) and trained
the model with 5-fold cross-validation. Results: The model achieved an AUC
of 0.83 (95% CI 0.79-0.87), outperforming the traditional risk score.
"""


def get_api_key() -> str | None:
    """读取并校验 API Key。

    返回有效 Key 字符串；若未配置或是占位符，返回 None（供上层优雅降级）。
    """
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if key in PLACEHOLDER_KEYS:
        return None
    return key


def build_client(api_key: str) -> OpenAI:
    """封装 client 初始化：把 Key 与可选的 base_url 一并传入。

    base_url 为空时走 OpenAI 官方地址；填了就走国产/自建的兼容接口。
    """
    return OpenAI(
        api_key=api_key,
        base_url=os.getenv("OPENAI_BASE_URL") or None,
    )


def ask(client: OpenAI, messages: list[dict], temperature: float = 0.3) -> str:
    """向模型发一轮对话，返回文本回复。

    - messages：chat completions 协议的消息列表（system/user 角色）。
    - temperature：0 最确定（翻译/提取首选），越高越发散（头脑风暴用）。
    全程 try/except，网络/认证异常都给出中文提示，绝不让脚本 traceback 崩掉。
    """
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content or "（模型返回了空内容）"
    except Exception as exc:  # noqa: BLE001 —— 教学脚本，统一兜底友好提示
        return (
            f"⚠️ 调用失败：{type(exc).__name__}: {exc}\n"
            "   常见原因：Key 无效(401)、余额不足、base_url 写错、模型名不对、超时或代理问题。"
        )


def demo_messages() -> list[tuple[str, list[dict]]]:
    """构造本课要演示的三组 messages（任务名, 消息列表）。

    集中在这里，方便"无 Key 降级"时把它们原样打印给你看。
    """
    # ① 翻译：system 定角色，user 给任务 + 原文
    translate = [
        {"role": "system", "content": "你是一名严谨的医学翻译，只输出通顺、准确的中文，不添加解释。"},
        {"role": "user", "content": f"把下面的医学英文摘要翻译成中文：\n{ABSTRACT}"},
    ]

    # ② 三条要点：明确任务 + 格式 + 受众（Prompt 工程：角色/任务/格式/约束齐全）
    summarize = [
        {"role": "system", "content": "你是一名临床医生的科研助手，回答简洁、抓重点。"},
        {
            "role": "user",
            "content": (
                "请用**恰好 3 条**要点总结下面这段摘要，面向临床医生，"
                "每条不超过 30 字，用「1. 2. 3.」编号：\n"
                f"{ABSTRACT}"
            ),
        },
    ]

    # ③ 结构化提取：让模型只输出方法与样本量，且限定 JSON 键（结构化输出思路）
    extract = [
        {"role": "system", "content": "你是医学文献信息抽取器，只输出 JSON，不要多余文字。"},
        {
            "role": "user",
            "content": (
                "从下面摘要中提取「研究方法」和「样本量」，"
                '严格按 JSON 输出：{"method": "...", "sample_size": ...}。\n'
                "找不到就填 null。\n"
                f"{ABSTRACT}"
            ),
        },
    ]

    return [
        ("中文翻译（temperature=0，追求确定）", translate),
        ("三条要点（面向临床医生）", summarize),
        ("结构化提取：研究方法 + 样本量（JSON）", extract),
    ]


def print_degraded_notice(tasks: list[tuple[str, list[dict]]]) -> None:
    """无有效 Key 时的优雅降级：打印提示 + 展示会发送的 messages。"""
    print("=" * 60)
    print("未检测到有效的 OPENAI_API_KEY，跳过实际调用。")
    print("以下为“本该发给大模型的请求内容”，供你先理解流程：")
    print("（配置 Key 后重跑，即可看到真实回复）")
    print("=" * 60)
    for name, messages in tasks:
        print(f"\n----- 任务：{name} -----")
        for msg in messages:
            role = msg["role"]
            # 内容可能很长，展示时压成单行、必要时截断，避免刷屏
            content = " ".join(msg["content"].split())
            if len(content) > 120:
                content = content[:120] + "…"
            print(f"  [{role}] {content}")
    print("\n提示：cp .env.example .env，填入 OPENAI_API_KEY 后再次运行本脚本。")


def run_with_key(api_key: str, tasks: list[tuple[str, list[dict]]]) -> None:
    """有有效 Key 时：真正调用模型，逐个任务打印结果。"""
    client = build_client(api_key)
    print(f"已连接模型：{MODEL}（base_url={os.getenv('OPENAI_BASE_URL') or '官方默认'}）\n")
    # 翻译/提取用 temperature=0（更确定），要点用 0.3（略活泼）
    temps = [0.0, 0.3, 0.0]
    for (name, messages), temp in zip(tasks, temps):
        print(f"=== {name} ===")
        print(ask(client, messages, temperature=temp))
        print()


def main() -> None:
    tasks = demo_messages()
    api_key = get_api_key()
    if api_key is None:
        print_degraded_notice(tasks)
        return
    run_with_key(api_key, tasks)


if __name__ == "__main__":
    main()
