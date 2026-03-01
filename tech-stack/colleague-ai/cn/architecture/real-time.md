# 实时通信架构

## 概述

Colleague AI 采用三通道实时通信架构：Socket.IO 负责系统通知和 AI Agent 交互，GraphQL Subscriptions（graphql-ws）负责结构化数据的实时推送，SSE（Server-Sent Events）负责 AI 生成内容的流式传输。三个通道通过 Redis Pub/Sub 实现跨实例消息广播，共享同一个 HTTP 服务器但通过 URL 路径分离 WebSocket 升级请求，确保在多实例部署环境下的消息一致性。

## 架构设计

```mermaid
graph TB
    subgraph Clients["客户端"]
        FE["React/Vue 前端"]
        EXT["浏览器扩展"]
    end

    subgraph Server["Express HTTP 服务器"]
        HTTP["HTTP Server"]
        Upgrade["upgrade 事件路由"]
    end

    subgraph Channels["三通道"]
        SIO["Socket.IO<br/>路径: /colleague/<br/>系统通知 + Agent"]
        GQL["graphql-ws<br/>路径: /graphql/ws<br/>数据订阅"]
        SSE["SSE<br/>路径: /api/ai/chat/v2<br/>AI 流式响应"]
    end

    subgraph Redis["Redis 集群"]
        PUB["Pub Client"]
        SUB["Sub Client"]
        Adapter["@socket.io/redis-adapter"]
    end

    FE -->|WebSocket| SIO
    FE -->|WebSocket| GQL
    FE -->|EventSource| SSE
    EXT -->|WebSocket| SIO

    HTTP --> Upgrade
    Upgrade -->|/colleague/| SIO
    Upgrade -->|/graphql/ws| GQL

    SIO --> Adapter
    Adapter --> PUB
    Adapter --> SUB
```

## 技术组成

| 技术 | 角色 | 版本 |
|------|------|------|
| Socket.IO | 双向实时通信 | 4.8.1 |
| @socket.io/redis-adapter | 多实例消息广播 | ^8.3.0 |
| graphql-ws | GraphQL 订阅传输层 | ^6.0.6 |
| graphql-subscriptions | GraphQL PubSub 引擎 | ^3.0.0 |
| ws | WebSocket 底层实现 | ^8.18.3 |
| eventsource-parser | SSE 流解析 | ^2.0.1 |
| Redis | Pub/Sub 消息总线 | ^4.6.15 |

## 实现细节

### 细节 1：Socket.IO 初始化与 Redis Adapter

Socket.IO 使用 Redis Adapter 实现跨实例消息广播，pub/sub 双客户端分别处理发布和订阅。

```typescript
// colleague-be/src/socket/socket.ts
static initSocketIO = async (server: any) => {
  this.pubClient = createClient({ url: process.env.REDIS_HOST })
  this.subClient = this.pubClient.duplicate()
  await Promise.all([this.pubClient.connect(), this.subClient.connect()])

  this.io = new Server(server, {
    cors: { origin: allowedOrigins, credentials: true },
    path: '/colleague/',
    adapter: createAdapter(this.pubClient, this.subClient),
    transports: ['websocket'],      // 仅 WebSocket，禁用轮询
    pingInterval: 25000,             // 25 秒心跳
    pingTimeout: 60000               // 60 秒超时断开
  })
}
```

### 细节 2：WebSocket 升级路由分离

HTTP 服务器通过 `upgrade` 事件按路径分发 WebSocket 连接，Socket.IO 和 GraphQL WS 共存于同一端口。

```typescript
// colleague-be/src/app.ts
const wsServer = new WebSocketServer({ noServer: true })

httpServer.on('upgrade', (request, socket, head) => {
  const { pathname } = new URL(request.url!, `http://${request.headers.host}`)

  if (pathname === '/graphql/ws') {
    wsServer.handleUpgrade(request, socket, head, (ws) => {
      wsServer.emit('connection', ws, request)
    })
  }
  // /colleague/ 路径由 Socket.IO 自动处理
})
```

### 细节 3：Socket.IO 认证中间件

每个 WebSocket 连接在握手阶段进行 JWT 认证，支持三种令牌传递方式。

```typescript
// colleague-be/src/socket/socket.ts
this.io.use(async (socket, next) => {
  try {
    let authPayload = socket.handshake.auth?.token
      || socket.handshake.headers?.authorization
    if (!authPayload) {
      authPayload = extractTokenFromCookies(socket.handshake.headers?.cookie)
    }
    const normalizedToken = authPayload.startsWith('Bearer ')
      ? authPayload.split(' ')[1] : authPayload

    const user = await getUserFromToken(normalizedToken)
    socket.data.user = user  // 用户信息附着到 socket 实例
    if (user?.email) socket.email = user.email
    next()
  } catch (err) {
    next(new Error('Authentication error'))
  }
})
```

### 细节 4：基于 Email 的房间架构

Socket.IO 使用用户 email 作为房间标识，实现精准的消息投递。

```typescript
// colleague-be/src/socket/socket.ts
// 用户加入以 email 命名的房间
socket.on('message', async (message) => {
  socket.email = email
  socket.join(email)
})

