# Real-Time Communication Architecture

## Overview

Colleague AI employs a three-channel real-time communication architecture: Socket.IO handles system notifications and AI Agent interactions, GraphQL Subscriptions (graphql-ws) handles structured data real-time push, and SSE (Server-Sent Events) handles AI-generated content streaming. The three channels achieve cross-instance message broadcasting through Redis Pub/Sub, sharing the same HTTP server but separating WebSocket upgrade requests via URL paths, ensuring message consistency in multi-instance deployment environments.

## Architecture Design

```mermaid
graph TB
    subgraph Clients["Clients"]
        FE["React/Vue Frontend"]
        EXT["Browser Extension"]
    end

    subgraph Server["Express HTTP Server"]
        HTTP["HTTP Server"]
        Upgrade["upgrade Event Routing"]
    end

    subgraph Channels["Three Channels"]
        SIO["Socket.IO<br/>Path: /colleague/<br/>System Notifications + Agent"]
        GQL["graphql-ws<br/>Path: /graphql/ws<br/>Data Subscriptions"]
        SSE["SSE<br/>Path: /api/ai/chat/v2<br/>AI Streaming Responses"]
    end

    subgraph Redis["Redis Cluster"]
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

## Technology Components

| Technology | Role | Version |
|------------|------|---------|
| Socket.IO | Bidirectional real-time communication | 4.8.1 |
| @socket.io/redis-adapter | Multi-instance message broadcasting | ^8.3.0 |
| graphql-ws | GraphQL subscription transport layer | ^6.0.6 |
| graphql-subscriptions | GraphQL PubSub engine | ^3.0.0 |
| ws | Underlying WebSocket implementation | ^8.18.3 |
| eventsource-parser | SSE stream parsing | ^2.0.1 |
| Redis | Pub/Sub message bus | ^4.6.15 |

## Implementation Details

### Detail 1: Socket.IO Initialization with Redis Adapter

Socket.IO uses a Redis Adapter for cross-instance message broadcasting, with separate pub/sub dual clients handling publishing and subscribing respectively.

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
    transports: ['websocket'],      // WebSocket only, polling disabled
    pingInterval: 25000,             // 25-second heartbeat
    pingTimeout: 60000               // 60-second timeout disconnect
  })
}
```

### Detail 2: WebSocket Upgrade Route Separation

The HTTP server dispatches WebSocket connections by path via the `upgrade` event, allowing Socket.IO and GraphQL WS to coexist on the same port.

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
  // /colleague/ path is automatically handled by Socket.IO
})
```

### Detail 3: Socket.IO Authentication Middleware

Each WebSocket connection undergoes JWT authentication during the handshake phase, supporting three token delivery methods.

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
    socket.data.user = user  // User info attached to socket instance
    if (user?.email) socket.email = user.email
    next()
  } catch (err) {
    next(new Error('Authentication error'))
  }
})
```

### Detail 4: Email-Based Room Architecture

Socket.IO uses the user's email as the room identifier for precise message delivery.

```typescript
// colleague-be/src/socket/socket.ts
// User joins a room named by email
socket.on('message', async (message) => {
  socket.email = email
  socket.join(email)
})

// Server sends message to a specific user
static emitMessage = async (email: string) => {
  this.io.to(email).emit('message', { takeover: 'someone asking for edit' })
}

// Batch notifications (processed in batches to avoid blocking the event loop)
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
      await new Promise((resolve) => setImmediate(resolve))  // Yield to event loop
    }
  }
}
```

### Detail 5: GraphQL Subscriptions Authentication

GraphQL WebSocket connections pass authentication tokens via `connectionParams`.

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

## Message Type Overview

| Message | Channel | Direction | Purpose |
|---------|---------|-----------|---------|
| LOGIN_REQUIRED | Socket.IO | S->C | Require user re-login |
| ROLE_CHANGED | Socket.IO | S->C | User role change notification |
| USAGE_CHANGED | Socket.IO | S->C | Usage change |
| REFRESH_ACCOUNT | Socket.IO | S->C | Account refresh |
| ACCOUNT_DISABLED | Socket.IO | S->C | Account disabled |
| SUBSCRIPTION_CHANGED | Socket.IO | S->C | Subscription change |
| CHECK_USAGE_LIMIT_REACHED | Socket.IO | S->C | Usage limit reached |
| LESSON_PLAN_ASSIGNED | Socket.IO | S->C | Lesson plan assignment |
| FILES_UPLOADED | Socket.IO | S->C | File upload complete |
| PRAISE_NOTIFICATION | Socket.IO | S->C | Praise notification |
| AI streaming response | SSE | S->C | AI-generated content |
| gemini-live:* | Socket.IO | Bidirectional | Gemini real-time voice |

## Key Concepts

1. **Three-Channel Responsibility Separation**: Socket.IO handles system event notifications, GraphQL Subscriptions handles structured data changes, and SSE handles AI streaming responses -- each channel focuses on its most suitable scenario
2. **Redis Adapter Cross-Instance Broadcasting**: In multi-instance deployments, Socket.IO ensures messages reach target users on any instance via Redis Pub/Sub
3. **noServer Mode Coexistence**: The WebSocket Server uses `noServer: true` to avoid conflicts with Socket.IO, enabling path-level dispatch through manual `upgrade` event routing
4. **Batch Message Throttling**: When sending notifications to large numbers of users, messages are processed in batches of 100, with `setImmediate` yielding the event loop between batches to avoid prolonged blocking
5. **Gemini Live Real-Time Voice**: Socket.IO bridges the Gemini Live API's WebSocket connection, enabling real-time voice conversations from the browser to Google AI

## Pitfalls & Lessons Learned

- **Redis Connection Recovery Coordination**: When Socket.IO's Redis connection recovers, it proactively triggers `RedisConnectionManager` reconnection, ensuring all Redis consumers recover in sync
- **WebSocket-Only Mode**: `transports: ['websocket']` disables Socket.IO's long-polling fallback, requiring clients to support WebSocket; this occasionally causes proxy issues in educational network environments [Inferred]
- **Cookie Token Extraction**: In addition to auth payload and header, the system supports extracting tokens from cookies (`COLLEAGUE_TOKEN`), accommodating certain client scenarios where WebSocket headers cannot be set
- **Event Listener Leaks**: `EventEmitter.defaultMaxListeners` is set to 10000 because the large number of Socket.IO connections and GraphQL subscriptions creates a high volume of listeners

## Further Learning

- [Socket.IO v4 Documentation](https://socket.io/docs/v4/)
- [Socket.IO Redis Adapter](https://socket.io/docs/v4/redis-adapter/)
- [graphql-ws Specification](https://github.com/enisdenjo/graphql-ws)
- [SSE Specification (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)

## Related Technologies

- [Socket.IO](../backend/socket-io.md) - Socket.IO server-side detailed configuration
- [Redis](../backend/redis.md) - Pub/Sub and Adapter backend
- [GraphQL](../backend/graphql.md) - Subscriptions data model
