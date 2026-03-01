# Authentication 多模式认证架构

## 概述

Colleague AI 平台采用多模式认证架构，支持 JWT 令牌认证、OAuth 社交登录（Google、Microsoft、Clever、ClassLink）、LTI 1.1/1.3 教育平台集成登录，以及 Discourse SSO 单点登录。系统通过 Redis 缓存用户上下文、基于角色的权限控制（RBAC）和 GraphQL 指令级别的授权机制，实现了安全且灵活的身份验证体系。

## 架构设计

```mermaid
sequenceDiagram
    participant FE as 前端应用
    participant MW as Express Middleware
    participant JWT as JWT 验证
    participant Cache as Redis 缓存
    participant ES as Elasticsearch
    participant OAuth as OAuth 提供商

    FE->>MW: 请求 (Authorization: Bearer token)
    MW->>JWT: 验证 JWT 签名
    JWT->>Cache: 查找 tokenCache (Map, 2min TTL)
    alt 缓存命中
        Cache-->>MW: 返回解码用户
    else 缓存未命中
        JWT->>JWT: jwt.verify(token, jwtSecret)
        JWT-->>Cache: 缓存解码结果
    end
    MW->>Cache: Redis getUser(userId)
    alt Redis 缓存命中
        Cache-->>MW: 返回用户信息
    else Redis 未命中
        MW->>ES: UserModel.getById(userId)
        ES-->>MW: 用户数据
        MW->>Cache: Redis setUser(userId, userInfo)
    end
    MW->>MW: 检查 blockedUsers
    MW->>FE: 挂载 req.user, 继续请求
```

```mermaid
sequenceDiagram
    participant User as 用户
    participant FE as 前端
    participant BE as 后端 GraphQL
    participant Google as Google OAuth
    participant MS as Microsoft OAuth
    participant Clever as Clever API
    participant CL as ClassLink API

    User->>FE: 点击社交登录
    alt Google 登录
        FE->>Google: OAuth 授权
        Google-->>FE: authorization_code
        FE->>BE: ssoSignIn(code, provider: "google")
        BE->>Google: 交换 access_token
        Google-->>BE: 用户信息 (email, name)
    else Microsoft 登录
        FE->>MS: MSAL 授权
        MS-->>FE: id_token
        FE->>BE: ssoSignIn(token, provider: "microsoft")
        BE->>BE: verifyMicrosoftIdToken(id_token)
    else Clever 登录
        FE->>Clever: OAuth 授权
        Clever-->>FE: authorization_code
        FE->>BE: ssoSignIn(code, provider: "clever")
        BE->>Clever: Basic Auth 交换 token
        Clever-->>BE: access_token
        BE->>Clever: 获取用户信息 (/v3/me)
    else ClassLink 登录
        FE->>CL: OAuth 授权
        CL-->>FE: access_token
        FE->>BE: ssoSignIn(token, provider: "classlink")
        BE->>CL: GET /v2/my/info
        CL-->>BE: ClassLinkUser 数据
    end
    BE->>BE: 查找或创建用户
    BE->>BE: 生成 JWT
    BE-->>FE: AuthResponse {token, user}
```

## 技术组成

| 技术 | 角色 | 版本 |
|------|------|------|
| jsonwebtoken | JWT 签发与验证 | ^9.0.2 |
| jwks-rsa | LTI 1.3 JWKS 公钥获取 | ^3.2.0 |
| @azure/msal-node | Microsoft OAuth 集成 | ^3.5.3 |
| googleapis | Google OAuth 集成 | ^144.0.0 |
| ims-lti | LTI 1.1 OAuth 签名验证 | ^3.0.2 |
| oauth | OAuth 1.0 签名（成绩回传） | ^0.10.2 |
| bcryptjs | 密码哈希 | ^2.4.3 |
| Redis | 用户上下文缓存 | ^4.6.15 |
| node-cache | 内存缓存（token 解析结果） | ^5.1.2 |

