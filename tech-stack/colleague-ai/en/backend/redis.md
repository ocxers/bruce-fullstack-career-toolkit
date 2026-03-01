# Redis

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://redis.io/ |
| Documentation | https://redis.io/docs/ |
| GitHub | https://github.com/redis/redis |
| npm Package (Node Client) | https://www.npmjs.com/package/redis |
| Version in Project | `redis ^4.6.15` (colleague-be), `redis ^4.6.0` (colleague-agent), `@socket.io/redis-adapter ^8.3.0` (colleague-be) |
| Layer | Backend |
| License | Redis Source Available License v2 / Server Side Public License v1 (Redis 7.4+); Node Client: MIT |

## What Is It?

Redis is a high-performance, in-memory key-value store database that supports multiple data structures (String, Hash, Set, List, Sorted Set, etc.). Core features:

1. **Sub-millisecond Latency** -- All data operates in memory, enabling extremely fast read/write speeds
2. **Rich Data Structures** -- More than a simple KV store; also supports set operations, Pub/Sub, Lua scripting, etc.
3. **Multi-functional Roles** -- A single instance can simultaneously serve as cache, message broker, task queue backend, and more

## Why Was It Chosen?

In the Colleague AI project, Redis serves three key roles: user caching (CacheService), cross-instance communication (Pub/Sub), and task queue backend (BullMQ). Choosing Redis allows a single piece of infrastructure to fulfill all three needs simultaneously, reducing operational complexity.

| Comparison | Redis | Memcached |
|--------|-------|-----------|
| Data Structures | String/Hash/Set/List/Stream, etc. | String only |
| Persistence | Optional RDB + AOF | None |
| Pub/Sub | Native support | Not supported |
| As Queue Backend | Rich ecosystem (BullMQ, etc.) | Not applicable |
| Cluster Mode | Native Redis Cluster support | Client-side sharding |
| Memory Efficiency | Slightly lower (data structure overhead) | Slightly higher (pure KV) |
| Use Cases | Multi-functional; needs persistence or Pub/Sub | Pure caching scenarios |

## How Is It Used in the Project?

### Use Case 1: User Caching (CacheService)

`CacheService` uses Redis as the user information caching layer with a TTL of 14 days. A Circuit Breaker pattern ensures automatic degradation to database queries when Redis is unavailable:

```typescript
// colleague-be/src/services/CacheService.ts
const DEFAULT_CONFIG: CacheConfig = {
  userTTL: 60 * 60 * 24 * 14, // 14 days
  batchSize: 100,
  retryAttempts: 3,
  retryDelay: 1000
}

// Using Redis transactions to ensure data consistency
const pipeline = this.client.multi()
pipeline.set(userKey, JSON.stringify(userData), { EX: this.config.userTTL })
pipeline.sAdd(this.prefixes.roleUsers(userData.roleId), userId)
await pipeline.exec()
```

Supported cache operations include: single-user read/write, batch reads (Pipeline), index mappings by role/organization dimensions (Set), Lua script atomic operations (getAndDelete), and cache warmup (warmupCache).

### Use Case 2: Cross-Instance Synchronization (Pub/Sub)

Cross-server-instance state synchronization is implemented via `RedisPubSubAdapter`, covering scenarios like AI Provider configuration changes, user cache invalidation, and request cancellation:

```typescript
// colleague-be/src/redis/RedisPubSubAdapter.ts
export enum SYNC_MESSAGES {
  AI_PROVIDER_CHANGED = 'AI_PROVIDER_CHANGED',
  INVALIDATE_USER_CACHE = 'INVALIDATE_USER_CACHE',
  REQUEST_CANCELLED = 'REQUEST_CANCELLED',
  ROLE_CHANGED = 'ROLE_CHANGED'
  // ...
}
```

### Use Case 3: Socket.IO Adapter & BullMQ Backend

Redis simultaneously serves as the Socket.IO Redis Adapter backend (supporting multi-instance broadcasting) and BullMQ's task queue storage (see [bullmq.md](./bullmq.md) and [socket-io.md](./socket-io.md) for details).

## Key Concepts

### 1. RedisConnectionManager (Singleton Connection Management)

The project implements a carefully designed connection manager that maintains three independent connections (Client / Subscriber / Publisher), supporting exponential backoff reconnection (up to 10 attempts), connection status broadcasting, and recovery callback notifications:

```typescript
// colleague-be/src/redis/RedisConnectionManager.ts
const REDIS_CONFIG = {
  MAX_RECONNECT_ATTEMPTS: 10,
  RECONNECT_BASE_DELAY: 1000,
  RECONNECT_MAX_DELAY: 30000,
  RECONNECT_MULTIPLIER: 2,
  RECOVERY_COOLDOWN_DELAY: 30000
}
```

### 2. Graceful Degradation

When Redis is unavailable, the system does not crash but enters degraded mode: CacheService skips cache operations and queries the database directly, PubSub stops cross-instance synchronization while local operations continue to function normally.

### 3. Pipeline / Multi Transactions

Batch operations use Pipeline to improve performance, and write operations use `multi()` transactions to ensure atomicity — for example, simultaneously updating user data and role index mappings.

### 4. Three-Connection Architecture

A single Redis URL creates three independent connections: `client` (general read/write), `subscriber` (subscription-only), and `publisher` (publishing-only). This is a Redis Pub/Sub requirement -- a connection in subscription mode cannot execute other commands.

### 5. Circuit Breaker Pattern

CacheService integrates a circuit breaker that automatically trips when the failure rate exceeds 60%, entering a half-open state after 45 seconds to probe for recovery. This prevents a flood of ineffective retries from dragging down overall performance during Redis outages.

## Pitfalls & Lessons Learned

1. **Pub/Sub Connections Must Be Independent** -- Redis cannot execute GET/SET commands once it enters subscription mode; the project uses `client.duplicate()` to create independent connections
2. **Reconnection Race Conditions** -- Multiple components triggering reconnection simultaneously creates race conditions; the project solves this with an `isReconnecting` flag + Promise lock
3. **Silent Handling in Degraded Mode** -- When Redis is unavailable, `ensureClient()` returns null rather than throwing an error, preventing cache failures from affecting core business logic
4. **Coordination Between Socket.IO and ConnectionManager** -- Socket.IO has its own Redis connections; when they recover, they proactively trigger `RedisConnectionManager` reconnection
5. **unhandledRejection Fallback** -- `ECONNREFUSED` errors may appear as uncaught Promise rejections; the project registers a global handler to prevent process crashes

## Further Learning

- [Redis University (Official Free Courses)](https://university.redis.io/)
- [node-redis Documentation](https://redis.js.org/)
- [Redis Pub/Sub Design Patterns](https://redis.io/docs/manual/pubsub/)
- [Redis Persistence Strategy Comparison: RDB vs AOF](https://redis.io/docs/management/persistence/)
- [Circuit Breaker Pattern Explained](https://martinfowler.com/bliki/CircuitBreaker.html)

## Related Technologies

- [Express](./express.md) -- Redis serves as the caching and session storage layer for the Express backend
- [BullMQ](./bullmq.md) -- Uses Redis as the task queue backend storage
- [Socket.IO](./socket-io.md) -- Uses `@socket.io/redis-adapter` for multi-instance broadcasting
- [Real-time Architecture](../architecture/real-time.md) -- Redis Pub/Sub's role in the overall real-time architecture [Inferred]
