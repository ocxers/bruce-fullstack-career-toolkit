# Apollo Server + GraphQL

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.apollographql.com/ |
| 官方文档 | https://www.apollographql.com/docs/apollo-server/ |
| GitHub | https://github.com/apollographql/apollo-server |
| 项目中的版本 | @apollo/server ^4.12.2, @apollo/client ^3.14.0, graphql ^16.12.0 (BE) / ^16.8.1 (FE), graphql-ws ^6.0.6, graphql-subscriptions ^3.0.0 |
| 所属层级 | 后端 + 前端 |
| 许可证 | MIT |

## 是什么？

GraphQL 是 Facebook 开源的 API 查询语言和运行时，允许客户端精确声明所需的数据结构，服务端按需返回。Apollo 是围绕 GraphQL 构建的全栈生态系统：

- **Apollo Server (后端)**：基于 Node.js 的 GraphQL 服务端框架，负责 schema 定义、resolver 执行、directive 处理和 WebSocket subscription
- **Apollo Client (前端)**：React 端的 GraphQL 客户端，提供 `useQuery`、`useMutation`、`useSubscription` hooks，内置 `InMemoryCache` 实现本地缓存
- **graphql-ws**：基于 WebSocket 的 GraphQL subscription 传输层协议，替代了已弃用的 `subscriptions-transport-ws`

在 Colleague AI 项目中，GraphQL 作为主要的 API 层处理结构化的 Query/Mutation/Subscription 请求，而 REST API 则处理文件上传、Stripe webhook、公开接口等场景。

## 为什么选它？

| 维度 | GraphQL (Apollo) | REST-only | tRPC |
|------|------------------|-----------|------|
| 数据按需获取 | 客户端声明所需字段，避免 over-fetching | 固定返回结构，需要多个 endpoint 或查询参数 | 类型安全但返回完整对象 |
| 强类型 Schema | SDL 定义 + codegen 自动生成 TypeScript 类型 | 需额外 OpenAPI/Swagger | 编译时类型推断，无需 schema |
| 实时通信 | 原生 Subscription 支持 (graphql-ws) | 需额外集成 WebSocket/SSE | 需额外集成 |
| 多领域聚合 | 单一 endpoint 聚合 40+ 个领域模块 | 需要维护大量独立 endpoint | 适合单一领域 |
| 前后端耦合度 | 低——前端自由组合查询 | 中——前端依赖 endpoint 设计 | 高——共享 monorepo 类型 |
| 生态成熟度 | 丰富（Apollo DevTools、codegen、指令系统） | 最广泛 | 生态较新 |

项目选择 GraphQL + REST 混合方案的核心原因 [推断]：
1. **教育平台领域复杂**：涉及用户、课程、课堂、AI 对话、幻灯片等 40+ 个模块，GraphQL 的单 endpoint 聚合优势明显
2. **实时交互需求**：AI 生成幻灯片的进度推送、课堂模拟等场景需要 Subscription
3. **REST 补充**：文件上传 (multer)、Stripe webhook (raw body)、SSE 流式响应等不适合 GraphQL 的场景使用 REST

## 在项目中怎么用的？

### 使用场景 1：Schema 定义与 Resolver 模块化架构

项目采用 **模块化分域** 模式组织 GraphQL 层，使用 `@graphql-tools/merge` 合并 40+ 个子模块：

**Schema 结构（`colleague-be/src/graphql/typeDefs/`）：**

```typescript
// root.ts — 定义根类型和自定义指令
export default gql`
  scalar JSON

  directive @auth on FIELD_DEFINITION
  directive @orgAuth on FIELD_DEFINITION
  directive @researchAuth on FIELD_DEFINITION
  directive @superAuth on FIELD_DEFINITION

  type Query { _: String; whoAmI: String }
  type Mutation { _: String }
  type Subscription { _: String }
`
```

```typescript
// index.ts — 合并所有子模块 schema
import { mergeTypeDefs } from '@graphql-tools/merge'
const typeDefs = mergeTypeDefs([
  root, auth, lessonPlan, lessonPlanFolder, mathTask,
  organization, conversationMeta, conversationMessage,
  classroom, classroomAssignment, slides, aiGrading,
  // ... 共 40+ 个子模块
])
```

**Resolver 结构（`colleague-be/src/graphql/resolvers/`）：**

```typescript
// auth.resolvers.ts — 典型 resolver 模式
const authResolvers: Resolvers = {
  Mutation: {
    signIn,       // 拆分到独立文件 auth/signIn.ts
    signUp,
    ssoSignIn,
    updateUser,
    inviteUsers,
    // ...
  },
  Query: {
    getUsers: async (_: unknown, args, { req }: { req: NewRequest }) => {
      const { user } = req
      return await UserModel.getUsers(args.input, user)
    },
    refreshAccount,
    // ...
  },
  User: {
    // Field-level resolver：嵌套解析 User 的 organization 关联
    userOrg: async (user: Partial<UserType> | undefined) => {
      if (!user?.organization) return null
      const { data: organizationEs } = await OrganizationModel.getByValue(user.organization)
      return organizationEs?.[0] || null
    }
  }
}
```