## 实现细节

### 细节 1：JWT 令牌验证与双层缓存

认证中间件采用了双层缓存策略：内存 Map 缓存 JWT 解析结果（2 分钟 TTL），Redis 缓存完整用户上下文信息。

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

### 细节 2：多层令牌提取策略

系统支持多种令牌传递方式：标准 Authorization header、请求体中的 authorization 字段（兼容 `sendBeacon` API），以及 Socket.IO 的 Cookie/handshake auth。

```typescript
// colleague-be/src/middleware/userContext.ts
export async function attachUserToRequest(req: Request, res: Response, callback) {
  // 优先从 Header 获取
  let token: string | undefined = req.header('Authorization')?.split(' ')[1]
  // 备选：从 body 获取（支持 sendBeacon）
  if (!token && req.body?.authorization) {
    const bodyAuth = req.body.authorization
    if (typeof bodyAuth === 'string' && bodyAuth.startsWith('Bearer ')) {
      token = bodyAuth.split(' ')[1]
    }
  }
  // ...验证并挂载用户信息到 req.user
}
```

### 细节 3：GraphQL 指令级权限控制

通过四层嵌套 Schema 指令实现精细化权限：`@auth`（基础认证）、`@orgAuth`（组织权限）、`@superAuth`（超级管理员）、`@researchAuth`（研究权限）。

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

### 细节 4：组织级 RBAC 权限检查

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

## 关键概念

1. **双层缓存策略**：内存 Map（2min）缓存 JWT 解码结果，Redis 缓存完整用户上下文，减少数据库查询约 95%
2. **多提供商 OAuth**：通过统一的 `ssoSignIn` GraphQL mutation 处理 Google、Microsoft、Clever、ClassLink 四种 OAuth 提供商，内部根据 provider 参数分派不同的验证逻辑
3. **被封禁用户全局集合**：`global.blockedUsers` 使用 Set 数据结构在内存中维护，实现 O(1) 的封禁检测，无需额外数据库查询
4. **GraphQL 指令级授权**：通过 Schema 指令而非中间件实现字段级别的权限控制，不同 resolver 可以声明不同的权限要求
5. **Socket.IO 认证**：WebSocket 连接在握手阶段通过 `io.use()` 中间件验证令牌，支持 auth payload、Authorization header 和 Cookie 三种方式

## 踩坑与经验

- **sendBeacon 兼容性**：浏览器的 `navigator.sendBeacon()` 无法设置自定义 Headers，因此在 quick-save 等场景需要将 token 放在 FormData body 中传递，并使用 `multer().none()` 先解析 FormData 再进行认证
- **Token 过期处理**：全局错误处理中间件专门捕获 `TokenExpiredError`，返回 401 状态码提示重新登录，与其他 500 错误区分处理
- **Redis 不可用降级**：当 Redis 缓存不可用时，系统直接查询 Elasticsearch 获取用户数据，确保认证流程不因缓存故障而完全中断
- **IP 地址提取**：支持 `x-forwarded-for`、`x-real-ip` 等多种代理场景，正确处理 IPv6 映射的 IPv4 地址前缀 `::ffff:`

## 延伸学习

- [JWT 规范 RFC 7519](https://datatracker.ietf.org/doc/html/rfc7519)
- [OAuth 2.0 授权框架](https://datatracker.ietf.org/doc/html/rfc6749)
- [MSAL Node.js 文档](https://github.com/AzureAD/microsoft-authentication-library-for-js)
- [Clever OAuth 集成指南](https://dev.clever.com/docs/identity-api)
- [ClassLink API 文档](https://help.classlink.com/s/article/v2-my-info)

## 关联技术

- [Express 后端框架](../backend/express.md) - 认证中间件的宿主框架
- [LTI 集成](lti-integration.md) - LTI 协议的认证流程
- [Redis 缓存](../backend/redis.md) - 用户上下文缓存存储
- [实时通信](real-time.md) - Socket.IO 连接认证
