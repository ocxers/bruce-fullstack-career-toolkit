# 数据流全景

## 概述

Colleague AI 的数据在多层架构中流动：前端通过 Apollo Client 发起 GraphQL 查询，经 Express 中间件链到达 Apollo Server 的 Resolver，Resolver 调用 Model 层查询 Elasticsearch；AI 生成走 REST 路由，通过 SSE 流式返回；后台任务通过 BullMQ 异步处理；文件上传经 Multer 接收后存入 S3。本文通过四条核心数据流的序列图，展示请求从客户端到服务端再到数据存储的完整路径。

## 数据流 1：GraphQL 查询

```mermaid
sequenceDiagram
    participant FE as React 前端<br/>(Apollo Client)
    participant CORS as CORS 中间件
    participant Apollo as Apollo Server<br/>(expressMiddleware)
    participant Directive as Schema 指令<br/>(@auth/@orgAuth)
    participant Resolver as GraphQL Resolver
    participant Loader as DataLoader
    participant Model as ES Model
    participant ES as Elasticsearch

    FE->>CORS: POST /graphql<br/>{query, variables}
    CORS->>Apollo: 传递请求
    Apollo->>Apollo: 构建 context<br/>(userLoader, lessonPlanLoader)
    Apollo->>Directive: 执行 Schema 指令
    Directive->>Directive: @auth: attachUserToRequest()
    Directive->>Directive: 验证 JWT + Redis 缓存
    Directive->>Resolver: 授权通过，执行 resolver
    Resolver->>Loader: userLoader.load(userId)
    Loader->>Model: 批量查询 (DataLoader 去重)
    Model->>ES: ESHelpers.get(indexName, query)
    ES-->>Model: 搜索结果
    Model-->>Loader: 格式化数据
    Loader-->>Resolver: 用户数据
    Resolver-->>Apollo: resolver 返回值
    Apollo-->>FE: JSON 响应<br/>{data: {...}}
```

**关键路径说明**：

- **Context 构建**：每个 GraphQL 请求创建独立的 `userLoader` 和 `lessonPlanByRelatedIdLoader`，利用 DataLoader 在单次请求内自动去重和批量化
- **指令拦截**：`@auth` 指令在 resolver 执行前验证用户身份，`@orgAuth` 检查组织权限，`@superAuth` 限制超级管理员操作

```typescript
// colleague-be/src/app.ts
expressMiddleware(server, {
  context: async ({ req, res }) => ({
    req, res,
    userLoader: createUserLoader(),
    lessonPlanByRelatedIdLoader: createLessonPlanByRelatedIdLoader()
  })
})
```

## 数据流 2：AI 生成（流式响应）

```mermaid
sequenceDiagram
    participant FE as 前端
    participant Auth as ensureAuthenticated
    participant Sub as subscriptionCheck
    participant Router as /api/ai/chat/v2
    participant Controller as NewAIController
    participant Resolver as aiProviderResolver
    participant SDK as AI SDK<br/>(OpenAI/Claude/Gemini)
    participant SSE as SSE 响应流
    participant Socket as Socket.IO

    FE->>Auth: POST /api/ai/chat/v2<br/>(Authorization: Bearer token)
    Auth->>Auth: JWT 验证 + Redis 用户缓存
    Auth->>Sub: 传递已认证请求
    Sub->>Sub: getCreditBreakdown()
    alt 额度已用完
        Sub-->>FE: SSE: {error: "LIMIT_REACHED"}
        Sub->>Socket: emitCheckUsageLimitMessage
    else 额度充足
        Sub->>Router: next()
    end
    Router->>Controller: chatV2(req, res)
    Controller->>Resolver: resolveAiProvider(type, isAgent, user)
    Resolver->>Resolver: 优先级链解析供应商
    Resolver-->>Controller: AiProvider 配置
    Controller->>SDK: 创建流式请求<br/>(stream: true)
    SDK-->>Controller: 流式响应 chunks

    loop 每个 chunk
        Controller->>SSE: res.write("data: {...}\n\n")
        SSE-->>FE: EventSource 接收 chunk
    end

    Controller->>SSE: res.write("data: [DONE]\n\n")
    Controller->>Controller: 保存对话记录到 ES
    SSE-->>FE: 流结束

    Note over Sub,Socket: 请求完成后异步检查用量
    Sub->>Socket: emitCheckUsageLimitMessage
```

**关键路径说明**：

