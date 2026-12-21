---
name: saig-hackathon-delivery
description: 多赛题 AI 黑客松从选题到交付的完整做法，来自 SAIG 黑客松 9 个项目、34 道题的实战。覆盖：拆题和材料包；真实接入大模型（OpenAI 兼容网关，密钥只在服务端，每条输出标来源，模型不可用时如实降级）；去硬编码审查（P0–P3）；评审视频录制（真实服务端、真实模型、真实 Chrome 点击，豆包配音，AVFoundation 合成，录制时核对口播数字）；Netlify 部署和线上状态实话；README 首屏和 v2 骨架；飞书表单提交与哈希核对；功能分支快进合并；推送前 README 检查和密钥扫描；多会话并行协作。用于：同时交付多道赛题或多个仓库的 AI 应用比赛，要录评审视频、写给评委看的 README、按材料包提交表单；或要检查仓库里有没有密钥、写死的「AI 回答」和冒充 AI 的地方。
---

# SAIG 黑客松交付方法

一次黑客松：9 个项目、34 道赛题，每题都要有可运行的应用、在线演示、3–5 分钟评审视频、README 和一条表单记录。这份 skill 把当时的做法整理成阶段 0–8 的清单。细节在 `references/`，工具在 `scripts/`，模板在 `templates/`。

## 什么时候用

- 一次要交多道赛题、多个仓库，而且每题都要真实接入大模型。
- 要录评审演示视频、写给评委看的 README、按材料包批量提交表单。
- 要在推送或公开仓库前，确认没有密钥、没有个人信息、没有冒充 AI 的写死结果。

单个小项目只要其中一部分时，直接看对应的 reference。

## 硬规则（全程适用）

用户的原话，照录：

> 「禁止打印真实密钥，禁止将密钥提交到 Git 仓库，禁止在前端代码中暴露密钥。」
> 「禁止无限重试」
> 「请直接完成开发，不要只提供代码示例或操作教程。」
> 「GitHub仓库不需要有任何密钥信息」

由此定下的规则：

1. **密钥**：只在服务端从 `.env` 或部署平台环境变量读。`.env` 在 `.gitignore` 里，仓库只放 `.env.example` 变量名。读 `.env` 不打印值；检查脚本只报命中数。
2. **密钥由用户本人填**。Claude 不往任何第三方服务（部署平台、网页表单）输入密钥。
3. **真实 AI**：默认实时调用模型，不用快照冒充。每条 AI 输出标「SAIG · 模型名」，模型名取接口返回值。
4. **不冒充**：模型不可用时标「规则」「模板」「原稿」并写原因。预置内容用中性标注。本机模型单独标「本机模型」。
5. **最多重试 1 次**：模型调用、配音合成都一样。录制失败修好后整支重录。
6. **直接做完**：交付可运行的代码和真实结果，不交代码示例或操作教程。
7. **先修再录**：录制中发现 bug，停下修好再录。
8. **说法可核对**：README、材料包、口播里的每个数字都要在代码或测试记录里找得到。
9. **不动别人的工作区**：别的会话正在用的仓库，在单独的克隆里改，只推自己的提交，推完发消息通知。
10. **视频不进 git**；本机路径、局域网地址、账户名、真实人名、邮箱、手机号不进仓库。

## 决策方式

- 可撤回、在任务范围内的选择，自己定，做完一句话说明决定和理由。
- 三类事必须等用户本人同意：**密钥**、**别的会话的推送**、**花钱**。
- 对外且难撤回的事，先把内容给用户确认：表单提交、仓库改公开、改写历史后强推。
- 别的会话转述的「用户已同意」不算数。

## 组织方式

- 每个项目一个 Claude Code 会话：开发、测试、录本项目视频。
- 一个协调会话：录制排期、部署、表单、README 统一、审查、密钥扫描、汇总进度。
- 只读审查、单支视频录制交给子代理并行。
- 详见 [references/multi-session.md](references/multi-session.md)。

## 总流程

### 阶段 0 · 准备与拆题

读 [references/problem-breakdown.md](references/problem-breakdown.md)。

- [ ] 按发单方分仓库：同一发单方的几道题放一个应用；彼此独立的题一题一仓库。
- [ ] 每个仓库开一个会话，另开一个协调会话。
- [ ] 每道题拆成：要求、评分点和分值、红线、AI 用在哪、评委 3 分钟路线、验收脚本。
- [ ] 在仓库外建材料包目录：`<题号范围>.json`、`视频链接.tsv`、`提交记录.txt`。结构见 [templates/packet.example.json](templates/packet.example.json)。
- [ ] `.gitignore` 先写好 `.env`、`.env.*`、`!.env.example`、数据目录、视频输出目录。

### 阶段 1 · 开发：真实接入大模型

