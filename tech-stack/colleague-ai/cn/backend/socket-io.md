# Socket.IO

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://socket.io/ |
| 官方文档 | https://socket.io/docs/v4/ |
| GitHub | https://github.com/socketio/socket.io |
| 项目中的版本 | `socket.io 4.8.1` (colleague-be), `socket.io-client ^4.7.2` (colleague-fe), `@socket.io/redis-adapter ^8.3.0` (colleague-be) |
| 所属层级 | 后端 + 前端 |
| 许可证 | MIT |

## 是什么？

Socket.IO 是一个基于事件驱动的实时双向通信库，在 WebSocket 之上提供了自动重连、房间（Room）、命名空间、广播等高级功能。核心特点：

1. **传输层抽象** -- 自动在 WebSocket、HTTP Long Polling 之间降级切换（本项目强制使用 WebSocket）
2. **房间与广播** -- 内置 Room 机制，可以向特定用户或用户组推送消息
3. **水平扩展** -- 通过 Redis Adapter 支持多服务器实例间的消息同步

## 为什么选它？

Colleague AI 的核心交互场景 -- AI 对话流式输出、系统通知推送、协作状态同步 -- 都需要服务端主动向客户端推送数据。Socket.IO 在原生 WebSocket 之上提供了开箱即用的房间管理、断线重连和多实例广播能力。

| 对比项 | Socket.IO | 原生 WebSocket | Server-Sent Events (SSE) |
|--------|-----------|---------------|--------------------------|
| 通信方向 | 双向 | 双向 | 仅服务端→客户端 |
| 自动重连 | 内置 | 需自行实现 | 浏览器内置 |
| 房间/广播 | 内置 Room 机制 | 需自行实现 | 不支持 |
| 多实例扩展 | Redis Adapter | 需外部方案 | 需外部方案 |
| 协议开销 | 略高（自定义协议头） | 最小 | 中等 |
| 二进制支持 | 支持 | 原生支持 | 不支持 |
| 浏览器兼容性 | 极好（自动降级） | 现代浏览器 | 现代浏览器（除 IE） |
| 适用场景 | 复杂实时应用 | 简单双向通信 | 单向流式推送 |

## 在项目中怎么用的？

### 使用场景 1：AI 对话流式推送

当 AI Agent 处理对话任务时，流式输出通过 Socket.IO 实时推送到前端。每个对话有独立的 Room（以 conversationId 为 Room 名称）：

```typescript
// colleague-be/src/socket/agentChatSocket.ts（精简示意）
socket.on('join-agent-conversation', async ({ conversationId }) => {
  socket.join(conversationId)
})

// Agent 输出通过 Room 广播
SocketIOServices.io
  .to(conversationId)
  .emit('ai-response-stream', outputMessage)
```

### 使用场景 2：系统通知与状态同步

项目使用 email 作为用户 Room 的标识，实现了丰富的系统级推送：

```typescript
// colleague-be/src/socket/socket.ts
class SocketIOServices {
  static emitLoginRequiredMessage = async (emails: string[]) => {
    emails.forEach((email) => {
      this.io.to(email).emit('message', {
        message: 'LOGIN_REQUIRED', type: 'system'
      })
    })
  }

  static emitSubscriptionChangedMessage = async (emails: string[]) => { /* ... */ }
  static emitRoleChangedMessage = async (emails: string[]) => { /* ... */ }
  static emitUsageChanged = async (emails: string[], usage: string) => { /* ... */ }
  static emitRefreshAccountMessage = async (emails: string[], timestamp: number) => { /* ... */ }
  static emitNotification = async (email, title, type, content) => { /* ... */ }
}
```

覆盖的推送类型包括：登录要求、角色变更、订阅变更、用量变化、账户刷新、账户禁用、课程计划分配、文件上传完成、表扬通知等。

### 使用场景 3：Redis Adapter 多实例广播

通过 `@socket.io/redis-adapter` 将 Socket.IO 连接到 Redis，使得多个后端实例可以共享 Room 信息并跨实例广播消息：

