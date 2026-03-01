# LTI 教育平台集成

## 概述

Colleague AI 通过 LTI（Learning Tools Interoperability）标准与 Canvas、Schoology、Blackboard 等主流 LMS（Learning Management System）平台实现深度集成。系统同时支持 LTI 1.1（OAuth 签名验证）和 LTI 1.3（OIDC + JWT），提供教师端内容嵌入、作业分配、成绩回传和用户自动同步等功能，使 Colleague AI 能无缝嵌入到学校现有的教学工作流中。

## 架构设计

```mermaid
sequenceDiagram
    participant LMS as LMS 平台<br/>(Canvas/Schoology)
    participant BE as Colleague 后端
    participant Cache as Redis 缓存
    participant FE as Colleague 前端
    participant ES as Elasticsearch

    Note over LMS,FE: LTI 1.1 启动流程
    LMS->>BE: POST /lti/v1.1/launch<br/>(OAuth 签名 + 用户信息)
    BE->>BE: ims-lti 验证 OAuth 签名
    BE->>BE: 提取 LtiUser 信息
    BE->>Cache: setEx("lti-user", oneTimeCode, 100s)
    BE->>FE: 302 Redirect /lti/launch?code=xxx
    FE->>BE: GraphQL ltiSignIn(code)
    BE->>Cache: getAndInvalidate("lti-user", code)
    BE->>ES: 查找或创建用户
    BE-->>FE: AuthResponse {token, user}
```

```mermaid
sequenceDiagram
    participant LMS as LMS 平台
    participant BE as Colleague 后端
    participant Cache as Redis 缓存
    participant FE as Colleague 前端

    Note over LMS,FE: LTI 1.3 OIDC 启动流程
    LMS->>BE: POST /lti/oidc-initiate<br/>(login_hint, lti_message_hint)
    BE->>LMS: 302 Redirect auth_endpoint<br/>(response_type=id_token)
    LMS->>BE: POST /lti/launch (id_token)
    BE->>BE: parseLtiToken(id_token)
    BE->>Cache: setEx("lti-user", code, 60s)
    BE->>Cache: setEx("lti-course", code, 60s)
    BE->>FE: 302 Redirect /lti/launch?code=xxx
    FE->>BE: syncLaunchContext(code)
    BE->>BE: 同步 Classroom + 用户
    BE-->>FE: classroomId
```

```mermaid
sequenceDiagram
    participant Student as 学生
    participant FE as 前端
    participant BE as 后端
    participant LMS as LMS 平台

    Note over Student,LMS: 成绩回传流程
    Student->>FE: 完成互动作业
    FE->>BE: POST /lti/v1.1/assignment/grade
    BE->>BE: OAuth 1.0 签名 (HMAC-SHA1)
    BE->>LMS: POST outcomeServiceUrl (XML)
    LMS-->>BE: 成绩接收确认
    BE-->>FE: Grade submitted
```

## 技术组成

| 技术 | 角色 | 版本 |
|------|------|------|
| ims-lti | LTI 1.1 OAuth 签名验证 | ^3.0.2 |
| jwks-rsa | LTI 1.3 JWT 公钥获取 | ^3.2.0 |
| jsonwebtoken | LTI 1.3 id_token 解析 | ^9.0.2 |
| oauth | OAuth 1.0 成绩回传签名 | ^0.10.2 |
| Redis | 一次性 code 缓存 | ^4.6.15 |
| Express 5 | LTI 路由处理 | ^5.1.0 |

## 实现细节

### 细节 1：LTI 路由结构

系统将 LTI 路由注册为公开路由（无需认证），因为 LTI 启动请求来自 LMS 平台的 iframe。

```typescript
// colleague-be/src/routes/index.ts
const publicRoutes = Router()
publicRoutes.use('/lti', ltiApi)  // LTI 路由无需 JWT 认证

// colleague-be/src/routes/lti/index.ts
// LTI 1.1 Routes
router.get('/v1.1/config', LtiController.getLti11Config)
router.post('/v1.1/launch', LtiController.handleLti11Launch)
router.post('/v1.1/editor', LtiController.handleLti11Editor)
router.post('/v1.1/assignment', LtiController.handleLti11AssignmentSelection)
router.post('/v1.1/assignment/view', LtiController.handleLti11Assignment)
router.post('/v1.1/assignment/grade', LtiController.handleLti11AssignmentGrade)
router.post('/v1.1/home', LtiController.handleLti11Home)

// LTI 1.3 Routes
router.post('/oidc-initiate', LtiController.oidcInitiate)
router.post('/launch', LtiController.launch)
router.get('/.well-known/jwks.json', LtiController.getJwks)
```

### 细节 2：LTI 1.1 OAuth 签名验证与智能平台检测

```typescript
// colleague-be/src/controllers/lti/LtiController.ts
async function verifyOauthSignature(req: Request): Promise<boolean> {
  const ltiConfig = await getLti11Config(req)
  const provider = new lti.Provider(
    req.body.oauth_consumer_key,
    decrypt(ltiConfig.secret)  // 密钥加密存储在 Elasticsearch
  )
  return provider.valid_request(req, (err, isValid) => {
    return !err && isValid
  })
}

// 智能检测 LMS 平台类型
public handleLti11Launch = async (req: Request, res: Response) => {
  // Canvas 特征检测
  if (req.body.custom_canvas_api_domain || req.body.custom_canvas_course_id) {
    req.body.ext_lms = 'canvas'
  } else if (!req.body.ext_lms) {
    req.body.ext_lms = 'schoology'  // 默认 Schoology
  }
  // 根据 return URL 判断启动类型
  const selectReturnUrl = req.body.content_item_return_url
  if (selectReturnUrl) {
    // 内容选择器模式（深度链接）
  } else {
    // 首页启动模式
  }
}
```

