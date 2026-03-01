# Express

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://expressjs.com/ |
| 官方文档 | https://expressjs.com/en/5x/api.html |
| GitHub | https://github.com/expressjs/express |
| 项目中的版本 | ^5.1.0 |
| 所属层级 | 后端 |
| 许可证 | MIT |

## 是什么？

Express 是 Node.js 生态中最广泛使用的 Web 应用框架，提供极简的 HTTP 服务抽象层。核心特点：

1. **中间件管道（Middleware Pipeline）**：请求经过一条有序的中间件链，每层负责单一职责（认证、日志、配置注入等）
2. **Router 模块化路由**：通过 `Router()` 将不同业务域的路由拆分为独立模块，按前缀挂载
3. **Express 5 原生 async 支持**：路由处理器中的异步错误会被自动捕获并传递给错误处理中间件，不再需要 `try/catch` 或 `express-async-errors`

## 为什么选它？

项目选择 Express 5 的主要理由 [推断]：

- **生态成熟度**：npm 周下载量最高的 Node.js 框架，第三方中间件（`cors`、`multer`、`body-parser`）开箱即用
- **Apollo Server 官方集成**：`@as-integrations/express5` 提供一流的 Express 5 + Apollo 4 集成适配器
- **迁移成本低**：从 Express 4 升级到 5 的 API 变化较小，团队学习曲线平缓
- **Socket.IO 共存**：Express 5 的 `http.Server` 可同时承载 REST、GraphQL 和 WebSocket 三种协议

### 框架对比

| 特性 | Express 5 | Fastify | Koa |
|------|-----------|---------|-----|
| 生态丰富度 | 极高（最大社区） | 中等（快速增长） | 较少 |
| 原生 async 错误处理 | 5.x 支持 | 原生支持 | 原生支持 |
| Apollo Server 集成 | `@as-integrations/express5` | 需社区适配器 | 需社区适配器 |
| 性能基准 | 中等 | 最高（schema-based） | 中等 |
| 学习曲线 | 最低 | 低 | 低 |
| Socket.IO 兼容 | 原生 | 需额外配置 | 需额外配置 |

## 在项目中怎么用的？

### 使用场景 1：应用初始化与中间件链

`app.ts` 中的 Express 应用启动流程展示了完整的中间件编排模式：

```typescript
// colleague-be/src/app.ts
const app = express()

// 1. 全局中间件
app.use(cors())
app.enable('trust proxy')
app.use(express.urlencoded({ extended: false }))
app.use(jsonWithDefault({ limit: '200mb', verify: (req, _, buf) => ((req as any).rawBody = buf) }))

// 2. 全局路由拦截 — 注入配置到请求对象
app.all('*splat', async (req, res, next) => {
  if (req.url === '/') {
    res.send({ code: 200, message: 'Welcome...' })
  } else if (req.url === '/stripe-webhook') {
    next()
  } else {
    appendConfigToRequest(req, res, next)
  }
})

// 3. 公开路由（无需认证）
app.use('/api/public/', routes.publicRoutes)

// 4. 受保护路由（认证 + 配置注入 + 订阅检查 + 日志）
app.use(
  '/api/',
  [ensureAuthenticated, appendConfigToRequest, subscriptionCheckMiddleware, chromeExtensionLoggingMiddleware],
  routes.authRoutes
)

// 5. GraphQL 端点
app.use('/graphql', cors(), express.json(), expressMiddleware(server, { context: async ({ req, res }) => { ... } }))
```

注意 `'*splat'` 是 Express 5 的新通配符语法，替代了 Express 4 中的 `'*'`。

### 使用场景 2：模块化路由注册

路由按业务域拆分为公开路由（4 个模块）和认证路由（12 个模块）两组：

```typescript
// colleague-be/src/routes/index.ts
const publicRoutes = Router()
publicRoutes.use('/upload', uploadPublicApi)
publicRoutes.use('/sso', ssoPublicApi)
publicRoutes.use('/lti', ltiApi)

const authRoutes = Router()
authRoutes.use('/ai', AIApi)          // AI 聊天、图片生成
authRoutes.use('/agent', agentApi)    // AI Agent 工作流
authRoutes.use('/coredocs', coreDocsApi) // 文档知识库
authRoutes.use('/research', researchApi) // 研究工具
// ... 共 12 个认证路由模块
```

每个模块内部定义具体端点，如 `routes/ai/index.ts`：

