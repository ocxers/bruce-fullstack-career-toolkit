# Data Flow Overview

## Overview

Data in Colleague AI flows through a multi-layered architecture: the frontend initiates GraphQL queries via Apollo Client, passing through the Express middleware chain to reach Apollo Server's Resolvers, which call the Model layer to query Elasticsearch; AI generation goes through REST routes and returns via SSE streaming; background tasks are processed asynchronously via BullMQ; file uploads are received by Multer and stored in S3. This document illustrates the complete path from client to server to data storage through sequence diagrams of four core data flows.

## Data Flow 1: GraphQL Query

```mermaid
sequenceDiagram
    participant FE as React Frontend<br/>(Apollo Client)
    participant CORS as CORS Middleware
    participant Apollo as Apollo Server<br/>(expressMiddleware)
    participant Directive as Schema Directives<br/>(@auth/@orgAuth)
    participant Resolver as GraphQL Resolver
    participant Loader as DataLoader
    participant Model as ES Model
    participant ES as Elasticsearch

    FE->>CORS: POST /graphql<br/>{query, variables}
    CORS->>Apollo: Pass request
    Apollo->>Apollo: Build context<br/>(userLoader, lessonPlanLoader)
    Apollo->>Directive: Execute schema directives
    Directive->>Directive: @auth: attachUserToRequest()
    Directive->>Directive: Verify JWT + Redis cache
    Directive->>Resolver: Authorization passed, execute resolver
    Resolver->>Loader: userLoader.load(userId)
    Loader->>Model: Batch query (DataLoader deduplication)
    Model->>ES: ESHelpers.get(indexName, query)
    ES-->>Model: Search results
    Model-->>Loader: Formatted data
    Loader-->>Resolver: User data
    Resolver-->>Apollo: Resolver return value
    Apollo-->>FE: JSON response<br/>{data: {...}}
```

**Key Path Notes**:

- **Context Construction**: Each GraphQL request creates independent `userLoader` and `lessonPlanByRelatedIdLoader` instances, leveraging DataLoader for automatic deduplication and batching within a single request
- **Directive Interception**: The `@auth` directive verifies user identity before resolver execution, `@orgAuth` checks organization permissions, and `@superAuth` restricts super admin operations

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

## Data Flow 2: AI Generation (Streaming Response)

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant Auth as ensureAuthenticated
    participant Sub as subscriptionCheck
    participant Router as /api/ai/chat/v2
    participant Controller as NewAIController
    participant Resolver as aiProviderResolver
    participant SDK as AI SDK<br/>(OpenAI/Claude/Gemini)
    participant SSE as SSE Response Stream
    participant Socket as Socket.IO

    FE->>Auth: POST /api/ai/chat/v2<br/>(Authorization: Bearer token)
    Auth->>Auth: JWT verification + Redis user cache
    Auth->>Sub: Pass authenticated request
    Sub->>Sub: getCreditBreakdown()
    alt Credits exhausted
        Sub-->>FE: SSE: {error: "LIMIT_REACHED"}
        Sub->>Socket: emitCheckUsageLimitMessage
    else Credits available
        Sub->>Router: next()
    end
    Router->>Controller: chatV2(req, res)
    Controller->>Resolver: resolveAiProvider(type, isAgent, user)
    Resolver->>Resolver: Priority chain provider resolution
    Resolver-->>Controller: AiProvider config
    Controller->>SDK: Create streaming request<br/>(stream: true)
    SDK-->>Controller: Streaming response chunks

    loop Each chunk
        Controller->>SSE: res.write("data: {...}\n\n")
        SSE-->>FE: EventSource receives chunk
    end

    Controller->>SSE: res.write("data: [DONE]\n\n")
    Controller->>Controller: Save conversation record to ES
    SSE-->>FE: Stream ends

    Note over Sub,Socket: Async usage check after request completes
    Sub->>Socket: emitCheckUsageLimitMessage