### 细节 3：一次性 Code 安全交换

LTI 登录采用一次性 code 模式：后端生成 UUID code 存入 Redis（60-100 秒 TTL），前端通过 code 交换用户信息后立即失效。

```typescript
// colleague-be/src/controllers/lti/LtiController.ts
async lti11SSO(req: Request, res: Response) {
  const ltiUser: LtiUser = {
    oauthId: req.body.user_id,
    firstName: req.body.lis_person_name_given,
    lastName: req.body.lis_person_name_family,
    role: req.body.ext_roles?.toLowerCase().includes('instructor')
      ? 'teacher' : 'student',
    ...(req.body.lis_person_contact_email_primary && {
      email: req.body.lis_person_contact_email_primary
    })
  }
  const oneTimeCode = uuidv4()
  await cacheService.setEx('lti-user', oneTimeCode, JSON.stringify(ltiUser), 100)
  redirectUrl.searchParams.append('code', oneTimeCode)
  return redirectUrl
}
```

### 细节 4：LTI 1.1 成绩回传 (Outcomes Service)

成绩回传通过 OAuth 1.0 HMAC-SHA1 签名的 XML 请求发送到 LMS 的 outcomeServiceUrl。

```typescript
// colleague-be/src/controllers/lti/LtiController.ts
public handleLti11AssignmentGrade = async (req: Request, res: Response) => {
  const xml = LTI11_GRADE_XML_CONFIG
    .replace('{{lis_result_sourcedid}}', sourcedId)
    .replace('{{result_score}}', req.body.grade || '0')

  const oauth = new OAuth('', '',
    req.body.oauth_consumer_key,
    decrypt(ltiConfig.secret),
    '1.0', '', 'HMAC-SHA1'
  )
  oauth.post(outcomeServiceUrl, '', '', xml, 'application/xml',
    (err, data, response) => {
      if (err) return res.status(500).send('Failed to submit grade')
      res.send('Grade submitted successfully')
    }
  )
}
```

### 细节 5：LTI 1.3 课程同步

LTI 1.3 启动后自动同步课程名册，创建/更新 Classroom 和用户关系。

```typescript
// colleague-be/src/controllers/lti/LtiController.ts
public async syncLaunchContext(code: string): Promise<string> {
  const ltiCourse = JSON.parse(await cacheService.getAndInvalidate('lti-course', code))
  // 查找或创建 Classroom
  let classroom = await ESHelpers.get(ClassroomModel.indexName,
    { query: { term: { sourcedId: ltiCourse.id } } })
  // 获取 LMS 课程名册
  const enrollments = await LtiService.fetchCourseRoster(ltiCourse.namesrolesUrl)
  // 创建缺失的用户
  await addNewUsersFromLti(existingColleagueUsers, enrollments, creator)
  // 同步课堂用户关系
  syncLtiEnrollments(existingRelations, enrollments, classroomId, userIdMap, creator)
}
```

## 关键概念

1. **双版本 LTI 支持**：LTI 1.1 使用 OAuth 1.0 签名验证，LTI 1.3 使用 OIDC + JWT，两者通过不同路由入口分别处理但共享用户创建逻辑
2. **一次性 Code 交换**：LTI 启动在 iframe 中发生，通过 Redis 缓存的短生命周期 code 安全地将用户信息从服务端传递到前端，避免在 URL 中暴露敏感数据
3. **自动角色映射**：LMS 的 `ext_roles` 字段中包含 "instructor" 映射为 teacher，其余映射为 student，实现用户角色的自动同步
4. **深度链接 (Deep Linking)**：`content_item_return_url` 的存在触发内容选择器模式，允许教师在 LMS 中选择 Colleague AI 的特定课程计划嵌入为作业
5. **密钥加密存储**：LTI consumer secret 使用 `encryptionHelper` 加密后存储在 Elasticsearch 中，运行时通过 `decrypt()` 解密使用

## 踩坑与经验

- **iframe 安全策略**：LMS 通过 iframe 嵌入 Colleague AI，需要正确设置 `Referrer-Policy: strict-origin` 和 CORS 策略，否则 Canvas 等平台会拒绝加载
- **Canvas vs Schoology 差异**：Canvas 通过 `custom_canvas_api_domain` 标识自身，Schoology 通过 `ext_lms` 字段，需要在代码中显式处理两种检测逻辑
- **成绩回传仅限学生**：教师账号发起成绩回传会因缺少 `lis_result_sourcedid` 而失败，需在前端和后端同时做角色检查并提供清晰的错误提示
- **LTI 1.3 JWKS 端点**：必须在 `/.well-known/jwks.json` 暴露公钥，且该路径不能有认证保护，LMS 会定期轮询此端点验证令牌签名

## 延伸学习

- [LTI 1.3 Core Specification](https://www.imsglobal.org/spec/lti/v1p3/)
- [LTI Advantage - Names and Roles](https://www.imsglobal.org/spec/lti-nrps/v2p0)
- [LTI Advantage - Assignment and Grade Services](https://www.imsglobal.org/spec/lti-ags/v2p0)
- [Canvas LTI 集成文档](https://canvas.instructure.com/doc/api/file.lti_dev_key_config.html)

## 关联技术

- [认证架构](authentication.md) - LTI 认证在整体认证体系中的位置
- [Express 后端](../backend/express.md) - LTI 路由的宿主框架
- [GraphQL](../backend/graphql.md) - ltiSignIn mutation 和课堂数据查询
