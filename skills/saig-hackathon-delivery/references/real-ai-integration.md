# 真实接入大模型与来源标注

阶段 1 用。目标：每个 AI 能力都实时调用真实模型；每条输出都标明来源；模型不可用时如实降级，不冒充。

## 一、网关和模型

- SAIG 网关是 OpenAI 兼容接口：文本 `POST {BASE}/chat/completions`，图片 `POST {BASE}/images/generations`。
- 文本模型 `qwen4-max`，图片模型 `qwen-image-2.0`。地址和模型名都从环境变量读，不写死在代码里。
- 本机模型（OCR、目标检测、CLIP、Whisper 等）也算真实 AI，但要单独标「本机模型」，并写清模型名和运行方式（ONNX、CoreML 等）。

## 二、密钥

用户原话：「禁止打印真实密钥，禁止将密钥提交到 Git 仓库，禁止在前端代码中暴露密钥。」「GitHub仓库不需要有任何密钥信息」。

- 只在服务端读：进程环境变量 → `.env`（或部署平台的环境变量）。
- `.env` 在 `.gitignore` 里；仓库只放 `.env.example`，只有变量名，值留空。模板见 [templates/.env.example](../templates/.env.example)。
- 可以支持 macOS 钥匙串，但账户名和服务名必须也从环境变量来，两个都填了才读。**代码、脚本、文档里不写任何账户名。** 审查发现 9 个项目里有 8 个把钥匙串账户名或条目名写死在启动脚本或配置默认值里。
- 前端拿不到密钥。状态接口（如 `/api/ai/status`）只返回「是否已配置」、模型名、接口域名。
- 报错和日志要脱敏：把已知密钥值替换成 `***` 再输出。
- 密钥由用户本人填。Claude 不往任何第三方服务（部署平台、网页表单）输入密钥。

## 三、调用结构

```
页面 ──fetch /api/ai/task/<任务名>──▶ 后端路由 ──▶ tasks/<题号>.mjs（提示词、校验）──▶ saig 客户端 ──▶ 网关
```

- 整个项目只有一个模型客户端模块。所有调用都经过它：超时、并发、限流、重试、错误分类、日志都在这里。
- 前端只调自己的后端接口，不直连网关，也不直连数据库。
- 提示词写在服务端任务文件里，按题号分文件，方便 README 声明表链接到具体行。

## 四、重试与超时

用户原话：「禁止无限重试」。

- 模型调用最多重试 1 次。只对限流（429）、上游 5xx、网络抖动、空回复、残缺 JSON 重试。
- 鉴权失败、额度用完、参数错误、超时都不重试，直接降级。
- 超时要比部署平台的函数时限短。Netlify 函数单次约 26 秒，服务端模型超时设在 20 秒左右，超时就退回规则版并标「规则」。
- 并发和排队要有上限（例如并发 4、排队 24），每个 IP 每分钟有请求上限。按次计费的能力（如生图）只给登录用户。

## 五、来源标注

每条 AI 输出都带来源。接口统一返回：

```json
{ "text": "…", "source": "ai", "model": "qwen4-max", "ms": 6120 }
{ "text": "…", "source": "rule", "reason": "模型响应超时，已改用规则版本" }
```

页面按 `source` 显示：

| source | 界面标注 | 什么时候 |
|---|---|---|
| `ai` | 「SAIG · <模型名> · 6.1s」 | 这一次实时调用模型成功。模型名取接口返回的 `model` 字段，不写死 |
| `local` | 「本机模型 · <模型名>」 | 本机推理 |
| `rule` | 「规则」+ 原因 | 规则引擎算的，或模型不可用时的降级 |
| `template` | 「模板」+ 原因 | 按模板填的文字 |
| `original` | 「原稿」+ 原因 | 保留人写的或预置的原文，没有替换 |
| 预置 | 中性标注，例如「示例回复（规则模板）」「预置图（设计阶段生成）」 | 种子数据、设计阶段生成的素材 |

规则：

- 不冒充。规则、模板、快照、预置内容不挂 AI 徽标，不用 AI 图标。
- 降级时连标题一起改。例如「AI 建议回复」降级后要改成「建议回复（规则）」。
- 加载中不要先闪「SAIG 正在生成」，除非确实发出了模型请求。
- 默认实时调用。演示和评委路径也走模型，不用快照冒充。没配密钥时页面要说清楚「未配置模型，以下为规则版本」。

## 六、模型做什么、不做什么

- 做：理解一句话、拆成结构化数据、分类、起草回复、改写文案、写理由、生图。
- 不做：决定金额、决定是否入账、是否发送、是否见面。这些由代码和人确认。
- 输出要过校验：价格和菜单一致、红线词和极限词、个人信息、字数。不合规就让模型重写 1 次，仍不合规就拒绝，并标明原因。
- 发给模型的数据要最少：先打码手机号、门牌等，再发。图片能不能发给外部模型，由用户决定（有的题面要求「图片不出电脑」）。
- 生图只发文字提示词；成品写 AIGC 隐式标识，加显式「AI 生成」角标，标识不能关闭。

## 七、模型客户端骨架（Node，示意）

```js
// server/saig.mjs —— 全项目唯一的模型出口
const RETRYABLE = new Set(['rate_limited', 'upstream', 'network', 'empty', 'bad_json']);
export async function chat(messages, { timeoutMs = Number(process.env.SAIG_TIMEOUT_MS) || 20000 } = {}) {
  const key = process.env.SAIG_API_KEY;               // 只在服务端读；不打印
  if (!key) throw new AiError('not_configured');
  const once = async () => {
    const res = await fetch(`${process.env.SAIG_BASE_URL}/chat/completions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
      body: JSON.stringify({ model: process.env.SAIG_MODEL || 'qwen4-max', messages }),
      signal: AbortSignal.timeout(timeoutMs),
    }).catch((e) => { throw new AiError(e.name === 'TimeoutError' ? 'timeout' : 'network'); });
    if (!res.ok) throw new AiError(classify(res.status));
    const j = await res.json();
    const text = j.choices?.[0]?.message?.content?.trim();
    if (!text) throw new AiError('empty');
    return { text, model: j.model, source: 'ai' };     // 模型名取返回值
  };
  const t0 = Date.now();
  try { return { ...(await once()), ms: Date.now() - t0 }; }
  catch (e) {
    if (!RETRYABLE.has(e.code)) throw e;              // 只重试 1 次
    return { ...(await once()), ms: Date.now() - t0 };
  }
}
// 任务层：失败就降级，并写明原因
export async function withFallback(run, fallback) {
  try { return await run(); }
  catch (e) { return { ...fallback(), source: 'rule', reason: MESSAGES[e.code] || '模型暂时不可用' }; }
}
```

## 八、测试

- 单元测试关掉模型（`SAIG_DISABLED=1` 或注入 mock），只测规则和校验。mock 只出现在测试里，界面上的 dev 模式不能标「SAIG 生成」。
- 端到端检查用真实模型和真实 Chrome 点击。网关慢时可以临时放宽超时，记录在 README「测试」一节，并写日期。
- 准确率、拒答等指标用自建样本测，写清样本来源和条数；另留一份开发时没看过的留出集。

## 九、README 声明表要和代码一致

每个 AI 能力一行：能力、模型、调用入口、代码位置（链接到具体行）、模型不可用时怎样。确定性计算单列一句「以下由代码确定性完成，不调用模型」。预置内容也单列。详见 [readme-spec.md](readme-spec.md)。
