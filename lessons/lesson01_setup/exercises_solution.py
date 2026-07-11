"""第 01 课 课后练习 · 参考答案（练习 1-4；第 5 题是 AI 协作题，无需代码）。

请先自己动手，再来对答案！
运行： uv run python lessons/lesson01_setup/exercises_solution.py
"""

import platform
import sys
from importlib import metadata


# ---------------------------------------------------------------------------
# 练习 1：在打招呼时，多打印你的专业和年级
# ---------------------------------------------------------------------------
def greet(name: str, major: str, grade: str) -> str:
    """返回一句自我介绍。用函数封装，方便到处复用。"""
    return f"你好，我是{grade}的{name}，专业是{major} 🩺"


# ---------------------------------------------------------------------------
# 练习 2：用 rich 美化输出；若未安装 rich，则优雅降级为普通 print
#   —— 缺库不崩溃，是"防御式编程"的第一课
# ---------------------------------------------------------------------------
def fancy_print(text: str) -> None:
    """能用 rich 就用彩色面板；没装 rich 就退回普通打印，并给出安装提示。"""
    try:
        from rich import print as rprint
        from rich.panel import Panel

        rprint(Panel.fit(text, title="医学生 Python", border_style="cyan"))
    except ImportError:
        # 降级路径：给出友好提示，而不是抛 ModuleNotFoundError
        print(f"[普通模式] {text}")
        print("  提示：运行 `uv add rich` 安装后可看到彩色效果。")


# ---------------------------------------------------------------------------
# 练习 3：检查并打印当前是否运行在虚拟环境中
#   原理：装了虚拟环境后，sys.prefix（当前环境根目录）会
#         不同于 sys.base_prefix（系统 Python 根目录）。
# ---------------------------------------------------------------------------
def in_virtualenv() -> bool:
    """在虚拟环境中返回 True，否则 False。"""
    return sys.prefix != sys.base_prefix


# ---------------------------------------------------------------------------
# 练习 4：写一个函数，返回一份"环境体检报告"字符串
#   —— 返回字符串而不是直接 print，这样报告能被复用（写文件、发给 AI 等）
# ---------------------------------------------------------------------------
def env_report() -> str:
    """收集环境信息，拼成一份多行报告字符串并返回。"""

    def lib_version(pkg: str) -> str:
        try:
            return metadata.version(pkg)
        except metadata.PackageNotFoundError:
            return "未安装"

    lines = [
        "===== 环境体检报告 =====",
        f"Python 版本 ：{sys.version.split()[0]}",
        f"操作系统   ：{platform.system()} {platform.release()}",
        f"是否虚拟环境：{'是 ✅' if in_virtualenv() else '否 ⚠️（建议用 uv run）'}",
        f"pandas     ：{lib_version('pandas')}",
        f"numpy      ：{lib_version('numpy')}",
        "========================",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print("=== 练习1：带专业年级的自我介绍 ===")
    print(greet("小雨", "临床医学", "大三"))

    print("\n=== 练习2：rich 美化（缺库自动降级）===")
    fancy_print("环境配好，人生开挂！")

    print("\n=== 练习3：是否在虚拟环境中 ===")
    print(f"当前是否在虚拟环境：{in_virtualenv()}")

    print("\n=== 练习4：环境体检报告 ===")
    print(env_report())
