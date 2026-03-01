# MSW (Mock Service Worker)

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [mswjs.io](https://mswjs.io) |
| 官方文档 | [mswjs.io/docs](https://mswjs.io/docs/) |
| GitHub | [mswjs/msw](https://github.com/mswjs/msw) |
| 项目中的版本 | ^0.39.2 |
| 所属层级 | 测试 |
| 许可证 | MIT |

## 是什么？

MSW（Mock Service Worker）是一个在 Service Worker 层拦截网络请求的 API Mock 工具，也是本项目实现前后端并行开发和可靠测试的关键基础设施。项目使用 MSW 0.39 版本，同时服务于开发调试和自动化测试两个场景。其核心特性包括：

- **网络层拦截**：在 Service Worker（浏览器）或 Node.js 层拦截 HTTP 请求，应用代码无需任何修改即可切换真实 API 与 Mock 数据
- **请求处理器模式**：使用 `rest.get()`、`rest.post()` 等声明式语法定义 Mock 响应，语义清晰且易于维护
- **开发/测试双用途**：同一套 Handler 可以在开发服务器和 Jest 测试中复用，避免 Mock 逻辑的重复编写

## 为什么选它？

- **非侵入式设计**：MSW 在网络层工作，不需要修改应用的 fetch/axios 调用或注入特殊的 Mock 客户端。RTK Query 的 `baseQuery` 发出的请求会被 Service Worker 透明拦截，应用代码完全感知不到 Mock 的存在
- **前后端解耦开发**：KYC 平台的后端 API 涉及复杂的合规逻辑和第三方数据源集成，开发周期通常长于前端。MSW 使前端团队能够基于 API 契约独立开发和调试，无需等待后端就绪
- **测试一致性**：在 Jest 单元测试中使用 `setupServer()` 拦截 Node.js 层的 HTTP 请求，在浏览器开发中使用 `setupWorker()` 拦截 Service Worker 层的请求。两种模式共享同一套 Handler 定义，确保 Mock 行为的一致性
- **与备选方案对比**：`json-server` 需要启动独立的 Mock 服务器，增加了开发环境的复杂度；`nock` 仅支持 Node.js 环境，无法用于浏览器端调试；直接 Mock `fetch` 或 `axios` 需要修改应用代码且容易遗漏。MSW 是唯一能同时覆盖浏览器开发和 Node.js 测试、且不侵入应用代码的方案

## 在项目中怎么用的？

### 使用场景 1：Mock 模式启动

通过环境变量控制 Mock 模式的开启，实现一键切换：

```json
{
  "scripts": {
    "dev": "vite",
    "dev:mock": "VITE_ENABLE_MOCK=true vite"
  }
}
```

执行 `npm run dev:mock` 时，应用启动后会自动注册 Service Worker 并开始拦截 API 请求。`dev` 模式则直接连接真实后端，两种模式的切换对应用代码完全透明。

### 使用场景 2：Worker 注册与初始化

MSW 的浏览器端 Worker 文件（`mockServiceWorker.js`）放置在 `public/` 目录下，应用启动时根据环境变量决定是否激活：

```typescript
// src/mocks/browser.ts
import { setupWorker } from 'msw'
import { handlers } from './handlers'

export const worker = setupWorker(...handlers)

// src/index.tsx（应用入口）
if (import.meta.env.VITE_ENABLE_MOCK === 'true') {
  const { worker } = await import('./mocks/browser')
  await worker.start({ waitUntilReady: true })
}
```

`waitUntilReady: true` 确保 Service Worker 完全激活后再渲染应用，防止应用启动时的早期请求绕过 Mock 层直接发往后端。

### 使用场景 3：Handler 组织与 Mock 数据

Handler 按业务域组织在 `msw/handlers/` 目录下，Mock 数据集中存放在 `msw/data/` 目录：

```
msw/
├── handlers/
│   ├── index.ts       # 汇总导出所有 handlers
│   ├── case.js        # 案件相关 API 的 Mock（创建、查询、详情）
│   └── app.js         # 应用级 API 的 Mock（配置、菜单、用户信息）
├── data/
│   ├── caseList.json  # 案件列表模拟数据
│   ├── amlResults.json # AML 筛查结果模拟数据
│   └── ...
└── browser.ts         # Worker 实例配置
```

Handler 示例：

```javascript
// msw/handlers/case.js
import { rest } from 'msw'
import caseListData from '../data/caseList.json'

export const caseHandlers = [
  rest.get('/api/cases', (req, res, ctx) => {
    return res(
      withDelay(),
      ctx.status(200),
      ctx.json(caseListData)
    )
  }),
  rest.post('/api/cases', (req, res, ctx) => {
    return res(
      withDelay(),
      ctx.status(201),
      ctx.json({ id: 'new-case-id', ...req.body })
    )
  })
]
```

### 使用场景 4：网络延迟模拟

项目封装了 `withDelay` 工具函数，为 Mock 响应添加可控的网络延迟：

```javascript
// msw/utils.js
export const withDelay = (ms = 300) => (req, res, ctx) => {
  return res(ctx.delay(ms))
}
```

模拟网络延迟对 KYC 平台至关重要 -- 前端需要正确处理加载状态（全局 Loading、骨架屏、按钮禁用）和超时逻辑。如果 Mock 响应是即时的，这些交互细节在开发阶段容易被忽略，上线后才暴露问题。

### 使用场景 5：选择性 Mock

项目通过 `mockAPIs` 列表精确控制哪些 API 路径需要被 Mock，而非全量拦截：

```javascript
// msw/config.js
export const mockAPIs = [
  '/api/cases',
  '/api/cases/:id',
  '/api/aml/screening',
  '/api/configuration'
]
```

这种选择性 Mock 策略允许开发者在 Mock 模式下仍然连接部分真实后端服务。例如，认证接口使用真实后端、业务接口使用 Mock 数据，模拟更贴近生产环境的混合场景。

### 使用场景 6：与 RTK Query 的集成

RTK Query 的 `baseQuery` 通过 `VITE_ENABLE_MOCK` 环境变量感知 Mock 模式，但无需修改请求逻辑：

```typescript
// RTK Query baseQuery（简化）
const baseQuery = fetchBaseQuery({
  baseUrl: () => storage.getItem('apiUrl'),
  prepareHeaders: (headers) => {
    headers.set('authorization', `Bearer ${token}`)
    return headers
  }
})
```

MSW 在 Service Worker 层拦截了 `fetchBaseQuery` 发出的所有 HTTP 请求。RTK Query 的缓存标签、轮询、重试等机制在 Mock 模式下完全正常工作，确保了开发和测试环境下的行为一致性。

## 关键概念

### 概念 1：Service Worker 拦截原理

MSW 在浏览器中注册一个 Service Worker，该 Worker 位于应用和网络之间。所有通过 `fetch` 或 `XMLHttpRequest` 发出的请求都会先经过 Service Worker，MSW 在此层匹配请求路径并返回预定义的 Mock 响应。未匹配的请求则正常透传到真实服务器。

### 概念 2：请求处理器（Request Handler）

Handler 是 MSW 的核心抽象，采用 `rest.method(path, resolver)` 的声明式语法。resolver 函数接收 `req`（请求对象）、`res`（响应组合器）、`ctx`（上下文工具）三个参数，可以基于请求内容动态构造响应。

### 概念 3：开发与测试的 Mock 复用

同一套 Handler 在浏览器端通过 `setupWorker()` 注册到 Service Worker，在 Node.js 测试中通过 `setupServer()` 注册到请求拦截层。这种架构确保了 `npm run dev:mock` 看到的 Mock 行为与 Jest 测试中的 Mock 行为完全一致，减少了"测试通过但开发不符"的不一致问题。

## 踩坑与经验

- **mockServiceWorker.js 的版本同步**：`public/mockServiceWorker.js` 是 MSW 自动生成的 Service Worker 文件，必须与 `msw` npm 包版本匹配。升级 MSW 版本后需执行 `npx msw init public/` 重新生成，否则会出现版本不匹配的运行时错误
- **waitUntilReady 的必要性**：如果不设置 `waitUntilReady: true`，应用启动时的首批请求（如配置拉取、权限加载）可能在 Service Worker 注册完成之前就已发出，导致这些请求绕过 Mock 层直接 404 或连接真实后端
- **Mock 数据的维护成本**：随着 API 数量增长，`msw/data/` 中的 JSON 文件需要与后端 API 契约保持同步。建议在后端 API 变更时同步更新 Mock 数据，或引入 OpenAPI schema 自动生成 Mock 数据来降低维护成本

## 延伸学习

- [MSW 官方文档](https://mswjs.io/docs/) -- 核心概念与 API 参考
- [Stop Mocking Fetch](https://kentcdodds.com/blog/stop-mocking-fetch) -- Kent C. Dodds 关于 MSW 设计哲学的文章
- [MSW + RTK Query 集成示例](https://redux-toolkit.js.org/rtk-query/usage/examples#mocking-network-requests) -- 官方集成指南

## 关联技术

- [Jest](jest.md) -- 单元测试中通过 `setupServer()` 使用 MSW
- [Cypress](cypress.md) -- E2E 测试中可配合 `cy.intercept()` 或 MSW 使用
- [Redux Toolkit](../frontend/redux-toolkit.md) -- RTK Query 的 `baseQuery` 与 MSW 透明集成
- [Vite](../devops/vite.md) -- `VITE_ENABLE_MOCK` 环境变量控制 Mock 模式
