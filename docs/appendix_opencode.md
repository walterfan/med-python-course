# 附录《opencode 保命手册：你的 AI 编程学长》

> 🎯 **本篇痛点**：报错看不懂、代码不会写、卡住了没人问——总不能每次都去骚扰师兄师姐。
> 🏆 **通关奖励**：装好 opencode，配好大模型，学会用它解释报错、写代码、改代码，像身边坐了个随叫随到的编程学长。

## 剧情
凌晨一点，小雨的 `clean.py` 又报了一串红字，师姐早睡了。她想起学长说过一句话：
"不会就问 opencode，它比我耐心，还不嫌你问得蠢。" 于是她在项目目录里敲下 `opencode`……

> 📖 [opencode](https://opencode.ai) 是一个**开源**的终端 AI 编程助手：它能看到你的代码、读懂你的报错，边解释边帮你改。本课程全程鼓励你用它当搭子。

---

## 一、安装 opencode

opencode 跑在**终端**里（不熟悉终端？先看 [`appendix.md`](appendix.md) 第一节）。选一种适合你的装法：

### 方式 A：官方脚本（macOS / Linux，最省心）
```bash
curl -fsSL https://opencode.ai/install | bash
```

### 方式 B：Homebrew（macOS / Linux）
```bash
brew install anomalyco/tap/opencode
```

### 方式 C：npm（装过 Node.js 的话）
```bash
npm install -g opencode-ai
```

### Windows 用户
推荐先装 **WSL**（Windows Subsystem for Linux），在 WSL 里按上面 Linux 的方式装，体验最顺。
详见官方文档：<https://opencode.ai/docs/windows-wsl>

### 验证装好了没
```bash
opencode --version      # 能打印版本号就说明装成功了
```

> ⚠️ 若提示 `command not found: opencode`，多半是安装目录没进 `PATH`。把报错原样复制，问一下你已有的 AI（或对照官方文档），一般重开终端就好。

---

## 二、配置大模型（给学长接上"大脑"）

opencode 本身只是"外壳"，真正干活的是背后的**大模型**。你得给它接一个 LLM 提供商。

### 最简单：用 OpenCode Zen（官方精选，新手友好）
1. 启动 opencode（见下一节），在里面输入斜杠命令：
   ```
   /connect
   ```
2. 选择 `opencode`，浏览器会打开 [opencode.ai/auth](https://opencode.ai/auth) 登录、填账单、复制 API Key。
3. 回到 opencode 把 Key 粘进去，搞定。

### 也可以用你自己的 Key
opencode 支持 OpenAI、Anthropic、以及各种 OpenAI 兼容接口（含国产/自建）。
在 `/connect` 里选对应提供商，或参考官方提供商目录：<https://opencode.ai/docs/providers>

---

### 🇨🇳 推荐：用 DeepSeek（国内医学生尤其友好）

[DeepSeek](https://platform.deepseek.com/) 是国产大模型，**便宜、访问快、无需翻墙**，代码能力也够用，很适合本课程。配置方式有两种：

#### 方式 A：`/connect` 交互式配置（最简单）
1. 去 [DeepSeek 开放平台](https://platform.deepseek.com/) 注册账号，充点额度，点 **创建 API key** 复制下来。
2. 启动 opencode，输入斜杠命令，搜索 `DeepSeek`：
   ```
   /connect
   ```
3. 把刚才的 API Key 粘进去。
4. 用 `/models` 选一个 DeepSeek 模型（如 `deepseek-chat`）：
   ```
   /models
   ```

> Key 会被安全存到 `~/.local/share/opencode/auth.json`，不会散落在你的项目里。

#### 方式 B：写进 `opencode.json`（想版本化配置时）
在**项目根目录**（或全局 `~/.config/opencode/`）建一个 `opencode.json`：
```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "deepseek": {
      "options": {
        "baseURL": "https://api.deepseek.com"
      }
    }
  }
}
```
API Key 仍然通过 `/connect` 录入，或设成环境变量（**别把 Key 写进 `opencode.json` 再提交到 Git**）：
```bash
export DEEPSEEK_API_KEY=sk-你的deepseek密钥
```
然后启动 opencode，用 `/models` 选 DeepSeek 模型即可。

> 💡 **常见坑**：`baseURL` 是 `https://api.deepseek.com`（不带 `/v1`）；若你在别处见过带 `/v1` 的写法，以你所选 SDK/提供商的要求为准，配错会报连接或 404 错误。

> 💡 **和第 10 课的关系**：第 10 课我们在 `.env` 里配 `OPENAI_API_KEY` 是给**课程脚本**用的；
> 这里给 opencode 配 Key 是给**你的 AI 搭子**用的。两者是**两回事**，各配各的。
>
> 🚨 **Key 是密钥，等于家门钥匙**：别写进代码、别 commit 上 GitHub、别发群里。

---

## 三、使用：三种最常见的姿势

### 先进项目、再启动
opencode **能看到当前目录的代码**，所以一定要先 `cd` 进项目再启动它：
```bash
cd med-python-course      # 先站到项目里
opencode                  # 再启动，它就能读到本课程的代码了
```

首次在一个项目里用，建议让它先"认识"这个项目：
```
/init
```
它会分析项目、生成一份 `AGENTS.md`（本课程已经有了，帮它更懂我们的约定）。

### 姿势 1：让它解释报错（最高频！）
把**报错**和**目标**都告诉它，别只甩一句"报错了"：
```
我运行 lesson04 的 clean.py 报错 KeyError: 'age'，
这是我的代码 [粘贴代码]，帮我解释原因并修好。
```
> 用 `@` 键可以模糊搜索项目里的文件，直接把文件塞进对话，比复制粘贴更省事。

### 姿势 2：先出方案，再动手（复杂功能用）
按 **Tab** 切到 **Plan（计划）模式**——它只给方案、不改代码。你觉得靠谱了，再按 **Tab** 切回 **Build（构建）模式** 让它动手。这样不会一上来就把你的代码改乱。

### 姿势 3：改错了？一键反悔
```
/undo      # 撤销上一次改动（可以连按多次）
/redo      # 撤销撤过头了，再恢复
```

### 几个好用的斜杠命令
| 命令 | 作用 |
|---|---|
| `/init` | 让它分析项目、生成 `AGENTS.md` |
| `/connect` | 配置 / 切换大模型提供商 |
| `/undo` `/redo` | 撤销 / 恢复改动 |
| `/share` | 生成对话分享链接（默认不公开） |

---

## 四、AI 结对编程三原则（贴在显示器上）

1. 🧠 **先自己读报错**——90% 的错误信息已经告诉你答案了，读不懂再问。
2. 🔍 **让 AI 解释，不只是给答案**——多问一句"为什么"，理解了才是你的本事。
3. ✋ **不懂的代码不要跑**——尤其涉及删文件、发网络请求、动数据库的，先搞明白它要干嘛。

> 🚨 **数据红线**：调试时**绝不要**把真实患者数据粘进对话框。用合成数据或脱敏数据复现问题。

---

## 课后练习
1. 装好 opencode，`opencode --version` 打印出版本号。
2. `cd` 进本课程目录启动 opencode，运行 `/init` 看看它怎么理解这个项目。
3. 故意把 `lessons/lesson02_syntax/bmi.py` 里的 `bp_grade` 分支顺序改乱，跑出错误结果，再让 opencode 解释"为什么分支顺序会导致这个 bug"。
4. 用 Plan 模式让它给"给 BMI 计算加身高单位校验"出个方案，读懂后再切 Build 模式让它实现。

## 彩蛋
好的 AI 搭子不会让你变笨——前提是你**问它为什么**，而不是无脑复制。
学长会毕业、会跳槽、会拉黑你；opencode 只要你还在敲 `opencode`，它就一直在。
