# Git 分支与密钥安全

阶段 6 用。贯穿全程：每次推送前都要过这一页的检查。

## 一、三条原话

> 「禁止打印真实密钥，禁止将密钥提交到 Git 仓库，禁止在前端代码中暴露密钥。」
> 「GitHub仓库不需要有任何密钥信息」

具体做法：

- 读 `.env` 时不把值打印到终端，不写进任何文件、日志、报错、提交说明。往 `.env` 追加配置用命令追加，不 `cat`。
- 检查脚本只报命中数。要看位置用 `--where`，它只列文件和提交号。
- 前端构建产物里不能有密钥。前端只调自己的后端。

## 二、.gitignore 和 .env.example

`.gitignore` 至少有：

```gitignore
.env
.env.*
!.env.example
data/
提交视频/
交付/
```

- `.env.example` 只放变量名，值留空，注释说明用途。不要把它也忽略掉（审查里出现过）。
- 不写钥匙串账户名、个人用户名、本机路径的默认值。

## 三、分支策略

1. **开发和提交期**：每个项目用功能分支，例如 `feat/saig-22`。表单里的仓库链接指向 `https://github.com/<owner>/<repo>/tree/feat/saig-22`。
2. **收尾**：把功能分支 fast-forward 合并到 `main`，默认分支设为 `main`。**功能分支保留**，表单里的旧链接仍然能打开。
3. 两个分支始终指向同一个提交：每次推送同时推两个。

推送步骤：

```bash
git fetch origin
# 1. 确认是快进（不是快进就停下，先查清楚）
git merge-base --is-ancestor origin/main HEAD && echo main-ff-ok
git merge-base --is-ancestor origin/feat/saig-22 HEAD && echo branch-ff-ok
# 2. README 检查和密钥扫描，都要 OK
python3 <skill>/scripts/readme_check.py . <材料包.json> 22 --packet-dir <材料包目录> --outgoing origin/feat/saig-22
python3 <skill>/scripts/secret_scan.py . --env <本机其他项目的 .env> --words <私有词清单>
# 3. 一次推两个引用
git push origin HEAD:refs/heads/main HEAD:refs/heads/feat/saig-22
# 4. 第一次合并后设默认分支
gh repo edit <owner>/<repo> --default-branch main
```

- 不用 `--force`。确实要改写历史（清理历史里的个人信息）时，先问用户。
- 只推自己的提交。别的会话还没推送的提交，不替它推（见 [multi-session.md](multi-session.md)）。

## 四、密钥扫描

`scripts/secret_scan.py` 按下面的方法扫：

1. 读传入的 `.env` 文件，取出密钥类变量（名字含 KEY、TOKEN、SECRET、PASS、PASSWORD，值不少于 8 位；名字含 KEYCHAIN 的是钥匙串条目名，不算）。值只在内存里。
2. 在仓库当前文件（工作区已跟踪文件 + 所有本地和远端分支）里比对。
3. 在全部历史的新增行里比对（删除行不会新公开内容）。
4. 按常见格式扫：`sk-`、`ghp_`、`github_pat_`、`AKIA`、`xox`、私钥头、`nfp_`。测试里的假密钥（含 test、fake 等字样）不计入，只报个数。
5. 检查 `.env` 是否被 Git 跟踪（当前、历史）。
6. 检查钥匙串账户名是否写死；可选 `--words` 私有词清单（账户名、真实姓名），只报个数。

```bash
python3 <skill>/scripts/secret_scan.py <仓库1> <仓库2> ... \
  --env ~/projects/a/.env --env ~/projects/b/.env --words ~/私有词.txt
```

建议把本机所有项目的 `.env` 都传进来：别的项目的密钥也不该出现在这个仓库里。

结果（**没有看到 OK 就是没通过**：脚本中途报错、没有输出，都不能推送；浅克隆只有最近的历史，查全部历史要用完整克隆）：

- **FAIL**：真实密钥值、密钥格式、当前跟踪 `.env`、当前文件里的钥匙串账户名或私有词。不能推送。
- **WARN**：只在历史里出现的账户名、私有词或 `.env`。不是密钥，但带个人信息。清理要改写历史再强推，由用户决定。
- 历史里真有密钥值：立刻请用户作废并更换这把密钥，再讨论改写历史。

## 五、公开仓库前

- 改成公开前，先对全部历史跑一次 `secret_scan.py`。
- 当前文件里的个人信息先删掉、提交、推送。
- 历史里的个人信息列给用户，由用户决定是否改写历史。

## 六、不在别人的工作区里改

协调会话要改别的项目（例如统一 README）时：

```bash
# 在单独的克隆里，基于远端分支改
git clone --branch feat/saig-22 --single-branch https://github.com/<owner>/<repo>.git <临时目录>/repo
cd <临时目录>/repo
# …改文件、跑检查…
git commit -m "docs: …"
git push origin HEAD:refs/heads/feat/saig-22     # 只推自己的这个提交
```

不想克隆时，可以用临时索引在 `origin/<分支>` 上直接造提交。在对方仓库目录里运行也不会动它的工作区和暂存区：

```bash
git fetch origin
export GIT_INDEX_FILE="$(mktemp -d)/index"      # 新的空索引，不用对方的
git read-tree origin/feat/saig-22
git update-index --add --cacheinfo 100644,$(git hash-object -w <新README>),README.md
C=$(git commit-tree $(git write-tree) -p origin/feat/saig-22 -m "docs: 更新 README")
git push origin $C:refs/heads/feat/saig-22
unset GIT_INDEX_FILE
```

推完发消息告诉对方会话：改了什么、提交号，请它 `git pull --rebase`。