```typescript
// colleague-be/src/socket/socket.ts
import { createAdapter } from '@socket.io/redis-adapter'

this.io = new Server(server, {
  cors: { origin: allowedOrigins, credentials: true },
  path: '/colleague/',
  adapter: createAdapter(this.pubClient, this.subClient),
  transports: ['websocket'],
  pingInterval: 25000,
  pingTimeout: 60000
})
```

### 使用场景 4：Gemini Live 实时音视频 [推断]

项目集成了 Gemini Live API 的 Socket 处理器，通过 Socket.IO 传输实时音视频交互数据：

```typescript
// colleague-be/src/socket/socket.ts
const { handleGeminiLiveConnection } = require('@/socket/geminiLiveHandler')
handleGeminiLiveConnection(socket)
```

## 关键概念

### 1. Room 架构（双层 Room）

项目采用双层 Room 设计：
- **用户级 Room** -- 以 email 为 key，用于系统通知（登录要求、角色变更等）
- **会话级 Room** -- 以 conversationId 为 key，用于 AI 对话流式输出

用户连接时自动加入 email Room，发起 AI 对话时加入 conversationId Room。

### 2. 认证中间件

Socket.IO 连接使用与 REST API 相同的 JWT 认证，支持三种 Token 传递方式：

```typescript
// 1. socket.handshake.auth.token
// 2. socket.handshake.headers.authorization (Bearer Token)
// 3. Cookie 中的 COLLEAGUE_TOKEN
```

### 3. 强制 WebSocket 传输

项目禁用了 HTTP Long Polling 降级，只使用 WebSocket：

```typescript
transports: ['websocket']
```

这减少了不必要的协议开销，但要求部署环境（负载均衡器）必须支持 WebSocket。

### 4. 心跳配置

`pingInterval: 25000` 和 `pingTimeout: 60000` 平衡了连接检测的及时性和网络波动的容忍度。

### 5. Claude Agent SDK 用户输入通道

项目使用 Redis Pub/Sub（非 Socket.IO 直接广播）订阅 Agent 的用户输入请求，然后通过 Socket.IO 推送到前端等待用户响应：

```typescript
// colleague-be/src/socket/socket.ts
subscribeToUserInputRequests().catch((err) => {
  console.error('Failed to subscribe to user input requests:', err)
})
```

## 踩坑与经验

1. **Redis Adapter 需要独立连接** -- Socket.IO 的 Redis Adapter 需要自己的 pub/sub 连接对，不能与 CacheService 或 RedisPubSubAdapter 共用
2. **大批量推送优化** -- `emitRefreshAccountMessage` 对大量用户分批处理（每批 100），批间使用 `setImmediate` 让出事件循环
3. **断线重连后的状态恢复** -- 用户重连后检查是否有遗漏的 `refreshAccountRequired` 通知并补发
4. **连接协调** -- Socket.IO 的 Redis 连接恢复时会主动触发 `RedisConnectionManager` 重连，确保整个 Redis 生态一致可用
5. **WebSocket Only 的部署要求** -- 禁用 Long Polling 后，AWS ALB / Nginx 等反向代理必须正确配置 WebSocket 升级，否则连接会失败

## 延伸学习

- [Socket.IO 官方教程](https://socket.io/get-started/chat)
- [Socket.IO Redis Adapter 文档](https://socket.io/docs/v4/redis-adapter/)
- [WebSocket 协议 RFC 6455](https://datatracker.ietf.org/doc/html/rfc6455)
- [Socket.IO 水平扩展方案](https://socket.io/docs/v4/using-multiple-nodes/)
- [实时应用架构设计模式](https://www.oreilly.com/library/view/designing-real-time/9781098137236/)

## 关联技术

- [Redis](./redis.md) -- 作为 Socket.IO Redis Adapter 的 Pub/Sub 后端
- [Express](./express.md) -- Socket.IO 挂载在 Express HTTP Server 上
- [实时架构](../architecture/real-time.md) -- Socket.IO 在整体实时架构中的角色 [推断]