- **中间件链**：`ensureAuthenticated` → `appendConfigToRequest` → `subscriptionCheckMiddleware` → `chromeExtensionLoggingMiddleware` → 路由处理器
- **流式响应**：通过 `res.writeHead(200, { 'Content-Type': 'text/event-stream' })` 建立 SSE 连接，AI SDK 的每个 chunk 实时推送到客户端
- **异步用量检查**：`res.on('finish')` 回调在响应完成后 1 秒异步通知前端检查用量变化

```typescript
// colleague-be/src/app.ts (中间件链)
app.use('/api/',
  [ensureAuthenticated,
   appendConfigToRequest,
   subscriptionCheckMiddleware,
   chromeExtensionLoggingMiddleware],
  routes.authRoutes
)
```

## 数据流 3：后台任务（BullMQ）

```mermaid
sequenceDiagram
    participant API as API 请求
    participant Service as SlidesGenerationService
    participant Queue as BullMQ Queue<br/>(Redis)
    participant Worker as BullMQ Worker
    participant AI as AI Provider
    participant ES as Elasticsearch
    participant S3 as AWS S3
    participant Socket as Socket.IO

    API->>Service: 发起幻灯片生成
    Service->>Queue: queue.add("generate-slide",<br/>{lessonPlanId, pageIndex})
    Queue->>Queue: 存入 Redis 队列

    Worker->>Queue: 获取任务
    Queue-->>Worker: 任务数据
    Worker->>AI: AI 生成内容
    AI-->>Worker: 生成结果
    Worker->>ES: 更新 LessonPlan 数据
    Worker->>S3: 上传生成的资源

    alt 任务成功
        Worker->>Queue: 标记完成
        Worker->>Socket: 通知用户进度更新
    else 任务失败
        Worker->>Queue: 标记失败/重试
        Worker->>ES: 记录错误日志
    end

    Note over Service,Worker: 支持任务恢复机制
    Service->>Queue: recoverPendingTasks()
    Queue-->>Service: 查找未完成任务
    Service->>Queue: 重新入队
```

**关键路径说明**：

- **队列管理**：BullMQ 以 Redis 为后端存储任务队列，支持优先级、延迟执行、重试等高级特性
- **任务恢复**：`recoverPendingTasks()` 在服务启动时检查上次意外中断的任务并重新入队 [推断]
- **进度通知**：Worker 处理完成后通过 Socket.IO 通知用户，实现异步任务的实时反馈

```typescript
// colleague-be/src/services/slides/helpers/jobsHelper.ts [推断]
import { Queue, Worker } from 'bullmq'

const slideQueue = new Queue('slide-generation', {
  connection: { host: process.env.REDIS_HOST }
})

const worker = new Worker('slide-generation', async (job) => {
  const { lessonPlanId, pageIndex } = job.data
  // AI 生成 → 保存 → 通知
}, { connection: { host: process.env.REDIS_HOST } })
```

## 数据流 4：文件上传

```mermaid
sequenceDiagram
    participant FE as 前端
    participant Auth as 认证中间件
    participant Multer as Multer<br/>(磁盘存储)
    participant Controller as UploadController
    participant Sharp as Sharp<br/>(图片压缩)
    participant Office as officeparser
    participant S3 as AWS S3
    participant ES as Elasticsearch

    FE->>Auth: POST /api/file<br/>(multipart/form-data)
    Auth->>Auth: JWT 认证
    Auth->>Multer: 传递到文件路由
    Multer->>Multer: 保存到 uploads/<br/>(nanoid 文件名)

    alt 本地文件上传
        Multer->>Controller: req.file 就绪
        Controller->>Controller: fs.readFile(filePath)
    else 远程 URL
        Controller->>Controller: axios.get(remoteFileUrl)
    else Data URL (Base64)
        Controller->>Controller: Buffer.from(base64, 'base64')
    end

    alt 图片文件 > 5MB
        Controller->>Sharp: 压缩 + 缩放
        Sharp-->>Controller: 压缩后 Buffer
    end

    Controller->>S3: Upload (AWS4 签名)<br/>路径: /{folder}/colleague/{uid}/documents/
    S3-->>Controller: Location URL

    alt parse=true 且为文档格式
        Controller->>Office: parseOfficeAsync(buffer)
        Office-->>Controller: 提取的文本内容
    end

    Controller->>Controller: fs.unlink(临时文件)
    Controller-->>FE: {url, content, fileExtension, size}
```

**关键路径说明**：

