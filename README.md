<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="gallery/cover-dark.jpg">
  <img src="gallery/cover-light.jpg" width="900" alt="SAIG 黑客松 9 个项目的题图拼图（题图插画为 AI 生成）">
</picture>

# SAIG 黑客松作品合集

Nine projects for 34 challenges from the SAIG hackathon in Wuhan, with the playbook we used packaged as a Claude Code skill.<br>
34 道赛题、9 个项目的代码、预览图和开发方法，集中在一个仓库里

![赛题](https://img.shields.io/badge/%E8%B5%9B%E9%A2%98-34%20%E9%81%93-1d4ed8?style=flat-square)
![项目](https://img.shields.io/badge/%E9%A1%B9%E7%9B%AE-9%20%E4%B8%AA-0f766e?style=flat-square)
[![SAIG](https://img.shields.io/badge/SAIG-%E7%9C%9F%E5%AE%9E%E6%8E%A5%E5%85%A5-2ea44f?style=flat-square)](#一眼看懂)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-d97757?style=flat-square)](#开发方法-skill)
[![仓库](https://img.shields.io/badge/%E4%BB%93%E5%BA%93-%E4%B8%8D%E5%90%AB%E5%AF%86%E9%92%A5-lightgrey?style=flat-square)](#安全与隐私)
[![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

[9 个项目](#9-个项目) · [34 题总表](#34-题总表) · [界面预览](#界面预览) · [开发方法 skill](#开发方法-skill) · [拿到全部代码](#拿到全部代码)

</div>

> [!NOTE]
> `projects/` 下的 9 个目录是 Git 子模块，分别指向各项目自己的公开仓库（固定在 main 的某个提交）。在网页上点子模块会跳到对应仓库。代码、在线演示、测试结果以各项目仓库为准；这里放的是总览、预览图和可复用的开发方法。

## 一眼看懂

- **是什么**：SAIG 黑客松（武汉江岸区）的一组参赛作品。34 道题做成 9 个项目，每个项目都有公开代码、在线演示和每题一支演示视频。
- **AI 用在哪**：9 个项目都在服务端接入了真实大模型，以 SAIG 为主（OpenAI 兼容接口，文本 qwen4-max，图片 qwen-image）。#23 可以在 SAIG 和火山方舟之间切换，#25 的主功能用本机 OCR 模型、SAIG 可选。部分项目另接豆包语音合成，或在本机跑 RT-DETR、CLIP、Whisper。模型不可用时，界面会标明改用了规则或模板，不冒充 AI。
- **线上站**：有的实时调用模型，有的是只读回放或规则版，以各项目 README 顶部写的线上状态为准。想看完整效果，按各项目的「快速开始」在本机运行。
- **先看哪里**：每个项目 README 顶部都有「评委 3 分钟路线」和「真实接入 API 声明」表，声明表的每一行都写了代码位置。
- **怎么做出来的**：从拆题、真实接入大模型、去硬编码审查、录评审视频、部署，到写 README、提交表单，整套做法写成了 Claude Code skill [`saig-hackathon-delivery`](skills/saig-hackathon-delivery)，可以直接装来用。

## 9 个项目

| 题图 | 项目 · AI 做了什么 | 赛题 · 发单方 | 链接 |
|---|---|---|---|
| <a href="projects/01-10-jiang-an"><img src="gallery/01-10-jiang-an/banner-light.jpg" width="300" alt="江岸智巡题图"></a> | **[江岸智巡](https://github.com/zhengsuanfa/jiang-an)**<br>街区、景区巡查图片的本机研判与复核<br><sub>本机 RT-DETR、CLIP、Apple Vision 做检测、姿态和图文对照，图片不出电脑；SAIG qwen4-max 把中文查询句解析成检索条件，并写值班日报（只发文字）</sub> | #01–#10<br><sub>江岸区公安分局 · T01</sub> | [在线演示](https://jiangan-zhixun.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/jiang-an)<br>[子模块](projects/01-10-jiang-an) `ce64f7c` |
| <a href="projects/11-16-tuntun-huzhu"><img src="gallery/11-16-tuntun-huzhu/banner-light.jpg" width="300" alt="豚豚互助题图"></a> | **[豚豚互助](https://github.com/zhengsuanfa/tuntun-huzhu)**<br>说一句话，豚豚替你找同学帮忙<br><sub>SAIG qwen4-max 把一句话或一张菜单照片整理成任务卡；豚豚对同学、对主人说的每句话由模型按性格生成；还写信用解释、匹配理由和豚豚日记</sub> | #11–#16<br><sub>武汉市青年卡 · T02</sub> | [在线演示](https://tuntun-huzhu.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/tuntun-huzhu)<br>[子模块](projects/11-16-tuntun-huzhu) `3237027` |
| <a href="projects/17-21-taoxianju"><img src="gallery/17-21-taoxianju/banner-light.jpg" width="300" alt="陶仙居题图"></a> | **[陶仙居](https://github.com/zhengsuanfa/taoxianju)**<br>鱼籽炸酱面小店智能助手<br><sub>SAIG qwen4-max 推荐菜品、把口述拆成账目、起草评价回复和会员提醒；qwen-image-2.0 为图文现场配图</sub> | #17–#21<br><sub>陶仙居鱼籽炸酱面 · T03 小店与本地生活</sub> | [在线演示](https://taoxianju.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/taoxianju)<br>[子模块](projects/17-21-taoxianju) `ae3a6e8` |
| <a href="projects/22-streetprint"><img src="gallery/22-streetprint/banner-light.jpg" width="300" alt="街印题图"></a> | **[街印](https://github.com/zhengsuanfa/saig-22-streetprint)**<br>老街文创图案设计助手<br><sub>SAIG qwen-image-2.0 画三套图案，qwen4-max 拆解主题元素并对出图做视觉自检；SAIG 失败时改用火山方舟</sub> | #22<br><sub>江岸区墨以文化 · T04 文化创意与内容</sub> | [在线演示](https://saig-22-streetprint.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/saig-22-streetprint)<br>[子模块](projects/22-streetprint) `fd4b1d6` |
| <a href="projects/23-jiangan-guide"><img src="gallery/23-jiangan-guide/banner-light.jpg" width="300" alt="江岸听街题图"></a> | **[江岸听街](https://github.com/zhengsuanfa/saig-23-jiangan-guide)**<br>江岸老街故事讲解智能体<br><sub>大模型（火山方舟 doubao-seed-2-1-pro 或 SAIG qwen4-max）读题，依据已核验的事实写回答和讲稿，服务端逐句核对；豆包语音合成 3.0 朗读；本机 faster-whisper 识别语音提问</sub> | #23<br><sub>江岸区墨以文化 · T04 文化创意与内容</sub> | [在线演示](https://saig-23-jiangan-guide.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/saig-23-jiangan-guide)<br>[子模块](projects/23-jiangan-guide) `8feedf3` |
| <a href="projects/24-culture-events"><img src="gallery/24-culture-events/banner-light.jpg" width="300" alt="听见黎黄陂路题图"></a> | **[听见黎黄陂路](https://github.com/zhengsuanfa/saig-24-culture-events)**<br>文化活动策划和报名助手<br><sub>SAIG qwen4-max 写策划案、公众号和朋友圈文案、海报标语，以及活动后的回顾和改进建议</sub> | #24<br><sub>江岸区墨以文化 · T04 文化创意与内容</sub> | [在线演示](https://saig-24-culture-events.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/saig-24-culture-events)<br>[子模块](projects/24-culture-events) `fae9c46` |
| <a href="projects/25-aigc-check"><img src="gallery/25-aigc-check/banner-light.jpg" width="300" alt="印核题图"></a> | **[印核](https://github.com/zhengsuanfa/saig-25-aigc-check)**<br>AIGC 作品标识和版权自查工具<br><sub>本机 PP-OCRv4 读出图里的文字、找到「AI 生成」类标识；可选 SAIG qwen4-max 对拿不准的图给第二意见</sub> | #25<br><sub>江岸区墨以文化 · T04 文化创意与内容</sub> | [在线演示](https://saig-25-aigc-check.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/saig-25-aigc-check)<br>[子模块](projects/25-aigc-check) `4b8c035` |
| <a href="projects/26-29-fengniao"><img src="gallery/26-29-fengniao/banner-light.jpg" width="300" alt="蜂鸟创意活动工作台题图"></a> | **[蜂鸟创意活动工作台](https://github.com/zhengsuanfa/fengniao-saig)**<br>一套物料编号串起方案、报价、验收、印刷<br><sub>SAIG qwen4-max 识别场地照片和需求、写提案、对话改方案、验收双图核对；qwen-image-3.0-pro 生成 LED 主屏画面</sub> | #26–#29<br><sub>江岸区蜂鸟创意 · T05 活动与空间布置</sub> | [在线演示](https://fengniao-saig.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/fengniao-saig)<br>[子模块](projects/26-29-fengniao) `ed8b7a5` |
| <a href="projects/30-34-spu-community"><img src="gallery/30-34-spu-community/banner-light.jpg" width="300" alt="数命 SPU 社区题图"></a> | **[数命 SPU 社区](https://github.com/zhengsuanfa/spu-community)**<br>五个社区服务智能体的 PC 网站<br><sub>SAIG qwen4-max 生成店铺页、主持诊断访谈、中英文作答、排信和排班；qwen-image-2.0 配图；Seed-TTS 3.0 朗读</sub> | #30–#34<br><sub>数命SPU社区 · T06 社区与本地服务</sub> | [在线演示](https://spu-community.netlify.app)<br>[代码仓库](https://github.com/zhengsuanfa/spu-community)<br>[子模块](projects/30-34-spu-community) `16a3f2b` |

## 34 题总表

| 题号 | 题目 | 项目 | 演示视频 |
|---|---|---|---|
| #01 | 大客流风险识别与预警 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/PSHebDCe3oKa7qxga3cc15ndnHh) |
| #02 | 车流与穿行识别 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/Tt83bOqhAoU72NxAxqbcBvH1npb) |
| #03 | 疑似倒地识别 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/CuPQbcrSdoZ09axs2YqchX3MnXe) |
| #04 | 疑似肢体冲突复核 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/KWS6biM8kok2m6xWKBGcMbQZnDx) |
| #05 | 异常聚集识别 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/C0cibgQbco1N1Jxc8OpciIQUn8c) |
| #06 | 刀具类物品复核 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/TM4KbRbEro6hQsxt3sjc2fo4nx5) |
| #07 | 跨点位图片轨迹溯源 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/U9oQbh1qAo44sixDXazcWfhZnF2) |
| #08 | 特殊装束与遮面提示 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/CFPQbGys6oUzGJx7N81c1wghnRg) |
| #09 | 一句话查图 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/WH7sbIJQmokPo5xV4HZcUmUOnTf) |
| #10 | 统一预警与人工复核看板 | [江岸智巡](projects/01-10-jiang-an) | [观看](https://bcn0wztihsfk.feishu.cn/file/JUfkbqNjSoZn1mxKCQKczsy0nYf) |
| #11 | 豚豚帮我找人带饭：A2A 互助单全流程 | [豚豚互助](projects/11-16-tuntun-huzhu) | [观看](https://bcn0wztihsfk.feishu.cn/file/UCC7biutBoDTOCx5a9acQ88unoB) |
| #12 | 主人授权和隐私边界 | [豚豚互助](projects/11-16-tuntun-huzhu) | [观看](https://bcn0wztihsfk.feishu.cn/file/SBCPbUmDio3vraxk9U5c43jLndg) |
| #13 | 互助单担保结算（沙盒） | [豚豚互助](projects/11-16-tuntun-huzhu) | [观看](https://bcn0wztihsfk.feishu.cn/file/PFzybPevOo7CTmx1iL8cMaQunHg) |
| #14 | 互评与信用规则 | [豚豚互助](projects/11-16-tuntun-huzhu) | [观看](https://bcn0wztihsfk.feishu.cn/file/E3IzbB6u8oqna6xnmgdc5Z8tnJd) |
| #15 | 需求匹配：派给最合适的几个豚豚 | [豚豚互助](projects/11-16-tuntun-huzhu) | [观看](https://bcn0wztihsfk.feishu.cn/file/LpVRbN7F0odQ6sxQ4ckcl9YUnQe) |
| #16 | 豚豚性格与「豚豚日记」 | [豚豚互助](projects/11-16-tuntun-huzhu) | [观看](https://bcn0wztihsfk.feishu.cn/file/CYXZbSoWdoJMC7xvqO9cDTEpnre) |
| #17 | 扫码点单智能体 | [陶仙居](projects/17-21-taoxianju) | [观看](https://bcn0wztihsfk.feishu.cn/file/IyBbbCV5SoAyG5xbTWicFjbMnxc) |
| #18 | 店主语音记账和备料建议 | [陶仙居](projects/17-21-taoxianju) | [观看](https://bcn0wztihsfk.feishu.cn/file/XiaVbUr3go83KGxmC1tcK8nznCb) |
| #19 | 外卖评价回复助手 | [陶仙居](projects/17-21-taoxianju) | [观看](https://bcn0wztihsfk.feishu.cn/file/Q9wjbDYz9olPOKxyDYfcVRtLnm7) |
| #20 | 鱼籽炸酱面门店海报和图文 | [陶仙居](projects/17-21-taoxianju) | [观看](https://bcn0wztihsfk.feishu.cn/file/GpO0bwMF9oZhj6x0XG7cPxoQnag) |
| #21 | 老顾客复购助手 | [陶仙居](projects/17-21-taoxianju) | [观看](https://bcn0wztihsfk.feishu.cn/file/SztfbdLO3otdNXx5AXfchybTndg) |
| #22 | 老街文创图案设计助手 | [街印](projects/22-streetprint) | [观看](https://bcn0wztihsfk.feishu.cn/file/HAKLbDJXvoT5RNxDxh0cOZSSnwb) |
| #23 | 江岸老街故事讲解智能体 | [江岸听街](projects/23-jiangan-guide) | [观看](https://bcn0wztihsfk.feishu.cn/file/BjarbtzhKo7Z9LxW1Nec9lYxndh) |
| #24 | 文化活动策划和报名助手 | [听见黎黄陂路](projects/24-culture-events) | [观看](https://bcn0wztihsfk.feishu.cn/file/CeKvbUytnoGTYGxwS9xcZaK3nYf) |
| #25 | AIGC 作品标识和版权自查工具 | [印核](projects/25-aigc-check) | [观看](https://bcn0wztihsfk.feishu.cn/file/WZxXb6MuGor0lGx8AsfcW1Evneh) |
| #26 | 活动布置方案智能体 | [蜂鸟创意活动工作台](projects/26-29-fengniao) | [观看](https://bcn0wztihsfk.feishu.cn/file/NOrgbNLSPo24vIxa7TccNoENnhb) |
| #27 | 物料清单和报价自动核算 | [蜂鸟创意活动工作台](projects/26-29-fengniao) | [观看](https://bcn0wztihsfk.feishu.cn/file/EfcHbcu5VoTMlMxoSLWcNB5LnXl) |
| #28 | 施工进度和现场验收打卡 | [蜂鸟创意活动工作台](projects/26-29-fengniao) | [观看](https://bcn0wztihsfk.feishu.cn/file/TZN5bOcW3ocbL9xc8Mbc27KnnJh) |
| #29 | 设计稿一键出印刷文件 | [蜂鸟创意活动工作台](projects/26-29-fengniao) | [观看](https://bcn0wztihsfk.feishu.cn/file/XQt7bz2hlo1Jr5xy5yfcDXZjnff) |
| #30 | OPC 市集摊主一句话开店 | [数命 SPU 社区](projects/30-34-spu-community) | [观看](https://bcn0wztihsfk.feishu.cn/file/O3TKbOR15opMtzx9vEfcHlQ4nsb) |
| #31 | 企业 AI 转型快速诊断 | [数命 SPU 社区](projects/30-34-spu-community) | [观看](https://bcn0wztihsfk.feishu.cn/file/A321bkMndo9PJsxhSSVcqk66nLh) |
| #32 | 巴公房子中英文住客助手 | [数命 SPU 社区](projects/30-34-spu-community) | [观看](https://bcn0wztihsfk.feishu.cn/file/KtzFbgngeozHtYxPy3Mc3EJ1n8b) |
| #33 | Mark印时间胶囊 · 写给十年后的自己 | [数命 SPU 社区](projects/30-34-spu-community) | [观看](https://bcn0wztihsfk.feishu.cn/file/Iw76bQM2ToNTBfxjabScRRCxnuh) |
| #34 | 助残机器人咖啡厅远程上岗排班 | [数命 SPU 社区](projects/30-34-spu-community) | [观看](https://bcn0wztihsfk.feishu.cn/file/DQVEbaXvCoDAaAxzrMRcjox0n1e) |

#26–#29 另附一支产品短片：[观看](https://bcn0wztihsfk.feishu.cn/file/GSYsbKyZRoopZIxHfh4c1HjBnqc)。全部视频也可以在[飞书云盘文件夹](https://bcn0wztihsfk.feishu.cn/drive/folder/H9m3f5EgellM6tdwPA3cPr9DnGc)里按题号找到。

## 界面预览

每个项目选一张，点图看该项目的全部预览。全部 9 张题图和 34 张每题预览见 [gallery/](gallery/README.md)。

<table>
<tr><td width="33%"><a href="gallery/README.md#01-10-jiang-an"><img src="gallery/01-10-jiang-an/preview-01.jpg" alt="江岸智巡 #01 预览"></a><br><sub><b>江岸智巡</b> · #01</sub></td><td width="33%"><a href="gallery/README.md#11-16-tuntun-huzhu"><img src="gallery/11-16-tuntun-huzhu/preview-11.jpg" alt="豚豚互助 #11 预览"></a><br><sub><b>豚豚互助</b> · #11</sub></td><td width="33%"><a href="gallery/README.md#17-21-taoxianju"><img src="gallery/17-21-taoxianju/preview-17.jpg" alt="陶仙居 #17 预览"></a><br><sub><b>陶仙居</b> · #17</sub></td></tr>
<tr><td width="33%"><a href="gallery/README.md#22-streetprint"><img src="gallery/22-streetprint/preview-22.jpg" alt="街印 #22 预览"></a><br><sub><b>街印</b> · #22</sub></td><td width="33%"><a href="gallery/README.md#23-jiangan-guide"><img src="gallery/23-jiangan-guide/preview-23.jpg" alt="江岸听街 #23 预览"></a><br><sub><b>江岸听街</b> · #23</sub></td><td width="33%"><a href="gallery/README.md#24-culture-events"><img src="gallery/24-culture-events/preview-24.jpg" alt="听见黎黄陂路 #24 预览"></a><br><sub><b>听见黎黄陂路</b> · #24</sub></td></tr>
<tr><td width="33%"><a href="gallery/README.md#25-aigc-check"><img src="gallery/25-aigc-check/preview-25.jpg" alt="印核 #25 预览"></a><br><sub><b>印核</b> · #25</sub></td><td width="33%"><a href="gallery/README.md#26-29-fengniao"><img src="gallery/26-29-fengniao/preview-26.jpg" alt="蜂鸟创意活动工作台 #26 预览"></a><br><sub><b>蜂鸟创意活动工作台</b> · #26</sub></td><td width="33%"><a href="gallery/README.md#30-34-spu-community"><img src="gallery/30-34-spu-community/preview-30.jpg" alt="数命 SPU 社区 #30 预览"></a><br><sub><b>数命 SPU 社区</b> · #30</sub></td></tr>
</table>

预览图由各项目仓库里的脚本从应用真实截图生成，复制自各仓库的 `docs/readme/`。图里标「SAIG · 模型名」的内容是截图时模型实时生成的。

## 开发方法 skill

[`skills/saig-hackathon-delivery`](skills/saig-hackathon-delivery) 把这次比赛的做法整理成一个 Claude Code skill。适合“很多道题、很短时间、每题都要能演示、要接真实模型”的场合。

| 阶段 | 做什么 | 说明 |
|---|---|---|
| 0 · 拆题 | 按发单方分仓库，每题拆出要求、评分点、红线、AI 用在哪；建材料包 | [problem-breakdown](skills/saig-hackathon-delivery/references/problem-breakdown.md) |
| 1 · 开发 | 统一的模型客户端，密钥只在服务端，每条输出标来源，最多重试 1 次 | [real-ai-integration](skills/saig-hackathon-delivery/references/real-ai-integration.md) |
| 2 · 审查 | 去硬编码审查，按 P0–P3 分级，先修冒充 AI 和主路径不走模型 | [dehardcode-audit](skills/saig-hackathon-delivery/references/dehardcode-audit.md) |
| 3 · 部署 | 静态页 + Netlify Function，超时退回规则版并标注，线上状态写实话 | [deploy-netlify](skills/saig-hackathon-delivery/references/deploy-netlify.md) |
| 4 · 视频 | 每题一支，7 段评分结构，真实服务端 + 真实模型 + 真实 Chrome，口播数字录制时核对 | [review-video](skills/saig-hackathon-delivery/references/review-video.md) |
| 5 · README | 题图、评委 3 分钟路线、真实接入声明表、每题预览图，接固定骨架 | [readme-spec](skills/saig-hackathon-delivery/references/readme-spec.md) |
| 6 · 推送 | 功能分支快进推送，推送前跑 README 检查和密钥扫描 | [git-and-secrets](skills/saig-hackathon-delivery/references/git-and-secrets.md) |
| 7 · 提交 | 表单先给用户确认再交，交完读回记录逐字段比对 | [form-submission](skills/saig-hackathon-delivery/references/form-submission.md) |
| 8 · 收尾 | 合并到 main、核实线上、归档笔记、复盘 | [SKILL.md](skills/saig-hackathon-delivery/SKILL.md) |
| 全程 | 一个项目一个会话，加一个协调会话；哪些事必须等用户本人 | [multi-session](skills/saig-hackathon-delivery/references/multi-session.md) |

附带的工具：

```
skills/saig-hackathon-delivery/
  SKILL.md                     总流程、硬规则、决策方式
  references/                  9 篇分阶段说明
  scripts/readme_check.py      README 检查：骨架、声明表、材料包原文、禁用内容、密钥值（只报命中数）
  scripts/secret_scan.py       密钥扫描：当前文件 + 全部历史 + 常见格式 + 被跟踪的 .env
  scripts/video/               录屏流水线：录屏舞台、配音、AVFoundation 合成、幻灯片、样板脚本
  templates/                   README 模板、材料包示例、.env.example、视频分镜模板
```

**作为插件安装**（本仓库同时是一个 Claude Code 插件市场）：

```
/plugin marketplace add zhengsuanfa/saig-hackathon
/plugin install saig-hackathon-delivery@saig-hackathon
```

**或者直接复制**到个人 skill 目录：

```bash
git clone https://github.com/zhengsuanfa/saig-hackathon.git
mkdir -p ~/.claude/skills && cp -R saig-hackathon/skills/saig-hackathon-delivery ~/.claude/skills/
```

装好后在 Claude Code 里说「按 saig-hackathon-delivery 的流程做这几道题」，或者描述类似的任务，它会自动加载。

## 拿到全部代码

```bash
git clone --recursive --shallow-submodules https://github.com/zhengsuanfa/saig-hackathon.git
```

已经克隆过的，补拉子模块：

```bash
git submodule update --init --depth 1
```

把 9 个子模块更新到各仓库 main 的最新提交，并刷新预览图和总题图：

```bash
bash scripts/update-projects.sh
```

## 目录结构

```
projects/                          9 个子模块，按题号排序
  01-10-jiang-an/ … 30-34-spu-community/
gallery/                           题图、每题预览图；cover-*.jpg 是首页总题图
skills/saig-hackathon-delivery/    开发方法 skill
.claude-plugin/                    插件和插件市场清单
scripts/
  update-projects.sh               更新子模块、复制预览图、重画总题图
  make_cover.py                    用 9 张题图拼首页总题图
```

## 安全与隐私

- 本仓库和 9 个项目仓库都不含任何密钥。各项目只在 `.env.example` 里列变量名，密钥只在服务端读取，前端拿不到。
- 推送前都跑过密钥扫描：比对本机 `.env` 里的真实密钥值（只计命中数，不打印），并按常见密钥格式扫描当前文件和历史。扫描脚本在 skill 的 `scripts/` 里。
- 演示用的人物、订单、积分、门店数据都是虚构或模拟的。题图插画是 AI 生成的，题图上有标注。
- 演示视频不进仓库，放在飞书云盘。

## 许可

- 本仓库自己的内容（README、`gallery/`、`skills/`、`scripts/`、插件清单）采用 [MIT](LICENSE)。
- `projects/` 下的 9 个项目是独立仓库，许可以各仓库为准。
- 首页总题图的文字用的是思源黑体（Noto Sans SC，SIL OFL 1.1），字体文件来自陶仙居仓库。