```

**Key Path Notes**:

- **Middleware Chain**: `ensureAuthenticated` -> `appendConfigToRequest` -> `subscriptionCheckMiddleware` -> `chromeExtensionLoggingMiddleware` -> route handler
- **Streaming Response**: An SSE connection is established via `res.writeHead(200, { 'Content-Type': 'text/event-stream' })`, with each AI SDK chunk pushed to the client in real time
- **Async Usage Check**: The `res.on('finish')` callback asynchronously notifies the frontend to check usage changes 1 second after the response completes

```typescript
// colleague-be/src/app.ts (middleware chain)
app.use('/api/',
  [ensureAuthenticated,
   appendConfigToRequest,
   subscriptionCheckMiddleware,
   chromeExtensionLoggingMiddleware],
  routes.authRoutes
)
```

## Data Flow 3: Background Tasks (BullMQ)

```mermaid
sequenceDiagram
    participant API as API Request
    participant Service as SlidesGenerationService
    participant Queue as BullMQ Queue<br/>(Redis)
    participant Worker as BullMQ Worker
    participant AI as AI Provider
    participant ES as Elasticsearch
    participant S3 as AWS S3
    participant Socket as Socket.IO

    API->>Service: Initiate slide generation
    Service->>Queue: queue.add("generate-slide",<br/>{lessonPlanId, pageIndex})
    Queue->>Queue: Store in Redis queue

    Worker->>Queue: Fetch task
    Queue-->>Worker: Task data
    Worker->>AI: AI content generation
    AI-->>Worker: Generated result
    Worker->>ES: Update LessonPlan data
    Worker->>S3: Upload generated resources

    alt Task succeeds
        Worker->>Queue: Mark complete
        Worker->>Socket: Notify user of progress update
    else Task fails
        Worker->>Queue: Mark failed/retry
        Worker->>ES: Log error
    end

    Note over Service,Worker: Supports task recovery mechanism
    Service->>Queue: recoverPendingTasks()
    Queue-->>Service: Find incomplete tasks
    Service->>Queue: Re-enqueue
```

**Key Path Notes**:

- **Queue Management**: BullMQ uses Redis as the backend for task queue storage, supporting advanced features like priority, delayed execution, and retries
- **Task Recovery**: `recoverPendingTasks()` checks for unexpectedly interrupted tasks at service startup and re-enqueues them [Inferred]
- **Progress Notification**: After the Worker completes processing, it notifies the user via Socket.IO, enabling real-time feedback for async tasks

```typescript
// colleague-be/src/services/slides/helpers/jobsHelper.ts [Inferred]
import { Queue, Worker } from 'bullmq'

const slideQueue = new Queue('slide-generation', {
  connection: { host: process.env.REDIS_HOST }
})

const worker = new Worker('slide-generation', async (job) => {
  const { lessonPlanId, pageIndex } = job.data
  // AI generation -> save -> notify
}, { connection: { host: process.env.REDIS_HOST } })
```

## Data Flow 4: File Upload

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant Auth as Auth Middleware
    participant Multer as Multer<br/>(Disk Storage)
    participant Controller as UploadController
    participant Sharp as Sharp<br/>(Image Compression)
    participant Office as officeparser
    participant S3 as AWS S3
    participant ES as Elasticsearch

    FE->>Auth: POST /api/file<br/>(multipart/form-data)
    Auth->>Auth: JWT authentication
    Auth->>Multer: Pass to file route
    Multer->>Multer: Save to uploads/<br/>(nanoid filename)

    alt Local file upload
        Multer->>Controller: req.file ready
        Controller->>Controller: fs.readFile(filePath)
    else Remote URL
        Controller->>Controller: axios.get(remoteFileUrl)
    else Data URL (Base64)
        Controller->>Controller: Buffer.from(base64, 'base64')
    end

    alt Image file > 5MB
        Controller->>Sharp: Compress + resize
        Sharp-->>Controller: Compressed Buffer
    end

    Controller->>S3: Upload (AWS4 signing)<br/>Path: /{folder}/colleague/{uid}/documents/
    S3-->>Controller: Location URL

    alt parse=true and document format
        Controller->>Office: parseOfficeAsync(buffer)
        Office-->>Controller: Extracted text content
    end

    Controller->>Controller: fs.unlink(temp file)
    Controller-->>FE: {url, content, fileExtension, size}
```