// 服务端向特定用户发送消息
static emitMessage = async (email: string) => {
  this.io.to(email).emit('message', { takeover: 'someone asking for edit' })
}

// 批量通知（分批处理避免阻塞事件循环）
static emitRefreshAccountMessage = async (emails: string[], timestamp: number) => {
  const BATCH_SIZE = 100
  for (let i = 0; i < emails.length; i += BATCH_SIZE) {
    const batch = emails.slice(i, i + BATCH_SIZE)
    batch.forEach((email) => {
      this.io.to(email).emit('message', {
        message: `REFRESH_ACCOUNT:${timestamp}`,
        type: 'system'
      })
    })
    if (i + BATCH_SIZE < emails.length) {
      await new Promise((resolve) => setImmediate(resolve))  // 让出事件循环
    }
  }
}
```

### 细节 5：GraphQL Subscriptions 认证

GraphQL WebSocket 连接通过 `connectionParams` 传递认证令牌。

```typescript
// colleague-be/src/app.ts
const serverCleanup = useServer({
  schema,
  context: async (ctx) => {
    const token = (ctx.connectionParams?.Authorization
      || ctx.connectionParams?.authorization) as string
    if (token) {
      const user = await getUserFromToken(token.replace('Bearer ', ''), undefined)
      return { user, req: { user } }
    }
    return {}
  },
  onConnect: async () => console.log('[GraphQL-WS] Client connected'),
  onDisconnect: () => console.log('[GraphQL-WS] Client disconnected')
}, wsServer)
```

## 消息类型一览

| 消息 | 通道 | 方向 | 用途 |
|------|------|------|------|
| LOGIN_REQUIRED | Socket.IO | S->C | 要求用户重新登录 |
| ROLE_CHANGED | Socket.IO | S->C | 用户角色变更通知 |
| USAGE_CHANGED | Socket.IO | S->C | 用量变更 |
| REFRESH_ACCOUNT | Socket.IO | S->C | 账户刷新 |
| ACCOUNT_DISABLED | Socket.IO | S->C | 账户禁用 |
| SUBSCRIPTION_CHANGED | Socket.IO | S->C | 订阅变更 |
| CHECK_USAGE_LIMIT_REACHED | Socket.IO | S->C | 用量达限 |
| LESSON_PLAN_ASSIGNED | Socket.IO | S->C | 课程计划分配 |
| FILES_UPLOADED | Socket.IO | S->C | 文件上传完成 |
| PRAISE_NOTIFICATION | Socket.IO | S->C | 表扬通知 |
| AI 流式响应 | SSE | S->C | AI 生成内容 |
| gemini-live:* | Socket.IO | 双向 | Gemini 实时语音 |

## 关键概念

1. **三通道职责分离**：Socket.IO 处理系统事件通知，GraphQL Subscriptions 处理结构化数据变更，SSE 处理 AI 流式响应，各通道专注于自己最擅长的场景
2. **Redis Adapter 跨实例广播**：多实例部署时，Socket.IO 通过 Redis Pub/Sub 确保消息能到达任意实例上的目标用户
3. **noServer 模式共存**：WebSocket Server 使用 `noServer: true` 避免与 Socket.IO 冲突，通过手动 `upgrade` 事件路由实现路径级别的分发
4. **批量消息节流**：向大量用户发送通知时，每 100 个用户一批，批间通过 `setImmediate` 让出事件循环，避免长时间阻塞
5. **Gemini Live 实时语音**：通过 Socket.IO 桥接 Gemini Live API 的 WebSocket 连接，实现浏览器到 Google AI 的实时语音对话

## 踩坑与经验

- **Redis 连接恢复联动**：当 Socket.IO 的 Redis 连接恢复时，会主动触发 `RedisConnectionManager` 的重连，确保所有 Redis 使用者同步恢复
- **WebSocket 仅模式**：`transports: ['websocket']` 禁用了 Socket.IO 的长轮询降级，要求客户端必须支持 WebSocket，在教育网络环境中偶尔会遇到代理问题 [推断]
- **Cookie 令牌提取**：除 auth payload 和 header 外，还支持从 Cookie (`COLLEAGUE_TOKEN`) 中提取令牌，兼容某些无法设置 WebSocket header 的客户端场景
- **事件监听器泄漏**：`EventEmitter.defaultMaxListeners` 设置为 10000，因为大量 Socket.IO 连接和 GraphQL 订阅会创建大量监听器

## 延伸学习

- [Socket.IO v4 文档](https://socket.io/docs/v4/)
- [Socket.IO Redis Adapter](https://socket.io/docs/v4/redis-adapter/)
- [graphql-ws 规范](https://github.com/enisdenjo/graphql-ws)
- [SSE 规范 (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)

## 关联技术

- [Socket.IO](../backend/socket-io.md) - Socket.IO 服务端详细配置
- [Redis](../backend/redis.md) - Pub/Sub 和 Adapter 后端
- [GraphQL](../backend/graphql.md) - Subscriptions 数据模型
