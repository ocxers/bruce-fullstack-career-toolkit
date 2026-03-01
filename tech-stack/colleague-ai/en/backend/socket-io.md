# Socket.IO

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://socket.io/ |
| Documentation | https://socket.io/docs/v4/ |
| GitHub | https://github.com/socketio/socket.io |
| Version in Project | `socket.io 4.8.1` (colleague-be), `socket.io-client ^4.7.2` (colleague-fe), `@socket.io/redis-adapter ^8.3.0` (colleague-be) |
| Layer | Backend + Frontend |
| License | MIT |

## What Is It?

Socket.IO is an event-driven, real-time bidirectional communication library that provides advanced features on top of WebSocket, including auto-reconnection, rooms, namespaces, and broadcasting. Core features:

1. **Transport Layer Abstraction** -- Automatically falls back between WebSocket and HTTP Long Polling (this project enforces WebSocket only)
2. **Rooms and Broadcasting** -- Built-in Room mechanism for pushing messages to specific users or user groups
3. **Horizontal Scaling** -- Supports message synchronization across multiple server instances via Redis Adapter

## Why Was It Chosen?

Colleague AI's core interaction scenarios -- AI conversation streaming output, system notification push, and collaborative state synchronization -- all require the server to proactively push data to clients. Socket.IO provides out-of-the-box room management, disconnection recovery, and multi-instance broadcasting capabilities on top of native WebSocket.

| Comparison | Socket.IO | Native WebSocket | Server-Sent Events (SSE) |
|--------|-----------|---------------|--------------------------|
| Communication Direction | Bidirectional | Bidirectional | Server-to-client only |
| Auto-Reconnection | Built-in | Must implement manually | Built into browser |
| Rooms/Broadcasting | Built-in Room mechanism | Must implement manually | Not supported |
| Multi-Instance Scaling | Redis Adapter | Requires external solution | Requires external solution |
| Protocol Overhead | Slightly higher (custom protocol headers) | Minimal | Medium |
| Binary Support | Supported | Native support | Not supported |
| Browser Compatibility | Excellent (auto-fallback) | Modern browsers | Modern browsers (except IE) |
| Use Cases | Complex real-time applications | Simple bidirectional communication | One-way streaming push |

## How Is It Used in the Project?

### Use Case 1: AI Conversation Streaming Push

When an AI Agent processes a conversation task, streaming output is pushed to the frontend in real time via Socket.IO. Each conversation has its own Room (using conversationId as the Room name):

```typescript
// colleague-be/src/socket/agentChatSocket.ts (simplified)
socket.on('join-agent-conversation', async ({ conversationId }) => {
  socket.join(conversationId)
})

// Agent output broadcast via Room
SocketIOServices.io
  .to(conversationId)
  .emit('ai-response-stream', outputMessage)
```

### Use Case 2: System Notifications and State Synchronization

The project uses email as the user Room identifier, implementing rich system-level push notifications:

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

Push notification types covered include: login required, role changes, subscription changes, usage changes, account refresh, account disabled, lesson plan assignment, file upload completion, commendation notifications, and more.

### Use Case 3: Redis Adapter Multi-Instance Broadcasting

Socket.IO is connected to Redis via `@socket.io/redis-adapter`, enabling multiple backend instances to share Room information and broadcast messages across instances:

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

### Use Case 4: Gemini Live Real-time Audio/Video [Inferred]

The project integrates a Gemini Live API Socket handler, transmitting real-time audio/video interaction data through Socket.IO:

```typescript
// colleague-be/src/socket/socket.ts
const { handleGeminiLiveConnection } = require('@/socket/geminiLiveHandler')
handleGeminiLiveConnection(socket)
```

## Key Concepts

### 1. Room Architecture (Dual-Layer Rooms)

The project adopts a dual-layer Room design:
- **User-Level Room** -- Keyed by email, used for system notifications (login required, role changes, etc.)
- **Conversation-Level Room** -- Keyed by conversationId, used for AI conversation streaming output

Users automatically join the email Room upon connection, and join a conversationId Room when initiating an AI conversation.

### 2. Authentication Middleware

Socket.IO connections use the same JWT authentication as the REST API, supporting three token delivery methods:

```typescript
// 1. socket.handshake.auth.token
// 2. socket.handshake.headers.authorization (Bearer Token)
// 3. Cookie: COLLEAGUE_TOKEN
```

### 3. Forced WebSocket Transport

The project disables HTTP Long Polling fallback, using WebSocket only:

```typescript
transports: ['websocket']
```

This reduces unnecessary protocol overhead but requires the deployment environment (load balancer) to support WebSocket.

### 4. Heartbeat Configuration

`pingInterval: 25000` and `pingTimeout: 60000` balance the timeliness of connection detection with tolerance for network fluctuations.

### 5. Claude Agent SDK User Input Channel

The project uses Redis Pub/Sub (not Socket.IO direct broadcasting) to subscribe to Agent user input requests, then pushes to the frontend via Socket.IO to await user responses:

```typescript
// colleague-be/src/socket/socket.ts
subscribeToUserInputRequests().catch((err) => {
  console.error('Failed to subscribe to user input requests:', err)
})
```

## Pitfalls & Lessons Learned

1. **Redis Adapter Requires Independent Connections** -- Socket.IO's Redis Adapter needs its own pub/sub connection pair, which cannot be shared with CacheService or RedisPubSubAdapter
2. **Bulk Push Optimization** -- `emitRefreshAccountMessage` processes large user sets in batches (100 per batch), with `setImmediate` between batches to yield the event loop
3. **State Recovery After Reconnection** -- After users reconnect, the system checks for missed `refreshAccountRequired` notifications and resends them
4. **Connection Coordination** -- When Socket.IO's Redis connection recovers, it proactively triggers `RedisConnectionManager` reconnection to ensure the entire Redis ecosystem is consistently available
5. **WebSocket-Only Deployment Requirements** -- After disabling Long Polling, reverse proxies like AWS ALB / Nginx must be properly configured for WebSocket upgrade, otherwise connections will fail

## Further Learning

- [Socket.IO Official Tutorial](https://socket.io/get-started/chat)
- [Socket.IO Redis Adapter Documentation](https://socket.io/docs/v4/redis-adapter/)
- [WebSocket Protocol RFC 6455](https://datatracker.ietf.org/doc/html/rfc6455)
- [Socket.IO Horizontal Scaling Solutions](https://socket.io/docs/v4/using-multiple-nodes/)
- [Real-time Application Architecture Design Patterns](https://www.oreilly.com/library/view/designing-real-time/9781098137236/)

## Related Technologies

- [Redis](./redis.md) -- Serves as the Pub/Sub backend for Socket.IO Redis Adapter
- [Express](./express.md) -- Socket.IO is mounted on the Express HTTP Server
- [Real-time Architecture](../architecture/real-time.md) -- Socket.IO's role in the overall real-time architecture [Inferred]
