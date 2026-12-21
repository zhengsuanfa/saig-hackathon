# 部署与线上状态

阶段 3 用。目标：线上站能让评委点开就看；线上状态写实话。

## 一、选形态

| 形态 | 什么时候用 | 写法 |
|---|---|---|
| **A. 同一套代码** | 后端是 Node 或能打包成函数 | 静态页 + 一个 Netlify Function 承载全部 `/api/*`，和本地是同一套代码 |
| **B. 静态快照 / 回放** | 后端跑不了函数（本机模型、Python 大依赖、要 Mac 硬件） | 只读页面回放真实运行记录。页面顶部横幅写明「静态快照，不调用模型」，回放卡片不挂实时徽标 |

能用 A 就用 A。用 B 时，README 要写清快照来自哪个提交、哪天部署、怎样在本地完整体验。

## 二、形态 A 的做法

`netlify.toml`（进 Git）：

```toml
[build]
  command = "npm run build"
  publish = "dist"

[functions]
  directory = "netlify/functions"
  node_bundler = "esbuild"

[build.environment]
  NODE_VERSION = "22"
```

`netlify/functions/api.mjs`（进 Git）：

```js
// 把整个后端接到同一个 handle(Request)。数据放函数实例的 /tmp，实例回收后回到初始示例。
// 密钥只从 Netlify 环境变量读，不进仓库、不进前端。
process.env.APP_DATA_DIR ||= '/tmp/app-data';
let handleP;
export default async (request, context) => {
  handleP ||= import('../../server/api.mjs').then((m) => m.handle);
  return (await handleP)(request, { ip: context?.ip || '' });
};
export const config = { path: '/api/*' };
```

要点：

- 后端要能以「接收 Request、返回 Response」的方式调用，本地 `npm start` 和函数共用一个 `handle`。
- 打包后的文件路径会变。不要用 `existsSync(相对路径)` 动态发现接口文件，改成显式 import 注册表。审查里出现过：线上缺 10 个模型接口，配了密钥也 404。
- 数据在 `/tmp`，实例回收就没了；多实例之间不共享数据和实时推送。README 要写这一条。
- 部署配置和函数目录必须进 Git。审查里两个项目的 `netlify.toml` 和函数没进 Git。

## 三、超时

- Netlify 函数单次约 26 秒。网关慢时（实测出现过单次约 45 秒）一定会超时。
- 服务端模型超时设在 20 秒左右，超时就退回规则版，标「规则」并写原因：「模型响应超时，已改用规则版本」。
- 长任务（生图、长文）在线上可能总是降级。README 如实写，并给出本地完整体验的方法。

## 四、密钥

- 密钥由**用户本人**在 Netlify 后台的环境变量里填。Claude 不往第三方服务输入密钥。
- Claude 要做的是：告诉用户在哪个站点、填哪几个变量名（例如 `SAIG_API_KEY`、`SAIG_BASE_URL`、`SAIG_MODEL`），填完后重新部署。
- 公开站点配了密钥会消耗额度，配不配由用户决定。

## 五、核实线上状态

每次部署后，用 GET 请求核实，记下日期：

```bash
curl -s https://<site>.netlify.app/api/ai/status
# 期望：{"configured":true,"model":"qwen4-max",...}；不能包含密钥
```

再在页面上实际点一次 AI 功能，看来源标注是「SAIG · 模型名」还是「规则」。

## 六、README 里怎么写线上状态

写进三处，说法一致：首屏 `> [!NOTE]`、声明表下的「线上站当前状态」、「线上演示版」一节。

照实写这几件事：

- 是同一套代码，还是静态快照 / 回放。快照写明来自哪个提交。
- 是否配置了模型（写核实日期和方法）。
- 有没有超时降级，实测怎样（例如「2026-12-19 晚上实测网关单次约 45 秒，线上两次都走了规则版本」）。
- 线上构建是否早于仓库最新提交，缺哪些功能。
- 数据会不会丢、多实例有什么限制。
- 想完整体验，本地怎么跑。

不要写「已配置」「实时调用」，除非当天核实过。

## 七、部署前检查

- [ ] `netlify.toml`、函数目录在 Git 里。
- [ ] 构建产物里没有 `.env`，前端包里搜不到密钥变量名的值（`grep -r "SAIG_API_KEY" dist/` 只应出现在说明文字里，不应有值）。
- [ ] 未配置密钥时页面不先闪「SAIG 正在生成」。
- [ ] 部署后核实 `/api/ai/status`，更新 README 的线上状态。
