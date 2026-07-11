"""第 10 课 课后练习 · 参考答案（练习 1–4）。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson10_llm/exercises_solution.py

★ 需要在项目根目录配好 .env（cp .env.example .env，填 OPENAI_API_KEY）。
  但**没配 Key 也能跑**：会优雅降级，打印各题的 prompt 设计思路，不崩溃。

覆盖练习：
  1. 把总结控制在 100 字以内（用约束控制输出长度）
  2. 提取研究方法与样本量（结构化 JSON 输出）
  3. 对比 temperature=0 与 =1 的输出差异
  4. 面向患者 vs 面向医生的不同 prompt（同一内容，不同受众）
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
PLACEHOLDER_KEYS = {"", "sk-demo", "sk-你的key", "sk-xxx", "your-api-key"}

# 脱敏的公开摘要，不含任何真实患者隐私
ABSTRACT = """
Background: Machine learning models have shown promise in predicting
cardiovascular risk. We developed a gradient boosting model using routine
clinical variables to estimate 10-year risk of major adverse cardiac events.
Methods: We retrospectively enrolled 1,024 adults (mean age 58) and trained
the model with 5-fold cross-validation. Results: The model achieved an AUC
of 0.83 (95% CI 0.79-0.87), outperforming the traditional risk score.
"""


def get_api_key() -> str | None:
    """读取并校验 Key；占位符或空返回 None，触发降级。"""
    key = os.getenv("OPENAI_API_KEY", "").strip()
    return None if key in PLACEHOLDER_KEYS else key


def build_client(api_key: str) -> OpenAI:
    """封装 client 初始化，支持 base_url 兼容各家接口。"""
    return OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL") or None)


def ask(client: OpenAI, messages: list[dict], temperature: float = 0.3) -> str:
    """发一轮对话，异常统一兜底为中文提示，绝不 traceback。"""
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content or "（模型返回了空内容）"
    except Exception as exc:  # noqa: BLE001 —— 教学脚本统一兜底
        return (
            f"⚠️ 调用失败：{type(exc).__name__}: {exc}\n"
            "   排查：Key 无效(401)/余额不足/base_url 错/模型名错/超时/代理。"
        )


# ---------------------------------------------------------------------------
# 练习 1：把总结控制在 100 字以内
# ---------------------------------------------------------------------------
def exercise1_limit_100() -> list[dict]:
    """约束输出长度：在 prompt 里明确“不超过 100 字”。

    小贴士：字数约束靠 prompt 是“软约束”，模型偶尔会超一点；
    真要硬限制可再截断，或用 max_tokens 兜底（token≈字，非严格等长）。
    """
    return [
        {"role": "system", "content": "你是临床科研助手，回答精炼。"},
        {
            "role": "user",
            "content": (
                "用**不超过 100 字**的一段话总结下面摘要，面向临床医生，"
                "只保留最关键的结论：\n"
                f"{ABSTRACT}"
            ),
        },
    ]


# ---------------------------------------------------------------------------
# 练习 2：提取研究方法与样本量（结构化）
# ---------------------------------------------------------------------------
def exercise2_extract_method() -> list[dict]:
    """结构化抽取：限定 JSON 键，方便后续程序解析。"""
    return [
        {"role": "system", "content": "你是医学文献抽取器，只输出 JSON，不要多余文字。"},
        {
            "role": "user",
            "content": (
                "从摘要中提取「研究方法」与「样本量」，严格输出 JSON："
                '{"method": "...", "sample_size": ...}，找不到填 null：\n'
                f"{ABSTRACT}"
            ),
        },
    ]


# ---------------------------------------------------------------------------
# 练习 4：面向患者 vs 面向医生
# ---------------------------------------------------------------------------
def exercise4_patient_vs_doctor() -> tuple[list[dict], list[dict]]:
    """同一内容，两种受众：改的是 prompt 里的“角色 + 用词约束”。"""
    for_patient = [
        {"role": "system", "content": "你面向没有医学背景的患者，用大白话，避免专业术语。"},
        {"role": "user", "content": f"用患者能听懂的话，简单说明这项研究做了什么、结论是什么：\n{ABSTRACT}"},
    ]
    for_doctor = [
        {"role": "system", "content": "你面向临床医生，可用专业术语，关注方法学与效能指标。"},
        {"role": "user", "content": f"面向临床医生总结这项研究的设计、样本量与 AUC 等关键指标：\n{ABSTRACT}"},
    ]
    return for_patient, for_doctor


def run_all(client: OpenAI) -> None:
    """有 Key：真调用，逐题打印结果。"""
    print("=== 练习1：总结控制在 100 字以内 ===")
    print(ask(client, exercise1_limit_100(), temperature=0.3), "\n")

    print("=== 练习2：提取研究方法与样本量（结构化 JSON）===")
    print(ask(client, exercise2_extract_method(), temperature=0.0), "\n")

    print("=== 练习3：对比 temperature=0 与 =1 ===")
    prompt = [
        {"role": "system", "content": "你是临床科研助手。"},
        {"role": "user", "content": f"给这项研究起一个吸引人的中文标题：\n{ABSTRACT}"},
    ]
    print("  [temperature=0，确定、每次几乎一样]")
    print("  ", ask(client, prompt, temperature=0.0))
    print("  [temperature=1，发散、每次可能不同]")
    print("  ", ask(client, prompt, temperature=1.0), "\n")

    print("=== 练习4：面向患者 vs 面向医生 ===")
    for_patient, for_doctor = exercise4_patient_vs_doctor()
    print("  【面向患者】", ask(client, for_patient, temperature=0.3))
    print("  【面向医生】", ask(client, for_doctor, temperature=0.3))


def print_degraded_notice() -> None:
    """无 Key：展示各题 prompt 设计思路，不真调用。"""
    print("=" * 60)
    print("未检测到有效的 OPENAI_API_KEY，跳过实际调用，仅展示各题 prompt 设计。")
    print("配置 Key 后重跑即可看到真实回复。")
    print("=" * 60)

    def show(title: str, messages: list[dict]) -> None:
        print(f"\n----- {title} -----")
        for msg in messages:
            content = " ".join(msg["content"].split())
            if len(content) > 120:
                content = content[:120] + "…"
            print(f"  [{msg['role']}] {content}")

    show("练习1：不超过 100 字总结", exercise1_limit_100())
    show("练习2：结构化提取方法与样本量", exercise2_extract_method())
    print("\n----- 练习3：对比 temperature（同一 prompt 跑两次）-----")
    print("  思路：temperature=0 输出稳定（适合翻译/提取）；=1 更发散（适合起标题/头脑风暴）。")
    for_patient, for_doctor = exercise4_patient_vs_doctor()
    show("练习4-A：面向患者", for_patient)
    show("练习4-B：面向医生", for_doctor)
    print("\n提示：cp .env.example .env，填入 OPENAI_API_KEY 后再次运行。")


def main() -> None:
    api_key = get_api_key()
    if api_key is None:
        print_degraded_notice()
        return
    run_all(build_client(api_key))


if __name__ == "__main__":
    main()