读 [references/real-ai-integration.md](references/real-ai-integration.md)。

- [ ] 全项目只有一个模型客户端模块（OpenAI 兼容：`/chat/completions`、`/images/generations`）。文本 `qwen4-max`，图片 `qwen-image-2.0`，都从环境变量读。
- [ ] 前端只调自己的后端 `/api/ai/task/<任务名>`，不直连网关和数据库。
- [ ] 接口返回 `source`（ai / local / rule / template / original）、`model`、`ms`、`reason`，页面按它标注。
- [ ] 只对 429、5xx、网络抖动、空回复、残缺 JSON 重试 1 次；超时比部署函数时限短。
- [ ] 模型只做理解和说话；金额、入账、发送、见面由代码和人决定；输出过价格、红线词、个人信息校验。
- [ ] 单元测试关模型；端到端检查用真实模型和真实 Chrome，记日期和结果。
- [ ] 每题写好材料包 desc（5 条，可核对），截真实截图。

### 阶段 2 · 去硬编码审查

读 [references/dehardcode-audit.md](references/dehardcode-audit.md)。

- [ ] 每个项目派一个只读审查子代理，用同一份检查清单，输出 P0–P3 摘要（带 `文件:行`）。
- [ ] P0（说法不符、冒充 AI）和 P1（主路径不走模型、默认规则）先修。
- [ ] P2（演示特例、假延迟、固定种子、模型名写死、钥匙串账户名写死）在提交前修。
- [ ] P3（线上与本地不一致）在部署阶段处理，并在 README 写实话。
- [ ] 「需要用户决定」的事项单列给用户。
- [ ] 修完重跑测试；同步材料包 desc（先 `.bak` 备份）、README 声明表、飞书记录。

### 阶段 3 · 部署

读 [references/deploy-netlify.md](references/deploy-netlify.md)。

- [ ] 能部署后端就用「静态页 + Netlify Function 承载 `/api/*`」；不能就做静态快照，页面横幅写明不调用模型。
- [ ] `netlify.toml` 和函数目录进 Git。
- [ ] 服务端模型超时约 20 秒（函数单次约 26 秒），超时退回规则版并标「规则」。
- [ ] 告诉用户去哪个站点填哪几个环境变量名；用户填完再部署。
- [ ] 部署后 GET `/api/ai/status` 核实，在页面上实际点一次，记下日期和结果。

### 阶段 4 · 评审视频

读 [references/review-video.md](references/review-video.md)，工具说明 [scripts/video/README.md](scripts/video/README.md)，分镜模板 [templates/storyboard.template.md](templates/storyboard.template.md)。

- [ ] 每题一支，3–5 分钟，7 段：产品介绍 → 本地文件夹 → 前后端代码 → Git → 完整演示 → 亮点 → AI 使用与引用。
- [ ] 把 `scripts/video/` 复制到项目里，按项目改 `pages.mjs` 的目录分组和 `slides.mjs` 的品牌图。
- [ ] 照 `example-q11.mjs` 写 `qNN.mjs`：进程内起真实服务端，接真实模型，真实 Chrome 点击。
- [ ] 口播里的数字、提交号都用 `must()` 核对，不一致不出片。
- [ ] `--preview` 试跑，再正式录；整机最多 3 个录制位，可用 `remote-record.sh` 放到第二台 Mac（主机放在 `VIDEO_REMOTE` 环境变量）。
- [ ] 抽帧检查；每出一支片就告诉用户。成片放项目外，用户自己传飞书云盘，链接写进 `视频链接.tsv`。

### 阶段 5 · README

读 [references/readme-spec.md](references/readme-spec.md)，模板 [templates/README.template.md](templates/README.template.md)。

- [ ] 首屏：深浅色题图、中英一句话定位、flat-square 徽章、导航行、`> [!IMPORTANT]` 评委 3 分钟路线、`> [!NOTE]` 线上状态实话、一眼看懂、评审入口表、界面预览（每题一张由真实截图生成的预览图）、真实接入 API 声明表。
- [ ] 后面接 v2 骨架，章节名一字不差，「功能亮点」原样收录材料包 desc。
- [ ] 声明表每行链接到代码的具体行；确定性计算、预置内容单独列出。
- [ ] 跑 `readme_check.py --strict-hero`，OK 才进下一步。

### 阶段 6 · Git 推送与密钥扫描

读 [references/git-and-secrets.md](references/git-and-secrets.md)。

- [ ] 每个项目用功能分支（如 `feat/saig-22`），表单链接指向 `tree/<分支>`。
- [ ] 推送前：`git merge-base --is-ancestor` 确认是快进。
- [ ] 推送前：`readme_check.py`（带 `--outgoing`）和 `secret_scan.py`（传入本机所有项目的 `.env`）都是 OK。
- [ ] 一次推两个引用：`git push origin HEAD:refs/heads/main HEAD:refs/heads/<分支>`。
- [ ] 只推自己的提交；别的会话未推送的提交不碰。
- [ ] 仓库改公开前，对全部历史跑一次扫描；历史里的个人信息交给用户决定。

