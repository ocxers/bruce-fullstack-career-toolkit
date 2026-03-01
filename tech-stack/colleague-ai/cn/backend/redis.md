# Redis

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://redis.io/ |
| 官方文档 | https://redis.io/docs/ |
| GitHub | https://github.com/redis/redis |
| npm 包 (Node 客户端) | https://www.npmjs.com/package/redis |
| 项目中的版本 | `redis ^4.6.15` (colleague-be), `redis ^4.6.0` (colleague-agent), `@socket.io/redis-adapter ^8.3.0` (colleague-be) |
| 所属层级 | 后端 |
| 许可证 | Redis Source Available License v2 / Server Side Public License v1 (Redis 7.4+); Node 客户端: MIT |

## 是什么？

Redis 是一个基于内存的高性能键值存储数据库，支持多种数据结构（String、Hash、Set、List、Sorted Set 等）。核心特点：

1. **亚毫秒级延迟** -- 所有数据在内存中操作，读写速度极快
2. **丰富的数据结构** -- 不仅是简单的 KV 存储，还支持集合运算、发布/订阅、Lua 脚本等
3. **多功能角色** -- 同一实例可同时承担缓存、消息中间件、任务队列后端等多种职责

## 为什么选它？

在 Colleague AI 项目中，Redis 承担了三个关键角色：用户缓存（CacheService）、跨实例通信（Pub/Sub）、任务队列后端（BullMQ）。选择 Redis 可以用一个基础设施同时满足这三个需求，降低运维复杂度。

| 对比项 | Redis | Memcached |
|--------|-------|-----------|
| 数据结构 | String/Hash/Set/List/Stream 等 | 仅 String |
| 持久化 | RDB + AOF 可选 | 无 |
| Pub/Sub | 原生支持 | 不支持 |
| 作为队列后端 | BullMQ 等生态完善 | 不适用 |
| 集群模式 | Redis Cluster 原生支持 | 客户端分片 |
| 内存效率 | 略低（数据结构开销） | 略高（纯 KV） |
| 适用场景 | 多功能、需要持久化或 Pub/Sub | 纯缓存场景 |

## 在项目中怎么用的？

### 使用场景 1：用户缓存（CacheService）

`CacheService` 使用 Redis 作为用户信息缓存层，TTL 设为 14 天。通过 Circuit Breaker 模式保证 Redis 不可用时自动降级到数据库查询：

```typescript
// colleague-be/src/services/CacheService.ts
const DEFAULT_CONFIG: CacheConfig = {
  userTTL: 60 * 60 * 24 * 14, // 14 天
  batchSize: 100,
  retryAttempts: 3,
  retryDelay: 1000
}

// 使用 Redis 事务保证数据一致性
const pipeline = this.client.multi()
pipeline.set(userKey, JSON.stringify(userData), { EX: this.config.userTTL })
pipeline.sAdd(this.prefixes.roleUsers(userData.roleId), userId)
await pipeline.exec()
```

支持的缓存操作包括：单用户读写、批量读取（Pipeline）、按角色/组织维度的索引映射（Set）、Lua 脚本原子操作（getAndDelete）、缓存预热（warmupCache）。

### 使用场景 2：跨实例同步（Pub/Sub）

通过 `RedisPubSubAdapter` 实现多服务器实例间的状态同步，涵盖 AI Provider 配置变更、用户缓存失效、请求取消等场景：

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

### 使用场景 3：Socket.IO 适配器 & BullMQ 后端

Redis 同时作为 Socket.IO 的 Redis Adapter 后端（支持多实例广播）和 BullMQ 的任务队列存储（详见 [bullmq.md](./bullmq.md) 和 [socket-io.md](./socket-io.md)）。

## 关键概念

### 1. RedisConnectionManager（单例连接管理）

项目中实现了一个精心设计的连接管理器，维护三个独立连接（Client / Subscriber / Publisher），支持指数退避重连（最多 10 次）、连接状态广播、恢复后回调通知：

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

### 2. 优雅降级（Graceful Degradation）

当 Redis 不可用时，系统不会崩溃，而是进入降级模式：CacheService 跳过缓存操作直接查数据库，PubSub 停止跨实例同步但本地仍正常工作。

### 3. Pipeline / Multi 事务

批量操作使用 Pipeline 提升性能，写操作使用 `multi()` 事务确保原子性，例如同时更新用户数据和角色索引映射。

### 4. 三连接架构

一个 Redis URL 创建三个独立连接：`client`（通用读写）、`subscriber`（订阅专用）、`publisher`（发布专用）。这是 Redis Pub/Sub 的要求 -- 订阅模式下的连接不能执行其他命令。

### 5. Circuit Breaker 模式

CacheService 集成了熔断器，当失败率超过 60% 时自动熔断，45 秒后进入半开状态探测恢复。避免 Redis 故障时大量无效重试拖慢整体性能。

## 踩坑与经验

1. **Pub/Sub 连接必须独立** -- Redis 进入订阅模式后不能执行 GET/SET 等命令，项目中用 `client.duplicate()` 创建独立连接
2. **重连竞态条件** -- 多个组件同时触发重连会产生竞态，项目通过 `isReconnecting` 标志 + Promise 锁解决
3. **降级模式下的静默处理** -- Redis 不可用时 `ensureClient()` 返回 null 而不抛错，避免缓存故障影响核心业务
4. **Socket.IO 与 ConnectionManager 的协调** -- Socket.IO 有自己的 Redis 连接，当它恢复时会主动触发 `RedisConnectionManager` 的重连
5. **unhandledRejection 兜底** -- `ECONNREFUSED` 错误可能以未捕获 Promise 拒绝形式出现，项目注册了全局处理器防止进程崩溃

## 延伸学习

- [Redis University (官方免费课程)](https://university.redis.io/)
- [node-redis 文档](https://redis.js.org/)
- [Redis Pub/Sub 设计模式](https://redis.io/docs/manual/pubsub/)
- [Redis 持久化策略对比：RDB vs AOF](https://redis.io/docs/management/persistence/)
- [Circuit Breaker 模式详解](https://martinfowler.com/bliki/CircuitBreaker.html)

## 关联技术

- [Express](./express.md) -- Redis 作为 Express 后端的缓存和会话存储层
- [BullMQ](./bullmq.md) -- 使用 Redis 作为任务队列的后端存储
- [Socket.IO](./socket-io.md) -- 使用 `@socket.io/redis-adapter` 实现多实例广播
- [实时架构](../architecture/real-time.md) -- Redis Pub/Sub 在整体实时架构中的角色 [推断]
