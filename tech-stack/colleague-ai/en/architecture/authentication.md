# Authentication Multi-Mode Architecture

## Overview

Colleague AI employs a multi-mode authentication architecture supporting JWT token authentication, OAuth social login (Google, Microsoft, Clever, ClassLink), LTI 1.1/1.3 educational platform integration login, and Discourse SSO single sign-on. The system achieves a secure and flexible identity verification framework through Redis-cached user context, Role-Based Access Control (RBAC), and GraphQL directive-level authorization mechanisms.

## Architecture Design

```mermaid
sequenceDiagram
    participant FE as Frontend App
    participant MW as Express Middleware
    participant JWT as JWT Verification
    participant Cache as Redis Cache
    participant ES as Elasticsearch
    participant OAuth as OAuth Provider

    FE->>MW: Request (Authorization: Bearer token)
    MW->>JWT: Verify JWT signature
    JWT->>Cache: Look up tokenCache (Map, 2min TTL)
    alt Cache hit
        Cache-->>MW: Return decoded user
    else Cache miss
        JWT->>JWT: jwt.verify(token, jwtSecret)
        JWT-->>Cache: Cache decoded result
    end
    MW->>Cache: Redis getUser(userId)
    alt Redis cache hit
        Cache-->>MW: Return user info
    else Redis miss
        MW->>ES: UserModel.getById(userId)
        ES-->>MW: User data
        MW->>Cache: Redis setUser(userId, userInfo)
    end
    MW->>MW: Check blockedUsers
    MW->>FE: Attach req.user, continue request
```

```mermaid
sequenceDiagram
    participant User as User
    participant FE as Frontend
    participant BE as Backend GraphQL
    participant Google as Google OAuth
    participant MS as Microsoft OAuth
    participant Clever as Clever API
    participant CL as ClassLink API

    User->>FE: Click social login
    alt Google Login
        FE->>Google: OAuth authorization
        Google-->>FE: authorization_code
        FE->>BE: ssoSignIn(code, provider: "google")
        BE->>Google: Exchange access_token
        Google-->>BE: User info (email, name)
    else Microsoft Login
        FE->>MS: MSAL authorization
        MS-->>FE: id_token
        FE->>BE: ssoSignIn(token, provider: "microsoft")
        BE->>BE: verifyMicrosoftIdToken(id_token)
    else Clever Login
        FE->>Clever: OAuth authorization
        Clever-->>FE: authorization_code
        FE->>BE: ssoSignIn(code, provider: "clever")
        BE->>Clever: Basic Auth exchange token
        Clever-->>BE: access_token
        BE->>Clever: Get user info (/v3/me)
    else ClassLink Login
        FE->>CL: OAuth authorization
        CL-->>FE: access_token
        FE->>BE: ssoSignIn(token, provider: "classlink")
        BE->>CL: GET /v2/my/info
        CL-->>BE: ClassLinkUser data
    end
    BE->>BE: Find or create user
    BE->>BE: Generate JWT
    BE-->>FE: AuthResponse {token, user}
```

## Technology Components

| Technology | Role | Version |
|------------|------|---------|
| jsonwebtoken | JWT issuance and verification | ^9.0.2 |
| jwks-rsa | LTI 1.3 JWKS public key retrieval | ^3.2.0 |
| @azure/msal-node | Microsoft OAuth integration | ^3.5.3 |
| googleapis | Google OAuth integration | ^144.0.0 |
| ims-lti | LTI 1.1 OAuth signature verification | ^3.0.2 |
| oauth | OAuth 1.0 signing (grade passback) | ^0.10.2 |
| bcryptjs | Password hashing | ^2.4.3 |
| Redis | User context caching | ^4.6.15 |
| node-cache | In-memory caching (token decode results) | ^5.1.2 |

## Implementation Details

### Detail 1: JWT Token Verification with Dual-Layer Cache

The authentication middleware employs a dual-layer caching strategy: an in-memory Map caching JWT decode results (2-minute TTL), and Redis caching complete user context information.

```typescript
// colleague-be/src/middleware/userContext.ts
const tokenCache = new Map<string, ITokenUser>()
const CACHE_EXPIRE_TIME = 2 * 60 * 1000 // 2 minutes

export async function getUserFromToken(token: string, req?: Request) {
  if (tokenCache.has(token)) {
    return tokenCache.get(token)
  }
  return new Promise((resolve, reject) => {
    jwt.verify(token, jwtSecret, (err: any, decoded: any) => {
      if (err) {
        reject(new GraphQLError('Invalid Authorization!', {
          extensions: { code: 'UNAUTHENTICATED' }
        }))
      } else {
        tokenCache.set(token, decoded.user)
        setTimeout(() => tokenCache.delete(token), CACHE_EXPIRE_TIME)
        resolve(decoded.user)
      }
    })
  })
}
```