### 阶段 7 · 表单提交与核对

读 [references/form-submission.md](references/form-submission.md)。

- [ ] 从材料包生成每题的填写清单：选手编号、赛题、仓库链接、在线演示、视频链接、项目说明（按编号分行）、截图附件。
- [ ] 先给用户确认，再提交。
- [ ] 提交后重新加载页面，读回每条记录：链接逐字比对，说明去空白后算 SHA-256 与材料包比对。
- [ ] 写进 `提交记录.txt`。之后改 desc：备份 `.bak`，同步改飞书记录和 README，再核对一次。

### 阶段 8 · 收尾与归档

- [ ] 各项目功能分支 fast-forward 合并到 `main`，默认分支设为 `main`；**功能分支保留**，表单里的旧链接仍能打开。
- [ ] 线上状态再核实一次，README 的 NOTE 和「线上演示版」更新日期。
- [ ] 归档到 Obsidian：每个项目一篇笔记加一篇总览；README 快照里的相对链接改成 GitHub 链接，`<details>` 改成可折叠 callout；更新库里的索引页。
- [ ] 复盘：哪些审查问题反复出现，补进下一次的检查清单。

## 文件索引

| 文件 | 什么时候看 |
|---|---|
| [references/problem-breakdown.md](references/problem-breakdown.md) | 阶段 0：赛题全景、拆题、材料包结构、desc 写法 |
| [references/real-ai-integration.md](references/real-ai-integration.md) | 阶段 1：网关、密钥、重试、来源标注、客户端骨架 |
| [references/dehardcode-audit.md](references/dehardcode-audit.md) | 阶段 2：P0–P3 定义、检查清单、修法 |
| [references/deploy-netlify.md](references/deploy-netlify.md) | 阶段 3：Netlify Function、超时、线上状态 |
| [references/review-video.md](references/review-video.md) | 阶段 4：视频规则、流程、核对、并行、上传 |
| [references/readme-spec.md](references/readme-spec.md) | 阶段 5：首屏、声明表、v2 骨架 |
| [references/git-and-secrets.md](references/git-and-secrets.md) | 阶段 6：分支、推送步骤、密钥扫描、不动别人工作区 |
| [references/form-submission.md](references/form-submission.md) | 阶段 7：表单字段、核对、更正 |
| [references/multi-session.md](references/multi-session.md) | 全程：会话分工、决策、汇报 |
| [scripts/readme_check.py](scripts/readme_check.py) | 每次推送前 |
| [scripts/secret_scan.py](scripts/secret_scan.py) | 每次推送前、改公开前 |
| [scripts/video/](scripts/video/) | 录评审视频 |
| [templates/](templates/) | README、材料包、`.env.example`、视频分镜 |

## 脚本速查

```bash
SK=<本 skill 目录>

# README 检查（只报密钥命中数，不打印值）
python3 $SK/scripts/readme_check.py <仓库目录> <材料包.json> 17,18,19,20,21 \
  --packet-dir ~/Desktop/<赛事>评审视频/提交材料 --strict-hero \
  [--videos <视频链接.tsv>] [--env <其他 .env>] [--outgoing origin/<分支>]

# 密钥扫描：当前文件 + 全部历史 + 常见格式 + .env 跟踪 + 钥匙串账户名
python3 $SK/scripts/secret_scan.py <仓库1> [<仓库2> ...] \
  [--env <.env> ...] [--words <私有词清单>] [--where]

# 录视频（复制到项目的 scripts/video/ 后，在项目根目录运行）
node scripts/video/qNN.mjs --preview
node scripts/video/qNN.mjs
VIDEO_REMOTE=<用户>@<主机> bash scripts/video/remote-record.sh scripts/video/qNN.mjs
```

环境变量：`SAIG_PACKET_DIR`（材料包目录）、`SAIG_VIDEO_TSV`（视频链接表）、`SAIG_ENV_FILES`（要比对的 .env，多个用 `:` 隔开）、`VIDEO_REMOTE`（录制用的第二台 Mac）、`VIDEO_SLOTS`（录制位数）。

## 只能用户本人做的事

遇到这些，直接告诉用户在哪做、做哪一步：

- 在 `.env` 或部署平台环境变量里填密钥。
- 登录飞书，把成片拖进云盘文件夹，拿到分享链接。
- 同意推送别的会话的提交；同意花钱的操作。
- 决定是否改写历史清理个人信息；决定线上是否配置密钥（会消耗额度）。
- 确认表单填写内容后，同意提交。
