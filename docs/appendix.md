# 附录《终端与 Git 保命手册》

> 🎯 **本篇痛点**：教程里一句"打开终端敲命令"，你却卡在"终端在哪、cd 是啥、代码写崩了怎么救"。
> 🏆 **通关奖励**：会用终端在电脑里"走路"，会用 Git 给代码"存档 / 读档"，会把代码传到 GitHub 云备份。

## 剧情
小雨照着教程敲 `uv run python xxx.py`，终端回她一句 `no such file or directory`。
她盯着屏幕：“文件明明在啊？” 学姐瞄了一眼："你人都不在那个科室（目录），当然找不到病人（文件）。"

---

## 一、终端（bash / zsh）：在电脑里"走路"

终端就是用**打字**代替**鼠标双击**。macOS 默认是 `zsh`，Linux 常是 `bash`，命令基本通用。

### 核心概念（人话版）
- **当前目录** = 你现在"站"在哪个文件夹里。命令默认都对当前目录生效。
- **路径** = 文件的"门牌号"。`/` 开头是绝对地址（从根目录算起），否则是相对当前位置。

### 保命 10 条命令
```bash
pwd                     # "我在哪？" 打印当前目录（print working directory）
ls                      # "这儿有啥？" 列出当前目录的文件
ls -la                  # 列详细信息，连隐藏文件（.env、.git）也显示
cd lessons              # "走进" lessons 目录
cd ..                   # "退一步" 回到上级目录
cd ~                    # 回到你的用户主目录（家）
cd -                    # 回到上一个待过的目录（后悔药）

cat README.md           # 把文件内容打印出来看看
mkdir notes             # 新建一个 notes 文件夹
cp a.py b.py            # 复制 a.py 为 b.py（copy）
mv a.py notes/          # 把 a.py 移动进 notes/（move，也用来改名）
rm b.py                 # 删除 b.py（⚠️ 没有回收站，删了就没了）
```

### 三个不加班的小技巧
- **Tab 补全**：打一半按 `Tab`，终端帮你补全文件名/目录名，又快又不打错。
- **↑ 上箭头**：翻出刚才敲过的命令，改一改再回车，别重复劳动。
- **`Ctrl + C`**：程序卡住 / 跑飞了，按它强制停下（比如 Streamlit 想退出时）。

### 最常见的坑
> `no such file or directory` = 90% 是你**站错目录**了。
> 先 `pwd` 看自己在哪，再 `ls` 看文件在不在，别急着怀疑代码。

---

## 二、Git：给代码"存档 / 读档"

写论文你会存 `终版.doc`、`终版2.doc`、`真的终版.doc`……Git 就是专业的"存档系统"，
每次存档叫一次 **commit**，还能随时"读档"回到任意一版。

### 核心概念（人话版）
- **仓库（repository / repo）** = 一个被 Git 管起来的项目文件夹。
- **commit** = 一次存档，附带一句"这次改了啥"的说明。
- **三个区**：改了但没登记（工作区）→ `git add` 登记（暂存区）→ `git commit` 正式存档。

### 保命流程
```bash
git init                       # 把当前文件夹变成 Git 仓库（只需一次）
git status                     # "现在什么情况？" 看哪些文件改了 —— 最常用！

git add clean.py               # 把 clean.py 加入这次存档
git add .                      # 把所有改动都加入（. 表示当前目录全部）

git commit -m "修好年龄异常值的清洗逻辑"   # 正式存档，-m 后面是说明

git log --oneline              # 看历史存档记录（一行一条）
git diff                       # 看"改了啥"（还没 add 的改动）
```

### 后悔药（读档）
```bash
git restore clean.py           # 放弃 clean.py 还没存档的改动，还原到上一版
git restore --staged clean.py  # 把误 add 的文件撤出暂存区（改动还在）
```

> 💡 **commit 说明怎么写**：写"改了什么、为什么"，别写 "update"、"fix bug" 这种废话。
> 三个月后的你会感谢现在认真写说明的你。

### 和本课的关系
项目根目录有个 `.gitignore` 文件，里面列了**不该存档**的东西：
`.env`（你的 API Key！）、`.venv/`、生成的图片/报告等。
🚨 **`.env` 绝对不要 commit**——里面是密钥，传上去等于把家门钥匙贴朋友圈。

---

## 三、GitHub：把代码放到"云端"

Git 管的是**你电脑本地**的存档；GitHub 是存代码的**云端网站**，
作用：① 云备份，电脑丢了代码还在；② 分享给别人 / 团队协作；③ 展示你的作品。

### 概念对应
- **本地仓库** = 你电脑上的项目。
- **远程仓库（remote）** = GitHub 上对应的那份，默认代号 `origin`。
- **push** = 把本地存档"上传"到云端；**pull** = 把云端的新改动"下载"回本地。

### 首次把项目传上去
```bash
# 1. 先在 GitHub 网站点 "New repository" 建一个空仓库，复制它给的地址

# 2. 关联远程仓库（把地址换成你自己的）
git remote add origin https://github.com/你的用户名/med-python-course.git

# 3. 上传（第一次带 -u 记住关系，以后只需 git push）
git push -u origin main
```

### 日常协作三连
```bash
git pull                       # 干活前先拉一下，同步别人的最新改动
# ...改代码、git add、git commit...
git push                       # 把自己的存档推上云端
```

### 下载别人的项目
```bash
git clone https://github.com/xxx/yyy.git   # 把整个远程仓库"克隆"到本地
```

> 💡 **认证**：GitHub 现在不让用账号密码 push 了，需要 **Personal Access Token** 或 **SSH key**。
> 第一次配置卡住很正常，把报错原样发给 opencode，让它一步步带你配。

---

## 课后练习
1. 打开终端，用 `pwd` / `ls` / `cd` 走进本课程目录，再用 `ls -la` 找出 `.gitignore` 文件。
2. 随便改一个 lesson 脚本里的一句 `print`，依次跑 `git status` → `git diff` → `git restore`，观察改动被还原。
3. 在 GitHub 注册账号，建一个空仓库，把本课程 push 上去（记得先确认 `.env` 不在里面！）。
4. 问 opencode：“`git add` 和 `git commit` 到底有什么区别？为什么要分两步？”

## 彩蛋
Git 的作者是 Linus Torvalds（也是 Linux 之父），他给项目取名 "git" ——
在英式英语俚语里是"讨厌鬼"的意思。他说：“我写的软件都以自己命名。” —— 傲娇，也是一种生产力。
