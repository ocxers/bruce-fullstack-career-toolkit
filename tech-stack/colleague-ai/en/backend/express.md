# Express

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://expressjs.com/ |
| Documentation | https://expressjs.com/en/5x/api.html |
| GitHub | https://github.com/expressjs/express |
| Version in Project | ^5.1.0 |
| Layer | Backend |
| License | MIT |

## What Is It?

Express is the most widely used web application framework in the Node.js ecosystem, providing a minimalist HTTP service abstraction layer. Core features:

1. **Middleware Pipeline**: Requests pass through an ordered middleware chain, with each layer responsible for a single concern (authentication, logging, configuration injection, etc.)
2. **Router Modular Routing**: Routes for different business domains are split into independent modules via `Router()` and mounted by prefix
3. **Express 5 Native Async Support**: Async errors in route handlers are automatically caught and forwarded to error-handling middleware, eliminating the need for `try/catch` or `express-async-errors`

## Why Was It Chosen?

Key reasons for choosing Express 5 [Inferred]:

- **Ecosystem Maturity**: The Node.js framework with the highest weekly npm downloads; third-party middleware (`cors`, `multer`, `body-parser`) works out of the box
- **Official Apollo Server Integration**: `@as-integrations/express5` provides a first-class Express 5 + Apollo 4 integration adapter
- **Low Migration Cost**: Minimal API changes when upgrading from Express 4 to 5, with a gentle team learning curve
- **Socket.IO Coexistence**: Express 5's `http.Server` can simultaneously host REST, GraphQL, and WebSocket protocols

### Framework Comparison

| Feature | Express 5 | Fastify | Koa |
|------|-----------|---------|-----|
| Ecosystem Richness | Very High (largest community) | Medium (rapidly growing) | Limited |
| Native Async Error Handling | Supported in 5.x | Native support | Native support |
| Apollo Server Integration | `@as-integrations/express5` | Requires community adapter | Requires community adapter |
| Performance Benchmark | Medium | Highest (schema-based) | Medium |
| Learning Curve | Lowest | Low | Low |
| Socket.IO Compatibility | Native | Requires extra configuration | Requires extra configuration |

## How Is It Used in the Project?

### Use Case 1: Application Initialization and Middleware Chain

The Express application startup flow in `app.ts` demonstrates the complete middleware orchestration pattern:

```typescript
// colleague-be/src/app.ts
const app = express()

// 1. Global middleware
app.use(cors())
app.enable('trust proxy')
app.use(express.urlencoded({ extended: false }))
app.use(jsonWithDefault({ limit: '200mb', verify: (req, _, buf) => ((req as any).rawBody = buf) }))

// 2. Global route interceptor — inject configuration into request object
app.all('*splat', async (req, res, next) => {
  if (req.url === '/') {
    res.send({ code: 200, message: 'Welcome...' })
  } else if (req.url === '/stripe-webhook') {
    next()
  } else {
    appendConfigToRequest(req, res, next)
  }
})

// 3. Public routes (no authentication required)
app.use('/api/public/', routes.publicRoutes)

// 4. Protected routes (authentication + config injection + subscription check + logging)
app.use(
  '/api/',
  [ensureAuthenticated, appendConfigToRequest, subscriptionCheckMiddleware, chromeExtensionLoggingMiddleware],
  routes.authRoutes
)

// 5. GraphQL endpoint
app.use('/graphql', cors(), express.json(), expressMiddleware(server, { context: async ({ req, res }) => { ... } }))
```

Note that `'*splat'` is Express 5's new wildcard syntax, replacing `'*'` from Express 4.

### Use Case 2: Modular Route Registration

Routes are split by business domain into two groups: public routes (4 modules) and authenticated routes (12 modules):

```typescript
// colleague-be/src/routes/index.ts
const publicRoutes = Router()
publicRoutes.use('/upload', uploadPublicApi)
publicRoutes.use('/sso', ssoPublicApi)
publicRoutes.use('/lti', ltiApi)

const authRoutes = Router()
authRoutes.use('/ai', AIApi)          // AI chat, image generation
authRoutes.use('/agent', agentApi)    // AI Agent workflows
authRoutes.use('/coredocs', coreDocsApi) // Document knowledge base
authRoutes.use('/research', researchApi) // Research tools
// ... 12 authenticated route modules in total
```

Each module defines specific endpoints internally, e.g., `routes/ai/index.ts`:

```typescript
const router = Router()
router.post('/chat/v2', NewAIController.chatV2)
router.post('/images/prediction', NewAIController.getPrediction)
```

### Use Case 3: Authentication Middleware Chain

The authentication middleware completes JWT parsing -> Redis cache lookup -> user info attachment through callback nesting:

```typescript
// colleague-be/src/middleware/authentication.ts
const ensureAuthenticated = async (req: Request, res: Response, next: NextFunction) => {
  await attachUserToRequest(req, res, async () => {
    await UserModel.checkAiProviderChanged(req.user?.id ?? '')
    next?.()
  })
}
```

## Key Concepts

### Concept 1: Middleware Pipeline

The core model of Express is the middleware pipeline, where each layer passes control via `next()`. The request processing order in this project:

`cors → bodyParser → configInject → authentication → subscriptionCheck → logging → routeHandler`

### Concept 2: Router Instance Isolation

`Router()` creates independent router instances with their own middleware stacks. The project isolates public APIs from protected APIs through two Routers — `publicRoutes` and `authRoutes` — avoiding the need to repeatedly declare authentication logic on every route.

### Concept 3: Express 5 Wildcard Syntax

Express 5 deprecated `app.all('*')` in favor of named parameters `app.all('*splat')`. This is a breaking change based on `path-to-regexp` v8, where all wildcards must use named parameters.

### Concept 4: Error-Handling Middleware

Express error-handling middleware is identified by its four-parameter signature `(err, req, res, next)`. The project implements centralized error handling:

```typescript
app.use((err: unknown, req: express.Request, res: express.Response, next: express.NextFunction) => {
  if (res.headersSent) {
    return next(error)  // SSE streaming response already started, delegate to default handler
  }
  if (errName === 'TokenExpiredError') {
    return res.status(401).json({ error: 'Token has expired.' })
  }
  return res.status(500).json({ error: 'An error occurred.' })
})
```

### Concept 5: Integration Pattern with Apollo Server

Express 5 mounts Apollo Server as route middleware via `expressMiddleware` from `@as-integrations/express5`, enabling GraphQL and REST to share the same `http.Server`. DataLoader instances are injected in the context factory function to solve the N+1 query problem.

## Pitfalls & Lessons Learned

### Key Differences Between Express 5 and Express 4

1. **Wildcard Syntax Change**: `app.all('*')` must be changed to `app.all('*splat')`, otherwise a path parsing error is thrown at startup
2. **`body-parser` Behavior Change**: Express 5's built-in `express.json()` returns `undefined` instead of `{}` for empty bodies. The project restored the old behavior through a `jsonWithDefault` wrapper function:
   ```typescript
   function jsonWithDefault(options?: bodyParser.OptionsJson) {
     const jsonParser = express.json(options)
     return (req, res, next) => {
       jsonParser(req, res, (err) => {
         if (err) return next(err)
         if (req.body === undefined) req.body = {}  // Restore v1 behavior
         next()
       })
     }
   }
   ```
3. **Apollo Integration Package Change**: Express 5 is incompatible with `@as-integrations/express4`; you must use `@as-integrations/express5`
4. **`multer` Version Requirement**: Express 5 requires `multer@2.x` (project uses `^2.0.2`); `multer@1.x` is incompatible
5. **`req.ip` Behavior**: After enabling `trust proxy` in Express 5, the parsing logic for `req.ip` is stricter; the project implements a complete IP retrieval fallback chain in `userContext.ts`

## Further Learning

- [Express 5 Migration Guide](https://expressjs.com/en/guide/migrating-5.html)
- [Express 5 API Reference](https://expressjs.com/en/5x/api.html)
- [Express Middleware Best Practices](https://expressjs.com/en/advanced/best-practice-performance.html)
- [path-to-regexp v8 Changes](https://github.com/pillarjs/path-to-regexp/releases/tag/v8.0.0)

## Related Technologies

- [-> Apollo GraphQL](graphql.md) — GraphQL endpoint mounted as Express middleware via `expressMiddleware`
- [-> Redis](redis.md) — Authentication middleware caches user information via Redis to speed up request processing
- [-> Socket.IO](socket-io.md) — Shares the same `http.Server` with Express, differentiating WebSocket protocol via `upgrade` events
- [-> Authentication](../architecture/authentication.md) — JWT authentication middleware chain (`ensureAuthenticated` -> `attachUserToRequest`)