### Detail 2: Multi-Layer Token Extraction Strategy

The system supports multiple token delivery methods: standard Authorization header, the `authorization` field in the request body (for `sendBeacon` API compatibility), and Socket.IO Cookie/handshake auth.

```typescript
// colleague-be/src/middleware/userContext.ts
export async function attachUserToRequest(req: Request, res: Response, callback) {
  // Priority: extract from Header
  let token: string | undefined = req.header('Authorization')?.split(' ')[1]
  // Fallback: extract from body (supports sendBeacon)
  if (!token && req.body?.authorization) {
    const bodyAuth = req.body.authorization
    if (typeof bodyAuth === 'string' && bodyAuth.startsWith('Bearer ')) {
      token = bodyAuth.split(' ')[1]
    }
  }
  // ...verify and attach user info to req.user
}
```

### Detail 3: GraphQL Directive-Level Access Control

Fine-grained permissions are implemented through four nested schema directives: `@auth` (basic authentication), `@orgAuth` (organization permissions), `@superAuth` (super admin), and `@researchAuth` (research permissions).

```typescript
// colleague-be/src/app.ts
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

### Detail 4: Organization-Level RBAC Permission Checks

```typescript
// colleague-be/src/middleware/orgAuthentication.ts
const ensureOrgAuthenticated = async (req, res, next) => {
  await attachUserToRequest(req, res, async () => {
    const roleId = req.user?.roleId
    const { data: role } = await RoleModel.getById(roleId)
    const permissions = role[0]?.permissions?.filter(p =>
      p.code === EPermission.OrgInsights || p.code === EPermission.UsageForOrg
    )
    if (permissions.length === 0) {
      throw new GraphQLError('Insufficient permissions', {
        extensions: { code: 'UNAUTHENTICATED' }
      })
    }
    next?.()
  })
}
```

## Key Concepts

1. **Dual-Layer Caching Strategy**: An in-memory Map (2min) caches JWT decode results while Redis caches complete user context, reducing database queries by approximately 95%
2. **Multi-Provider OAuth**: A unified `ssoSignIn` GraphQL mutation handles four OAuth providers -- Google, Microsoft, Clever, and ClassLink -- dispatching to different verification logic internally based on the provider parameter
3. **Blocked User Global Set**: `global.blockedUsers` uses an in-memory Set data structure for O(1) ban detection without additional database queries
4. **GraphQL Directive-Level Authorization**: Field-level access control is implemented through schema directives rather than middleware, allowing different resolvers to declare different permission requirements
5. **Socket.IO Authentication**: WebSocket connections are verified during the handshake phase via `io.use()` middleware, supporting auth payload, Authorization header, and Cookie as three token delivery methods

## Pitfalls & Lessons Learned

- **sendBeacon Compatibility**: The browser's `navigator.sendBeacon()` cannot set custom Headers, so for scenarios like quick-save, the token must be passed in the FormData body, with `multer().none()` parsing the FormData before authentication
- **Token Expiration Handling**: The global error handling middleware specifically catches `TokenExpiredError`, returning a 401 status code prompting re-login, handled separately from other 500 errors
- **Redis Unavailability Fallback**: When the Redis cache is unavailable, the system falls back to querying Elasticsearch directly for user data, ensuring the authentication flow is not entirely disrupted by cache failures
- **IP Address Extraction**: Supports multiple proxy scenarios including `x-forwarded-for` and `x-real-ip`, correctly handling the IPv6-mapped IPv4 address prefix `::ffff:`

## Further Learning

- [JWT Specification RFC 7519](https://datatracker.ietf.org/doc/html/rfc7519)
- [OAuth 2.0 Authorization Framework](https://datatracker.ietf.org/doc/html/rfc6749)
- [MSAL Node.js Documentation](https://github.com/AzureAD/microsoft-authentication-library-for-js)
- [Clever OAuth Integration Guide](https://dev.clever.com/docs/identity-api)
- [ClassLink API Documentation](https://help.classlink.com/s/article/v2-my-info)

## Related Technologies

- [Express Backend Framework](../backend/express.md) - Host framework for authentication middleware
- [LTI Integration](lti-integration.md) - Authentication flow for the LTI protocol
- [Redis Cache](../backend/redis.md) - User context cache storage
- [Real-Time Communication](real-time.md) - Socket.IO connection authentication