```typescript
const router = Router()
router.post('/chat/v2', NewAIController.chatV2)
router.post('/images/prediction', NewAIController.getPrediction)
```

### 使用场景 3：认证中间件链

认证中间件通过回调嵌套完成 JWT 解析 → Redis 缓存查询 → 用户信息挂载：

```typescript
// colleague-be/src/middleware/authentication.ts
const ensureAuthenticated = async (req: Request, res: Response, next: NextFunction) => {
  await attachUserToRequest(req, res, async () => {
    await UserModel.checkAiProviderChanged(req.user?.id ?? '')
    next?.()
  })
}
```

## 关键概念

### 概念 1：中间件管道（Middleware Pipeline）

Express 的核心模型是中间件管道，每层通过 `next()` 传递控制权。本项目中的请求处理顺序：

`cors → bodyParser → configInject → authentication → subscriptionCheck → logging → routeHandler`

### 概念 2：Router 实例隔离

`Router()` 创建独立路由器实例，拥有独立的中间件栈。项目通过 `publicRoutes` 和 `authRoutes` 两个 Router 隔离公开 API 与受保护 API，避免在每个路由上重复声明认证逻辑。

### 概念 3：Express 5 通配符语法

Express 5 弃用了 `app.all('*')`，改用命名参数 `app.all('*splat')`。这是基于 `path-to-regexp` v8 的破坏性变更，所有通配符必须使用命名参数。

### 概念 4：错误处理中间件

Express 的错误处理中间件通过四参数签名 `(err, req, res, next)` 标识。项目实现了集中式错误处理：

```typescript
app.use((err: unknown, req: express.Request, res: express.Response, next: express.NextFunction) => {
  if (res.headersSent) {
    return next(error)  // SSE 流式响应已开始，委托给默认处理
  }
  if (errName === 'TokenExpiredError') {
    return res.status(401).json({ error: 'Token has expired.' })
  }
  return res.status(500).json({ error: 'An error occurred.' })
})
```

### 概念 5：与 Apollo Server 的集成模式

Express 5 通过 `@as-integrations/express5` 的 `expressMiddleware` 将 Apollo Server 挂载为路由中间件，使 GraphQL 和 REST 共享同一个 `http.Server`。上下文工厂函数中注入了 DataLoader 实例来解决 N+1 查询问题。

## 踩坑与经验

### Express 5 vs Express 4 的关键差异

1. **通配符语法变更**：`app.all('*')` 必须改为 `app.all('*splat')`，否则启动时抛出路径解析错误
2. **`body-parser` 行为变化**：Express 5 内置的 `express.json()` 在空 body 时返回 `undefined` 而非 `{}`。项目中通过 `jsonWithDefault` 包装函数恢复了旧行为：
   ```typescript
   function jsonWithDefault(options?: bodyParser.OptionsJson) {
     const jsonParser = express.json(options)
     return (req, res, next) => {
       jsonParser(req, res, (err) => {
         if (err) return next(err)
         if (req.body === undefined) req.body = {}  // 恢复 v1 行为
         next()
       })
     }
   }
   ```
3. **Apollo 集成包变更**：Express 5 不兼容 `@as-integrations/express4`，必须使用 `@as-integrations/express5`
4. **`multer` 版本要求**：Express 5 需要 `multer@2.x`（项目使用 `^2.0.2`），`multer@1.x` 不兼容
5. **`req.ip` 行为**：Express 5 在启用 `trust proxy` 后，`req.ip` 的解析逻辑更严格，项目在 `userContext.ts` 中实现了完整的 IP 获取回退链

## 延伸学习

- [Express 5 迁移指南](https://expressjs.com/en/guide/migrating-5.html)
- [Express 5 API 参考](https://expressjs.com/en/5x/api.html)
- [Express 中间件最佳实践](https://expressjs.com/en/advanced/best-practice-performance.html)
- [path-to-regexp v8 变更](https://github.com/pillarjs/path-to-regexp/releases/tag/v8.0.0)

## 关联技术

- [→ Apollo GraphQL](graphql.md) — GraphQL 端点通过 `expressMiddleware` 挂载为 Express 中间件
- [→ Redis](redis.md) — 认证中间件通过 Redis 缓存用户信息，加速请求处理
- [→ Socket.IO](socket-io.md) — 与 Express 共享同一 `http.Server`，通过 `upgrade` 事件区分 WebSocket 协议
- [→ Authentication](../architecture/authentication.md) — JWT 认证中间件链（`ensureAuthenticated` → `attachUserToRequest`）