### 使用场景 2：自定义 Directive 权限控制体系

项目实现了 **4 层权限指令**，通过 `@graphql-tools/utils` 的 `mapSchema` 在 schema 层面拦截请求：

```typescript
// directives/auth.ts — 基础认证指令
function authDirective(schema: GraphQLSchema, directiveName: string) {
  return mapSchema(schema, {
    [MapperKind.OBJECT_FIELD]: (fieldConfig) => {
      const upperDirective = getDirective(schema, fieldConfig, directiveName)?.[0]
      if (upperDirective) {
        const { resolve = defaultFieldResolver } = fieldConfig
        fieldConfig.resolve = async function (source, args, context, info) {
          await ensureAuthenticated(context.req, context.res, context.next)
          return resolve(source, args, context, info)
        }
        return fieldConfig
      }
    }
  })
}
```

在 `app.ts` 中按洋葱模型嵌套应用四个指令：

```typescript
// app.ts — 指令嵌套构建 schema
const schema = superAuthDirective(
  researchAuthDirective(
    orgAuthDirective(
      authDirective(
        makeExecutableSchema({ typeDefs, resolvers }),
        'auth'
      ), 'orgAuth'
    ), 'researchAuth'
  ), 'superAuth'
)
```

在 TypeDef 中声明式使用：

```graphql
extend type Query {
  getUsers(input: UsersInput!): UsersResponse @auth          # 普通登录用户
  dailyRegisteredUsers(...): ... @superAuth                   # 超级管理员
  orgActiveUsers(input: ...): ... @orgAuth                    # 组织管理员
}
```

### 使用场景 3：WebSocket Subscription 实时推送

项目使用 `graphql-ws` 协议实现 GraphQL Subscription，与 Socket.IO 共存于同一 HTTP 服务：

**后端配置（`app.ts`）：**

```typescript
// WebSocket 与 Socket.IO 共存——手动处理 upgrade 事件
const wsServer = new WebSocketServer({ noServer: true })

httpServer.on('upgrade', (request, socket, head) => {
  const { pathname } = new URL(request.url!, `http://${request.headers.host}`)
  if (pathname === '/graphql/ws') {
    wsServer.handleUpgrade(request, socket, head, (ws) => {
      wsServer.emit('connection', ws, request)
    })
  }
  // /colleague/ 路径由 Socket.IO 处理
})

const serverCleanup = useServer({
  schema,
  context: async (ctx) => {
    const token = (ctx.connectionParams?.Authorization || ctx.connectionParams?.authorization) as string
    if (token) {
      const user = await getUserFromToken(token.replace('Bearer ', ''), undefined)
      return { user, req: { user } }
    }
    return {}
  }
}, wsServer)
```

**Subscription Resolver 示例（Slides 生成进度）：**

```typescript
// slides.resolvers.ts
Subscription: {
  slideGenerationProgress: {
    subscribe: withFilter(
      () => pubsub.asyncIterableIterator([SLIDES_EVENTS.TASK_PROGRESS]),
      async (payload, variables, context) => {
        if (payload.slideGenerationProgress.lessonPlanId !== variables.lessonPlanId) {
          return false
        }
        return true  // 按 lessonPlanId 过滤，只推送给相关客户端
      }
    )
  }
}
```

**前端 Apollo Client 配置（`ApolloClient.ts`）：**

```typescript
// 使用 split 按操作类型路由：Subscription → WebSocket，Query/Mutation → HTTP
const link = split(
  ({ query }) => {
    const definition = getMainDefinition(query)
    return definition.kind === 'OperationDefinition' && definition.operation === 'subscription'
  },
  wsLink,    // graphql-ws 客户端
  httpAuthLink  // HTTP + Auth 链
)

export const apolloClient = new ApolloClient({
  link,
  cache: new InMemoryCache()
})
```

```typescript
// 前端使用 useSubscription hook 消费实时数据
import { useSubscription } from '@apollo/client'
import { SIMULATION_RESPONSES_SUBSCRIPTION } from 'src/constants/gql'

