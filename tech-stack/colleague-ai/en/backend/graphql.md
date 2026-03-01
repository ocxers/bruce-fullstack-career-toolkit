# Apollo Server + GraphQL

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://www.apollographql.com/ |
| Documentation | https://www.apollographql.com/docs/apollo-server/ |
| GitHub | https://github.com/apollographql/apollo-server |
| Version in Project | @apollo/server ^4.12.2, @apollo/client ^3.14.0, graphql ^16.12.0 (BE) / ^16.8.1 (FE), graphql-ws ^6.0.6, graphql-subscriptions ^3.0.0 |
| Layer | Backend + Frontend |
| License | MIT |

## What Is It?

GraphQL is an API query language and runtime open-sourced by Facebook, allowing clients to precisely declare the data structures they need and the server to return data on demand. Apollo is a full-stack ecosystem built around GraphQL:

- **Apollo Server (Backend)**: A Node.js-based GraphQL server framework responsible for schema definition, resolver execution, directive processing, and WebSocket subscriptions
- **Apollo Client (Frontend)**: A React-side GraphQL client providing `useQuery`, `useMutation`, `useSubscription` hooks with built-in `InMemoryCache` for local caching
- **graphql-ws**: A WebSocket-based GraphQL subscription transport layer protocol, replacing the deprecated `subscriptions-transport-ws`

In the Colleague AI project, GraphQL serves as the primary API layer handling structured Query/Mutation/Subscription requests, while REST API handles scenarios like file uploads, Stripe webhooks, and public endpoints.

## Why Was It Chosen?

| Dimension | GraphQL (Apollo) | REST-only | tRPC |
|------|------------------|-----------|------|
| On-Demand Data Fetching | Clients declare required fields, avoiding over-fetching | Fixed return structures, requiring multiple endpoints or query params | Type-safe but returns complete objects |
| Strongly Typed Schema | SDL definition + codegen auto-generates TypeScript types | Requires additional OpenAPI/Swagger | Compile-time type inference, no schema needed |
| Real-time Communication | Native Subscription support (graphql-ws) | Requires additional WebSocket/SSE integration | Requires additional integration |
| Multi-Domain Aggregation | Single endpoint aggregating 40+ domain modules | Requires maintaining numerous independent endpoints | Better suited for single domains |
| Frontend-Backend Coupling | Low — frontend freely composes queries | Medium — frontend depends on endpoint design | High — shared monorepo types |
| Ecosystem Maturity | Rich (Apollo DevTools, codegen, directive system) | Most widespread | Newer ecosystem |

Core reasons for choosing the GraphQL + REST hybrid approach [Inferred]:
1. **Complex Education Platform Domain**: Involving 40+ modules for users, courses, classrooms, AI conversations, slides, etc. — GraphQL's single-endpoint aggregation advantage is significant
2. **Real-time Interaction Needs**: Scenarios like AI slide generation progress updates and classroom simulations require Subscriptions
3. **REST Supplement**: Scenarios unsuitable for GraphQL — file uploads (multer), Stripe webhooks (raw body), SSE streaming responses — use REST

## How Is It Used in the Project?

### Use Case 1: Schema Definition and Resolver Modular Architecture

The project uses a **modular domain-based** pattern to organize the GraphQL layer, using `@graphql-tools/merge` to merge 40+ sub-modules:

**Schema Structure (`colleague-be/src/graphql/typeDefs/`):**

```typescript
// root.ts — Define root types and custom directives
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
// index.ts — Merge all sub-module schemas
import { mergeTypeDefs } from '@graphql-tools/merge'
const typeDefs = mergeTypeDefs([
  root, auth, lessonPlan, lessonPlanFolder, mathTask,
  organization, conversationMeta, conversationMessage,
  classroom, classroomAssignment, slides, aiGrading,
  // ... 40+ sub-modules in total
])
```

**Resolver Structure (`colleague-be/src/graphql/resolvers/`):**

