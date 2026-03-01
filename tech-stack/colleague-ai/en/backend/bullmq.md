# BullMQ

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://bullmq.io/ |
| Documentation | https://docs.bullmq.io/ |
| GitHub | https://github.com/taskforcesh/bullmq |
| Version in Project | `bullmq ^5.56.9` (colleague-be), `bullmq ^5.62.0` (colleague-agent), `bullmq ^5.52.1` (colleague-connect) |
| Layer | Backend |
| License | MIT |

## What Is It?

BullMQ is a high-performance Node.js task queue library built on Redis, and is the modern rewrite of Bull. Core features:

1. **Built on Redis Streams** -- Leverages Redis 5.0+ Stream data structures, more reliable than the older Bull's List-based approach
2. **Producer/Consumer Separation** -- Queue (producer) and Worker (consumer) can run in different processes or even different servers
3. **Rich Job Control** -- Supports delayed jobs, priorities, retry strategies, concurrency control, job dependencies, and more

## Why Was It Chosen?

Colleague AI needs to decouple time-consuming AI tasks (Agent conversations, report generation, slide generation, AI grading) from HTTP requests for asynchronous processing. BullMQ provides a reliable job delivery and consumption mechanism, ensuring AI tasks are not lost due to service restarts.

| Comparison | BullMQ | Bull (Legacy) | Agenda | Bee-Queue |
|--------|--------|-------------|--------|-----------|
| Underlying Implementation | Redis Streams | Redis List | MongoDB | Redis List |
| TypeScript | Native support | Requires @types | Requires @types | Requires @types |
| Job Flows/Dependencies | Supported | Not supported | Not supported | Not supported |
| Concurrency Model | Sandboxed Worker | Sandboxed Worker | Lock-based | Lightweight |
| Activity | Actively maintained | Maintenance mode | Low activity | Discontinued |
| Performance | High | Medium-High | Medium | High |
| Persistence | Guaranteed by Redis | Guaranteed by Redis | Guaranteed by MongoDB | Guaranteed by Redis |
| Use Cases | Large-scale async tasks | Legacy projects | Scheduled tasks | Simple queues |

## How Is It Used in the Project?

### Use Case 1: AI Agent Job Queue (AgentJobQueueService)

The backend delivers AI Agent tasks to the `agentJobQueue` queue via `AgentJobQueueService`, which is consumed and processed by the independent `colleague-agent` service:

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

Supported job types include:
- **`agent_run`** -- AI Agent conversation execution, with checkpoint resume support (presetAnswers)
- **`generate_report`** -- Interactive report generation
- **`generate_slides`** -- AI slide generation
- **`run_ai_grading`** -- AI grading (supports initial / append / regrade modes)

### Use Case 2: Message Persistence Worker

A `saveAgentMessage` Worker also runs within the same service, asynchronously writing Agent-returned messages to the database:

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

`concurrency: 1` ensures messages are saved in order, preventing conversation sequence corruption.

### Use Case 3: OneRoster Data Synchronization (colleague-connect)

The `colleague-connect` service uses a BullMQ Worker to process district roster synchronization tasks, receiving scheduled sync requests via a Redis queue:

```typescript
// colleague-connect/src/main/syncWorker.ts
import { RedisOptions, Worker } from 'bullmq'
```

### Use Case 4: Batch Data Processing (colleague-processes)

`colleague-processes` is an independent batch processing service that triggers AI-generated student insight summaries and teaching assistance analyses via cron schedules. Although this service directly uses Anthropic/OpenAI SDKs rather than consuming via BullMQ [Inferred], it shares the pattern of using Redis as task coordination infrastructure with BullMQ.

## Key Concepts

### 1. Queue and Worker Separation

Queue only handles job delivery (`queue.add()`), while Worker consumes in a separate process. This separation allows colleague-be to respond quickly to HTTP requests while AI execution is handled asynchronously by colleague-agent.

### 2. Job Naming and Routing

Within the same `agentJobQueue` queue, job types are distinguished by Job name (`agent_run`, `generate_report`, `generate_slides`, `run_ai_grading`), and Workers route to different processing logic based on the name.

### 3. Connection Configuration

BullMQ's Redis connection uses `RedisOptions` (host + port) rather than URL strings, which differs from the `node-redis` client's connection approach:

```typescript
const redisUrl = new URL(process.env.REDIS_HOST || '')
const connection: RedisOptions = {
  host: redisUrl.hostname || 'localhost',
  port: redisUrl.port ? parseInt(redisUrl.port) : 6379
}
```

### 4. Concurrency Control

The Worker's `concurrency` parameter controls the number of simultaneously processed jobs. Message saving is set to 1 to guarantee ordering, while AI tasks can be configured with higher concurrency based on available resources.

### 5. Multi-Service Version Coexistence

Three services use different BullMQ versions (^5.52 ~ ^5.62). Thanks to BullMQ 5.x's internal compatibility, they can share queue data on the same Redis instance.

## Pitfalls & Lessons Learned

1. **Redis Connection Method Differences** -- BullMQ uses ioredis-style `{ host, port }` configuration, while `node-redis` uses URL strings; the project must manually parse the `REDIS_HOST` environment variable
2. **Worker Process Isolation** -- AI Agent tasks have long execution times (up to several minutes) and must run Workers in a separate service (colleague-agent) to avoid blocking the main backend process
3. **Message Ordering** -- `saveAgentMessage` uses `concurrency: 1`, sacrificing throughput for message order consistency, which is critical for conversation scenarios
4. **Singleton Pattern** -- `AgentJobQueueService` uses the singleton pattern to avoid creating redundant Redis connections, as each connection is a precious resource
5. **Job Idempotency** -- AI grading supports `append` mode (incremental merge) and `regrade` mode (full replacement), preventing duplicate data on job retries

## Further Learning

- [BullMQ Official Guide](https://docs.bullmq.io/guide/introduction)
- [Redis Streams Internals](https://redis.io/docs/data-types/streams/)
- [Node.js Task Queue Design Patterns](https://blog.taskforce.sh/message-queue-patterns/)
- [BullMQ Dashboard (Bull Board)](https://github.com/felixmosh/bull-board)
- [Asynchronous Communication Patterns in Microservices](https://microservices.io/patterns/communication-style/messaging.html)

## Related Technologies

- [Redis](./redis.md) -- BullMQ's underlying storage and communication layer
- [Express](./express.md) -- HTTP requests trigger BullMQ job delivery
- [Anthropic Claude](../ai-integration/anthropic-claude.md) -- The actual AI execution engine for Agent tasks [Inferred]
- [Claude Agent SDK](../ai-integration/claude-agent-sdk.md) -- colleague-agent uses `@anthropic-ai/claude-agent-sdk` to process tasks [Inferred]
