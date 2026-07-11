"""第 01 课：环境搭建 —— 你的第一个 Python 程序。
运行： uv run python lessons/lesson01_setup/hello.py
"""


def main() -> None:
    name = input("你叫什么名字？ ") or "同学"
    print(f"你好，{name}！欢迎来到医学生 Python 实践课 🩺")
    print("Python 版本检查：")
    import sys
    print(sys.version)


if __name__ == "__main__":
    main()