```typescript
// auth.resolvers.ts — Typical resolver pattern
const authResolvers: Resolvers = {
  Mutation: {
    signIn,       // Split into separate file auth/signIn.ts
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
    // Field-level resolver: nested resolution of User's organization association
    userOrg: async (user: Partial<UserType> | undefined) => {
      if (!user?.organization) return null
      const { data: organizationEs } = await OrganizationModel.getByValue(user.organization)
      return organizationEs?.[0] || null
    }
  }
}
```

### Use Case 2: Custom Directive Permission Control System

The project implements a **4-tier permission directive** system, intercepting requests at the schema level via `mapSchema` from `@graphql-tools/utils`:

```typescript
// directives/auth.ts — Base authentication directive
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

In `app.ts`, the four directives are nested in an onion model:

```typescript
// app.ts — Directive nesting to build schema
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

Declarative usage in TypeDefs:

```graphql
extend type Query {
  getUsers(input: UsersInput!): UsersResponse @auth          # Regular logged-in user
  dailyRegisteredUsers(...): ... @superAuth                   # Super admin
  orgActiveUsers(input: ...): ... @orgAuth                    # Organization admin
}
```

### Use Case 3: WebSocket Subscription Real-time Push

The project uses the `graphql-ws` protocol to implement GraphQL Subscriptions, coexisting with Socket.IO on the same HTTP server:

**Backend Configuration (`app.ts`):**

```typescript
// WebSocket and Socket.IO coexistence — manual upgrade event handling
const wsServer = new WebSocketServer({ noServer: true })

httpServer.on('upgrade', (request, socket, head) => {
  const { pathname } = new URL(request.url!, `http://${request.headers.host}`)
  if (pathname === '/graphql/ws') {
    wsServer.handleUpgrade(request, socket, head, (ws) => {
      wsServer.emit('connection', ws, request)
    })
  }
  // /colleague/ path handled by Socket.IO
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

**Subscription Resolver Example (Slides Generation Progress):**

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
        return true  // Filter by lessonPlanId, only push to relevant clients
      }
    )
  }
}
```

**Frontend Apollo Client Configuration (`ApolloClient.ts`):**

```typescript
// Use split to route by operation type: Subscription → WebSocket, Query/Mutation → HTTP
const link = split(
  ({ query }) => {
    const definition = getMainDefinition(query)
    return definition.kind === 'OperationDefinition' && definition.operation === 'subscription'
  },
  wsLink,    // graphql-ws client
  httpAuthLink  // HTTP + Auth chain
)

export const apolloClient = new ApolloClient({
  link,
  cache: new InMemoryCache()
})
```

```typescript
// Frontend consuming real-time data with useSubscription hook
import { useSubscription } from '@apollo/client'
import { SIMULATION_RESPONSES_SUBSCRIPTION } from 'src/constants/gql'