useSubscription(SIMULATION_RESPONSES_SUBSCRIPTION, {
  variables: { userId },
  onData: ({ data }) => {
    // 处理实时推送的 AI 模拟/生成进度
  }
})
```

### 使用场景 4：DataLoader 与 Context 注入

项目在 Apollo Server 的 `context` 工厂中注入 DataLoader 实例，解决 N+1 查询问题：

```typescript
// app.ts — 每请求创建新的 DataLoader 实例
expressMiddleware(server, {
  context: async ({ req, res }) => ({
    req,
    res,
    userLoader: createUserLoader(),
    lessonPlanByRelatedIdLoader: createLessonPlanByRelatedIdLoader()
  })
})
```

```typescript
// classroomUserRelation.resolvers.ts — resolver 中使用 DataLoader
getClassroomRelationships: async (_, args, { req, userLoader }, info) => {
  const res = await ClassroomUserRelationModel.searchClassroomUserRelations(
    args.input, userLoader, getQueryFields(info, 'data')
  )
  return res
}
```

## 关键概念（5 个）

### 1. Schema-First 开发流程
项目采用 Schema-First 方式——先用 SDL (Schema Definition Language) 定义 TypeDef，再编写对应的 Resolver。通过 `graphql-codegen` 自动生成 TypeScript 类型（`codegen.yml` 配置），确保 resolver 实现与 schema 定义始终一致。

### 2. Schema Directive Transform
不同于 Apollo Server 3 的 `SchemaDirectiveVisitor`，项目使用 `@graphql-tools/utils` 的 `mapSchema` + `getDirective` API 实现自定义指令。这是 Apollo Server 4 推荐的模式，通过遍历 schema 字段、匹配指令、包装 resolver 来实现声明式的权限控制。

### 3. Link Chain（前端传输链）
Apollo Client 使用 `ApolloLink` 组成的链式管道处理请求。项目的 link chain 为：`authLink`（注入 JWT token）→ `split`（按操作类型路由）→ `httpLink`（Query/Mutation）或 `wsLink`（Subscription）。

### 4. Subscription Transport（graphql-ws）
项目使用 `graphql-ws` 作为 Subscription 传输层，配合 `graphql-subscriptions` 的 `PubSub`/`withFilter` 在后端发布和过滤事件。WebSocket 连接通过手动 `upgrade` 事件分流，确保与 Socket.IO 共存。

### 5. graphql-codegen 类型生成
通过 `@graphql-codegen/cli` 从 TypeDef 文件自动生成 TypeScript 类型定义（`src/typings/graphql.ts`）。后端使用 `typescript` + `typescript-resolvers` 插件，前端使用 `client-preset`。开发时 `npm-watch` 监听 TypeDef 文件变更自动重新生成。

## 踩坑与经验

### 1. WebSocket 与 Socket.IO 端口共存
项目同时使用 `graphql-ws`（Subscription）和 `Socket.IO`（聊天/通知），两者都需要 WebSocket。解决方案是 `WebSocketServer({ noServer: true })` + 手动 `upgrade` 事件按 URL path 分流：`/graphql/ws` 给 graphql-ws，`/colleague/` 给 Socket.IO。

### 2. Subscription 认证的特殊处理
HTTP 请求可以通过 middleware 链处理认证，但 WebSocket 连接只在握手时传递 `connectionParams`。项目在 `useServer` 的 `context` 回调中手动解析 `connectionParams.Authorization`，调用 `getUserFromToken` 完成认证。

### 3. Express 5 集成
项目使用了 Express 5 (`express ^5.1.0`) + `@as-integrations/express5`，而非 Apollo Server 4 内置的 Express 4 集成。这是因为 Express 5 改变了 `body-parser` 行为（空 body 返回 `undefined` 而非 `{}`），项目通过自定义 `jsonWithDefault` 中间件恢复了 v1 行为。

### 4. 前端 WebSocket 断线重连策略
Apollo Client 的 `graphql-ws` 配置了完整的断线重连机制：`retryAttempts: 6`、`keepAlive: 10000ms` 心跳、`lazy: true` 按需连接。额外实现了 `online`/`offline` 网络事件监听和手动重连探针（发送 `{ __typename }` 查询验证连接）。

### 5. 生产环境 Introspection 控制
`introspection: !process.env.appHost?.includes('platform')` 确保生产环境（`platform`）禁用 schema introspection，同时通过 Landing Page 插件区分开发/生产环境的 GraphQL Playground。

## 延伸学习

- [Apollo Server 4 官方文档](https://www.apollographql.com/docs/apollo-server/) — 完整的服务端 API 参考
- [Apollo Client React 文档](https://www.apollographql.com/docs/react/) — hooks、cache 策略、link chain
- [graphql-ws 协议规范](https://github.com/enisdenjo/graphql-ws/blob/master/PROTOCOL.md) — 理解 WebSocket 握手和消息格式
- [GraphQL Schema Directives (graphql-tools)](https://the-guild.dev/graphql/tools/docs/schema-directives) — mapSchema 自定义指令开发
- [GraphQL Code Generator](https://the-guild.dev/graphql/codegen) — 从 schema 生成类型的完整工具链
- [Designing GraphQL Schemas (Marc-André Giroux)](https://book.productionreadygraphql.com/) — Schema 设计最佳实践

## 关联技术

- [→ Express](express.md) — Apollo Server 通过 `expressMiddleware` 集成到 Express 应用
- [→ Elasticsearch](elasticsearch.md) — Resolver 中的数据层查询底层使用 Elasticsearch
- [→ Socket.IO](socket-io.md) — 与 graphql-ws 共存，处理聊天和通知的实时通信
- [→ Real-time Architecture](../architecture/real-time.md) — GraphQL Subscription + Socket.IO 双通道实时架构
- [→ Data Flow](../architecture/data-flow.md) — GraphQL 查询链路在整体数据流中的位置
