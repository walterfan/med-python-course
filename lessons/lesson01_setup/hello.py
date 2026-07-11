"""第 01 课：环境搭建 —— 你的第一个 Python 程序 + 环境体检。

这个脚本做两件事：
  1. 跟你打个招呼（第一个交互程序）。
  2. 打印一份"环境体检报告"：Python 版本、平台、当前目录、关键库版本。
     这份报告能帮你（和帮你的 AI 搭子）快速判断"环境到底配对了没"。

运行： uv run python lessons/lesson01_setup/hello.py
"""

import platform
import sys
from importlib import metadata
from pathlib import Path


def get_lib_version(package_name: str) -> str:
    """优雅地查询某个库的版本；没装就返回"未安装"，绝不因缺库而崩溃。

    用 importlib.metadata 查版本，比 `import pandas` 更轻——
    不用真的把库加载进来，只读它的"包装盒说明"。
    """
    try:
        return metadata.version(package_name)
    except metadata.PackageNotFoundError:
        return "未安装"


def main() -> None:
    # input(...) or "同学"：直接回车也不会卡住，兜底成"同学"
    name = input("你叫什么名字？ ") or "同学"
    print(f"\n你好，{name}！欢迎来到医学生 Python 求生指南 🩺\n")

    print("=== 环境体检报告 ===")
    # sys.version 里含换行，取第一段更干净
    print(f"Python 版本 ：{sys.version.split()[0]}")
    print(f"操作系统   ：{platform.system()} {platform.release()}")
    print(f"运行架构   ：{platform.machine()}")
    print(f"当前工作目录：{Path.cwd()}")
    print(f"解释器路径 ：{sys.executable}")

    print("\n=== 关键库版本 ===")
    for pkg in ("pandas", "numpy", "matplotlib"):
        print(f"  {pkg:<12}：{get_lib_version(pkg)}")

    print("\n体检完成，环境看起来能跑起来了 ✅")


if __name__ == "__main__":
    main()