useSubscription(SIMULATION_RESPONSES_SUBSCRIPTION, {
  variables: { userId },
  onData: ({ data }) => {
    // Handle real-time AI simulation/generation progress push
  }
})
```

### Use Case 4: DataLoader and Context Injection

The project injects DataLoader instances in Apollo Server's `context` factory to solve the N+1 query problem:

```typescript
// app.ts — Create new DataLoader instances per request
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
// classroomUserRelation.resolvers.ts — Using DataLoader in resolvers
getClassroomRelationships: async (_, args, { req, userLoader }, info) => {
  const res = await ClassroomUserRelationModel.searchClassroomUserRelations(
    args.input, userLoader, getQueryFields(info, 'data')
  )
  return res
}
```

## Key Concepts (5)

### 1. Schema-First Development Workflow
The project adopts a Schema-First approach — first defining TypeDefs using SDL (Schema Definition Language), then writing corresponding Resolvers. TypeScript types are auto-generated via `graphql-codegen` (`codegen.yml` configuration), ensuring resolver implementations always stay consistent with schema definitions.

### 2. Schema Directive Transform
Unlike Apollo Server 3's `SchemaDirectiveVisitor`, the project uses the `mapSchema` + `getDirective` API from `@graphql-tools/utils` to implement custom directives. This is the recommended pattern for Apollo Server 4, achieving declarative permission control by traversing schema fields, matching directives, and wrapping resolvers.

### 3. Link Chain (Frontend Transport Chain)
Apollo Client uses a chain pipeline composed of `ApolloLink` to process requests. The project's link chain is: `authLink` (inject JWT token) -> `split` (route by operation type) -> `httpLink` (Query/Mutation) or `wsLink` (Subscription).

### 4. Subscription Transport (graphql-ws)
The project uses `graphql-ws` as the Subscription transport layer, combined with `graphql-subscriptions`' `PubSub`/`withFilter` for publishing and filtering events on the backend. WebSocket connections are routed via manual `upgrade` event handling to ensure coexistence with Socket.IO.

### 5. graphql-codegen Type Generation
TypeScript type definitions (`src/typings/graphql.ts`) are auto-generated from TypeDef files via `@graphql-codegen/cli`. The backend uses `typescript` + `typescript-resolvers` plugins, while the frontend uses `client-preset`. During development, `npm-watch` monitors TypeDef file changes for automatic regeneration.

## Pitfalls & Lessons Learned

### 1. WebSocket and Socket.IO Port Coexistence
The project simultaneously uses `graphql-ws` (Subscriptions) and `Socket.IO` (chat/notifications), both requiring WebSocket. The solution is `WebSocketServer({ noServer: true })` + manual `upgrade` event routing by URL path: `/graphql/ws` for graphql-ws, `/colleague/` for Socket.IO.

### 2. Special Handling for Subscription Authentication
HTTP requests can handle authentication through the middleware chain, but WebSocket connections only pass `connectionParams` during the handshake. The project manually parses `connectionParams.Authorization` in the `useServer` `context` callback, calling `getUserFromToken` to complete authentication.

### 3. Express 5 Integration
The project uses Express 5 (`express ^5.1.0`) + `@as-integrations/express5`, rather than Apollo Server 4's built-in Express 4 integration. This is because Express 5 changed `body-parser` behavior (empty body returns `undefined` instead of `{}`), and the project restored v1 behavior through a custom `jsonWithDefault` middleware.

### 4. Frontend WebSocket Reconnection Strategy
Apollo Client's `graphql-ws` is configured with a complete reconnection mechanism: `retryAttempts: 6`, `keepAlive: 10000ms` heartbeat, `lazy: true` on-demand connection. Additionally, `online`/`offline` network event listeners and a manual reconnection probe (sending `{ __typename }` query to verify connection) are implemented.

### 5. Production Introspection Control
`introspection: !process.env.appHost?.includes('platform')` ensures schema introspection is disabled in production (`platform`), while using the Landing Page plugin to differentiate between development/production GraphQL Playground environments.

## Further Learning

- [Apollo Server 4 Official Documentation](https://www.apollographql.com/docs/apollo-server/) — Complete server-side API reference
- [Apollo Client React Documentation](https://www.apollographql.com/docs/react/) — Hooks, cache strategies, link chain
- [graphql-ws Protocol Specification](https://github.com/enisdenjo/graphql-ws/blob/master/PROTOCOL.md) — Understanding WebSocket handshake and message format
- [GraphQL Schema Directives (graphql-tools)](https://the-guild.dev/graphql/tools/docs/schema-directives) — Custom directive development with mapSchema
- [GraphQL Code Generator](https://the-guild.dev/graphql/codegen) — Complete toolchain for generating types from schema
- [Designing GraphQL Schemas (Marc-Andre Giroux)](https://book.productionreadygraphql.com/) — Schema design best practices

## Related Technologies

- [-> Express](express.md) — Apollo Server integrates into the Express application via `expressMiddleware`
- [-> Elasticsearch](elasticsearch.md) — Data layer queries in resolvers use Elasticsearch under the hood
- [-> Socket.IO](socket-io.md) — Coexists with graphql-ws, handling real-time communication for chat and notifications
- [-> Real-time Architecture](../architecture/real-time.md) — GraphQL Subscription + Socket.IO dual-channel real-time architecture
- [-> Data Flow](../architecture/data-flow.md) — Position of GraphQL query chain in the overall data flow