**Key Path Notes**:

- **Three-Source Unified Processing**: The `loadFile()` function uniformly handles local uploads, remote URLs, and Data URLs as three input sources
- **Upload-and-Parse**: The `parse` query parameter controls whether document text is extracted simultaneously during upload
- **Temporary File Cleanup**: The `finally` block ensures Multer's temporary files are deleted under all circumstances

```typescript
// colleague-be/src/routes/index.ts
// Public routes (no authentication required)
publicRoutes.use('/upload', uploadPublicApi)
publicRoutes.use('/file', filePublicApi)

// Authenticated routes
authRoutes.use('/upload', uploadApi)
authRoutes.use('/file', fileApi)
```

## Request Middleware Chain Overview

```mermaid
flowchart LR
    subgraph Public["Public Routes /api/public/"]
        P1["upload"] --> P2["file"]
        P2 --> P3["sso"]
        P3 --> P4["lti"]
        P4 --> P5["image-proxy"]
    end

    subgraph Auth["Authenticated Routes /api/"]
        A0["ensureAuthenticated"]
        A1["appendConfigToRequest"]
        A2["subscriptionCheckMiddleware"]
        A3["chromeExtensionLogging"]
        A0 --> A1 --> A2 --> A3
    end

    subgraph Routes["API Routes"]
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
        G4["Schema Directives"]
        G1 --> G2 --> G3 --> G4
    end

    subgraph Special["Special Routes"]
        S1["stripe-webhook<br/>(raw body)"]
        S2["quick-save<br/>(multer + auth)"]
        S3["healthz"]
    end

    Auth --> Routes
```

## Key Concepts

1. **Dual-Protocol Parallelism**: REST API handles file uploads and AI streaming responses (suited for streaming), while GraphQL handles structured data queries and mutations (suited for complex data fetching); both share the same authentication system
2. **DataLoader Batch Optimization**: DataLoader automatically merges duplicate queries within a GraphQL request; a list query containing multiple user references produces only a single batch database call
3. **SSE Streaming Architecture**: AI generation uses SSE rather than WebSocket because it is unidirectional (server-to-client), HTTP-based (penetrates proxies), supports auto-reconnection, and is better suited for the REST middleware chain
4. **Async Task Decoupling**: Time-consuming operations (slide generation, educational content indexing, message encoding) are processed asynchronously via BullMQ queues; API requests return immediately to avoid timeouts
5. **Middleware Chain Layering**: Public routes skip authentication, authenticated routes pass through four middleware layers (auth -> config -> subscription check -> logging), and GraphQL routes use independent CORS and JSON parsing

## Pitfalls & Lessons Learned

- **body-parser v2 Compatibility**: Express 5's `express.json()` no longer sets `req.body = {}` by default; a `jsonWithDefault()` wrapper restores the legacy behavior to avoid undefined checks in downstream code
- **200MB Body Limit**: `express.json({ limit: '200mb' })` supports large AI requests (e.g., those containing Base64 images), while preserving `rawBody` for Stripe Webhook signature verification
- **SSE Error Handling**: If an SSE response has already begun sending (`res.headersSent === true`), the global error middleware no longer attempts to send a JSON error; instead, it passes the error to Express's default handler
- **Stripe Webhook Special Handling**: Stripe requires the raw request body for signature verification, so it is registered before the JSON body-parser using `express.raw({ type: 'application/json' })`

## Further Learning

- [Apollo Server Express Integration](https://www.apollographql.com/docs/apollo-server/api/express-middleware)
- [DataLoader Pattern](https://github.com/graphql/dataloader)
- [BullMQ Documentation](https://docs.bullmq.io/)
- [Server-Sent Events Specification](https://html.spec.whatwg.org/multipage/server-sent-events.html)

## Related Technologies

- [GraphQL](../backend/graphql.md) - GraphQL Schema and Resolver design
- [Express](../backend/express.md) - Middleware chain and routing configuration
- [Elasticsearch](../backend/elasticsearch.md) - Data models and queries
- [BullMQ](../backend/bullmq.md) - Background task queue
- [Real-Time Communication](real-time.md) - Socket.IO and SSE channels