- **三来源统一处理**：`loadFile()` 函数统一处理本地上传、远程 URL、Data URL 三种输入
- **上传即解析**：`parse` 查询参数控制是否在上传时同时提取文档文本
- **临时文件清理**：`finally` 块确保 Multer 创建的临时文件在任何情况下都被删除

```typescript
// colleague-be/src/routes/index.ts
// 公开路由（无需认证）
publicRoutes.use('/upload', uploadPublicApi)
publicRoutes.use('/file', filePublicApi)

// 认证路由
authRoutes.use('/upload', uploadApi)
authRoutes.use('/file', fileApi)
```

## 请求中间件链全景

```mermaid
flowchart LR
    subgraph Public["公开路由 /api/public/"]
        P1["upload"] --> P2["file"]
        P2 --> P3["sso"]
        P3 --> P4["lti"]
        P4 --> P5["image-proxy"]
    end

    subgraph Auth["认证路由 /api/"]
        A0["ensureAuthenticated"]
        A1["appendConfigToRequest"]
        A2["subscriptionCheckMiddleware"]
        A3["chromeExtensionLogging"]
        A0 --> A1 --> A2 --> A3
    end

    subgraph Routes["API 路由"]
        R1["cloud"] --> R2["operation"]
        R2 --> R3["email"]
        R3 --> R4["upload"]
        R4 --> R5["file"]
        R5 --> R6["ai"]
        R6 --> R7["speech"]
        R7 --> R8["agent"]
        R8 --> R9["insight"]
        R9 --> R10["coredocs"]
        R10 --> R11["research"]
    end

    subgraph GraphQL["GraphQL /graphql"]
        G1["CORS"]
        G2["express.json()"]
        G3["expressMiddleware"]
        G4["Schema 指令"]
        G1 --> G2 --> G3 --> G4
    end

    subgraph Special["特殊路由"]
        S1["stripe-webhook<br/>(raw body)"]
        S2["quick-save<br/>(multer + auth)"]
        S3["healthz"]
    end

    Auth --> Routes
```

## 关键概念

1. **双协议并行**：REST API 处理文件上传和 AI 流式响应（适合流式传输），GraphQL 处理结构化数据查询和变更（适合复杂数据获取），两者共享同一认证体系
2. **DataLoader 批量优化**：GraphQL 请求内使用 DataLoader 自动合并重复查询，一个包含多个用户引用的列表查询只会产生一次批量数据库调用
3. **SSE 流式架构**：AI 生成不使用 WebSocket 而使用 SSE，因为它是单向的（服务端到客户端）、基于 HTTP（穿透代理）、自动重连，且更适合 REST 中间件链
4. **异步任务解耦**：耗时操作（幻灯片生成、教育内容索引、消息编码）通过 BullMQ 队列异步处理，API 请求立即返回，避免超时
5. **中间件链分层**：公开路由跳过认证，认证路由经过四层中间件（认证 → 配置 → 订阅检查 → 日志），GraphQL 路由使用独立的 CORS 和 JSON 解析

## 踩坑与经验

- **body-parser v2 兼容性**：Express 5 的 `express.json()` 不再默认设置 `req.body = {}`，通过 `jsonWithDefault()` 包装器恢复旧行为，避免下游代码的 undefined 检查
- **200MB body 限制**：`express.json({ limit: '200mb' })` 支持大型 AI 请求（如包含 Base64 图片），同时保留 `rawBody` 供 Stripe Webhook 签名验证
- **SSE 错误处理**：如果 SSE 响应已经开始发送（`res.headersSent === true`），全局错误中间件不再尝试发送 JSON 错误，而是传递给 Express 默认处理
- **Stripe Webhook 特殊处理**：Stripe 需要原始请求体进行签名验证，因此在 JSON body-parser 之前注册，使用 `express.raw({ type: 'application/json' })`

## 延伸学习

- [Apollo Server Express 集成](https://www.apollographql.com/docs/apollo-server/api/express-middleware)
- [DataLoader 模式](https://github.com/graphql/dataloader)
- [BullMQ 文档](https://docs.bullmq.io/)
- [Server-Sent Events 规范](https://html.spec.whatwg.org/multipage/server-sent-events.html)

## 关联技术

- [GraphQL](../backend/graphql.md) - GraphQL Schema 和 Resolver 设计
- [Express](../backend/express.md) - 中间件链和路由配置
- [Elasticsearch](../backend/elasticsearch.md) - 数据模型和查询
- [BullMQ](../backend/bullmq.md) - 后台任务队列
- [实时通信](real-time.md) - Socket.IO 和 SSE 通道
