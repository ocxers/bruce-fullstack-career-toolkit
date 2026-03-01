# BullMQ

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://bullmq.io/ |
| 官方文档 | https://docs.bullmq.io/ |
| GitHub | https://github.com/taskforcesh/bullmq |
| 项目中的版本 | `bullmq ^5.56.9` (colleague-be), `bullmq ^5.62.0` (colleague-agent), `bullmq ^5.52.1` (colleague-connect) |
| 所属层级 | 后端 |
| 许可证 | MIT |

## 是什么？

BullMQ 是基于 Redis 的高性能 Node.js 任务队列库，是 Bull 的现代化重写版本。核心特点：

1. **基于 Redis Streams** -- 利用 Redis 5.0+ 的 Stream 数据结构，比旧版 Bull 的 List 方案更可靠
2. **生产者/消费者分离** -- Queue（生产者）和 Worker（消费者）可以在不同进程甚至不同服务器
3. **丰富的任务控制** -- 支持延迟任务、优先级、重试策略、并发控制、任务依赖等

## 为什么选它？

Colleague AI 需要将耗时的 AI 任务（Agent 对话、报告生成、幻灯片生成、AI 批改）从 HTTP 请求中解耦出来异步处理。BullMQ 提供了可靠的任务投递和消费机制，确保 AI 任务不会因服务重启而丢失。

| 对比项 | BullMQ | Bull (旧版) | Agenda | Bee-Queue |
|--------|--------|-------------|--------|-----------|
| 底层实现 | Redis Streams | Redis List | MongoDB | Redis List |
| TypeScript | 原生支持 | 需 @types | 需 @types | 需 @types |
| 任务流/依赖 | 支持 Flow | 不支持 | 不支持 | 不支持 |
| 并发模型 | 沙箱 Worker | 沙箱 Worker | 锁机制 | 轻量级 |
| 活跃度 | 活跃维护 | 维护模式 | 低活跃 | 停止维护 |
| 性能 | 高 | 中高 | 中 | 高 |
| 持久化 | Redis 保证 | Redis 保证 | MongoDB 保证 | Redis 保证 |
| 适用场景 | 大规模异步任务 | 遗留项目 | 定时任务 | 简单队列 |

## 在项目中怎么用的？

### 使用场景 1：AI Agent 任务队列（AgentJobQueueService）

后端通过 `AgentJobQueueService` 将 AI Agent 任务投递到 `agentJobQueue` 队列，由独立的 `colleague-agent` 服务消费处理：

```typescript
// colleague-be/src/services/AgentJobQueueService.ts
class AgentJobQueueService {
  private constructor() {
    const redisUrl = new URL(process.env.REDIS_HOST || '')
    const connection: RedisOptions = {
      host: redisUrl.hostname || 'localhost',
      port: redisUrl.port ? parseInt(redisUrl.port) : 6379
    }
    this.jobQueue = new Queue('agentJobQueue', { connection })
  }
}
```

支持的任务类型包括：
- **`agent_run`** -- AI Agent 对话执行，支持断点续传（presetAnswers）
- **`generate_report`** -- 交互式报告生成
- **`generate_slides`** -- AI 幻灯片生成
- **`run_ai_grading`** -- AI 批改（支持 initial / append / regrade 三种模式）

### 使用场景 2：消息持久化 Worker

同一服务内还运行了一个 `saveAgentMessage` Worker，用于将 Agent 返回的消息异步写入数据库：

```typescript
// colleague-be/src/services/AgentJobQueueService.ts
new Worker(
  'saveAgentMessage',
  async (bullJob) => {
    await saveAgentMessage(bullJob.data)
  },
  { connection, concurrency: 1 }
)
```

`concurrency: 1` 确保消息按序保存，避免对话顺序错乱。

### 使用场景 3：OneRoster 数据同步（colleague-connect）

`colleague-connect` 服务使用 BullMQ Worker 处理学区名册同步任务，通过 Redis 队列接收定时触发的同步请求：

```typescript
// colleague-connect/src/main/syncWorker.ts
import { RedisOptions, Worker } from 'bullmq'
```

### 使用场景 4：批量数据处理（colleague-processes）

`colleague-processes` 是独立的批处理服务，通过 cron 定时触发 AI 生成的学生洞察摘要、教学辅助分析等任务。虽然该服务直接使用 Anthropic/OpenAI SDK 而非 BullMQ 消费 [推断]，但它和 BullMQ 共享了使用 Redis 作为任务协调基础设施的模式。

## 关键概念

### 1. Queue（队列）与 Worker（工作者）分离

Queue 只负责投递任务（`queue.add()`），Worker 在独立进程中消费。这种分离使得 colleague-be 可以快速响应 HTTP 请求，AI 执行由 colleague-agent 异步处理。

### 2. Job 命名与路由

同一个 `agentJobQueue` 队列中通过 Job 名称（`agent_run`、`generate_report`、`generate_slides`、`run_ai_grading`）区分任务类型，Worker 根据名称路由到不同的处理逻辑。

### 3. Connection 配置

BullMQ 的 Redis 连接使用 `RedisOptions`（host + port）而非 URL 字符串，与 `node-redis` 客户端的连接方式不同：

```typescript
const redisUrl = new URL(process.env.REDIS_HOST || '')
const connection: RedisOptions = {
  host: redisUrl.hostname || 'localhost',
  port: redisUrl.port ? parseInt(redisUrl.port) : 6379
}
```

### 4. 并发控制

Worker 的 `concurrency` 参数控制同时处理的任务数。消息保存设为 1 保证顺序，AI 任务可根据资源设置更高并发。

### 5. 多服务版本共存

三个服务使用不同版本的 BullMQ（^5.52 ~ ^5.62），由于 BullMQ 5.x 内部兼容性良好，它们可以共享同一个 Redis 实例的队列数据。

## 踩坑与经验

1. **Redis 连接方式差异** -- BullMQ 使用 `ioredis` 风格的 `{ host, port }` 配置，而 `node-redis` 使用 URL 字符串，项目中需手动解析 `REDIS_HOST` 环境变量
2. **Worker 进程隔离** -- AI Agent 任务运行时间长（可达数分钟），必须在独立服务（colleague-agent）中运行 Worker，避免阻塞主后端进程
3. **消息保序** -- `saveAgentMessage` 使用 `concurrency: 1`，牺牲吞吐量换取消息顺序一致性，这对对话场景至关重要
4. **单例模式** -- `AgentJobQueueService` 使用单例模式避免创建多余的 Redis 连接，每个连接都是宝贵的资源
5. **任务幂等性** -- AI 批改支持 `append` 模式（增量合并）和 `regrade` 模式（全量替换），在任务重试时不会产生重复数据

## 延伸学习

- [BullMQ 官方指南](https://docs.bullmq.io/guide/introduction)
- [Redis Streams 底层原理](https://redis.io/docs/data-types/streams/)
- [Node.js 任务队列设计模式](https://blog.taskforce.sh/message-queue-patterns/)
- [BullMQ Dashboard (Bull Board)](https://github.com/felixmosh/bull-board)
- [微服务中的异步通信模式](https://microservices.io/patterns/communication-style/messaging.html)

## 关联技术

- [Redis](./redis.md) -- BullMQ 的底层存储和通信层
- [Express](./express.md) -- HTTP 请求触发 BullMQ 任务投递
- [Anthropic Claude](../ai-integration/anthropic-claude.md) -- Agent 任务的实际 AI 执行引擎 [推断]
- [Claude Agent SDK](../ai-integration/claude-agent-sdk.md) -- colleague-agent 使用 `@anthropic-ai/claude-agent-sdk` 处理任务 [推断]
