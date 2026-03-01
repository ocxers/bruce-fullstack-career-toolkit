# LTI Educational Platform Integration

## Overview

Colleague AI achieves deep integration with mainstream LMS (Learning Management System) platforms such as Canvas, Schoology, and Blackboard through the LTI (Learning Tools Interoperability) standard. The system supports both LTI 1.1 (OAuth signature verification) and LTI 1.3 (OIDC + JWT), providing teacher-side content embedding, assignment distribution, grade passback, and automatic user synchronization. This enables Colleague AI to seamlessly integrate into schools' existing teaching workflows.

## Architecture Design

```mermaid
sequenceDiagram
    participant LMS as LMS Platform<br/>(Canvas/Schoology)
    participant BE as Colleague Backend
    participant Cache as Redis Cache
    participant FE as Colleague Frontend
    participant ES as Elasticsearch

    Note over LMS,FE: LTI 1.1 Launch Flow
    LMS->>BE: POST /lti/v1.1/launch<br/>(OAuth signature + user info)
    BE->>BE: ims-lti verifies OAuth signature
    BE->>BE: Extract LtiUser info
    BE->>Cache: setEx("lti-user", oneTimeCode, 100s)
    BE->>FE: 302 Redirect /lti/launch?code=xxx
    FE->>BE: GraphQL ltiSignIn(code)
    BE->>Cache: getAndInvalidate("lti-user", code)
    BE->>ES: Find or create user
    BE-->>FE: AuthResponse {token, user}
```

```mermaid
sequenceDiagram
    participant LMS as LMS Platform
    participant BE as Colleague Backend
    participant Cache as Redis Cache
    participant FE as Colleague Frontend

    Note over LMS,FE: LTI 1.3 OIDC Launch Flow
    LMS->>BE: POST /lti/oidc-initiate<br/>(login_hint, lti_message_hint)
    BE->>LMS: 302 Redirect auth_endpoint<br/>(response_type=id_token)
    LMS->>BE: POST /lti/launch (id_token)
    BE->>BE: parseLtiToken(id_token)
    BE->>Cache: setEx("lti-user", code, 60s)
    BE->>Cache: setEx("lti-course", code, 60s)
    BE->>FE: 302 Redirect /lti/launch?code=xxx
    FE->>BE: syncLaunchContext(code)
    BE->>BE: Sync Classroom + users
    BE-->>FE: classroomId
```

```mermaid
sequenceDiagram
    participant Student as Student
    participant FE as Frontend
    participant BE as Backend
    participant LMS as LMS Platform

    Note over Student,LMS: Grade Passback Flow
    Student->>FE: Complete interactive assignment
    FE->>BE: POST /lti/v1.1/assignment/grade
    BE->>BE: OAuth 1.0 signing (HMAC-SHA1)
    BE->>LMS: POST outcomeServiceUrl (XML)
    LMS-->>BE: Grade receipt confirmation
    BE-->>FE: Grade submitted
```

## Technology Components

| Technology | Role | Version |
|------------|------|---------|
| ims-lti | LTI 1.1 OAuth signature verification | ^3.0.2 |
| jwks-rsa | LTI 1.3 JWT public key retrieval | ^3.2.0 |
| jsonwebtoken | LTI 1.3 id_token parsing | ^9.0.2 |
| oauth | OAuth 1.0 grade passback signing | ^0.10.2 |
| Redis | One-time code caching | ^4.6.15 |
| Express 5 | LTI route handling | ^5.1.0 |

## Implementation Details

### Detail 1: LTI Route Structure

The system registers LTI routes as public routes (no authentication required) since LTI launch requests originate from the LMS platform's iframe.

```typescript
// colleague-be/src/routes/index.ts
const publicRoutes = Router()
publicRoutes.use('/lti', ltiApi)  // LTI routes require no JWT authentication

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

### Detail 2: LTI 1.1 OAuth Signature Verification with Smart Platform Detection

```typescript
// colleague-be/src/controllers/lti/LtiController.ts
async function verifyOauthSignature(req: Request): Promise<boolean> {
  const ltiConfig = await getLti11Config(req)
  const provider = new lti.Provider(
    req.body.oauth_consumer_key,
    decrypt(ltiConfig.secret)  // Secret stored encrypted in Elasticsearch
  )
  return provider.valid_request(req, (err, isValid) => {
    return !err && isValid
  })
}

// Smart LMS platform type detection
public handleLti11Launch = async (req: Request, res: Response) => {
  // Canvas feature detection
  if (req.body.custom_canvas_api_domain || req.body.custom_canvas_course_id) {
    req.body.ext_lms = 'canvas'
  } else if (!req.body.ext_lms) {
    req.body.ext_lms = 'schoology'  // Default to Schoology
  }
  // Determine launch type based on return URL
  const selectReturnUrl = req.body.content_item_return_url
  if (selectReturnUrl) {
    // Content selector mode (deep linking)
  } else {
    // Home launch mode
  }
}
```

### Detail 3: One-Time Code Secure Exchange

LTI login uses a one-time code pattern: the backend generates a UUID code stored in Redis (60-100 second TTL), and the frontend exchanges user information via the code, which is immediately invalidated.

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

### Detail 4: LTI 1.1 Grade Passback (Outcomes Service)

Grade passback is sent to the LMS's outcomeServiceUrl via an OAuth 1.0 HMAC-SHA1 signed XML request.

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

### Detail 5: LTI 1.3 Course Synchronization

After an LTI 1.3 launch, the system automatically synchronizes the course roster, creating/updating Classroom and user relationships.

```typescript
// colleague-be/src/controllers/lti/LtiController.ts
public async syncLaunchContext(code: string): Promise<string> {
  const ltiCourse = JSON.parse(await cacheService.getAndInvalidate('lti-course', code))
  // Find or create Classroom
  let classroom = await ESHelpers.get(ClassroomModel.indexName,
    { query: { term: { sourcedId: ltiCourse.id } } })
  // Fetch LMS course roster
  const enrollments = await LtiService.fetchCourseRoster(ltiCourse.namesrolesUrl)
  // Create missing users
  await addNewUsersFromLti(existingColleagueUsers, enrollments, creator)
  // Sync classroom user relationships
  syncLtiEnrollments(existingRelations, enrollments, classroomId, userIdMap, creator)
}
```

## Key Concepts

1. **Dual-Version LTI Support**: LTI 1.1 uses OAuth 1.0 signature verification while LTI 1.3 uses OIDC + JWT; the two versions are handled through separate route entry points but share user creation logic
2. **One-Time Code Exchange**: LTI launches occur within an iframe; a short-lived code cached in Redis securely transfers user information from the server to the frontend, avoiding exposure of sensitive data in URLs
3. **Automatic Role Mapping**: The `ext_roles` field from the LMS is mapped so that values containing "instructor" are assigned the teacher role, while all others are assigned the student role, enabling automatic user role synchronization
4. **Deep Linking**: The presence of `content_item_return_url` triggers content selector mode, allowing teachers to select specific Colleague AI lesson plans within the LMS for embedding as assignments
5. **Encrypted Secret Storage**: LTI consumer secrets are stored encrypted in Elasticsearch using `encryptionHelper`, and decrypted at runtime via `decrypt()`

## Pitfalls & Lessons Learned

- **iframe Security Policies**: The LMS embeds Colleague AI via iframe, requiring proper `Referrer-Policy: strict-origin` and CORS policy configuration; otherwise platforms like Canvas will refuse to load the content
- **Canvas vs Schoology Differences**: Canvas identifies itself via `custom_canvas_api_domain`, while Schoology uses the `ext_lms` field; both detection patterns must be explicitly handled in code
- **Grade Passback Limited to Students**: Grade passback initiated by teacher accounts fails due to the missing `lis_result_sourcedid`; role checking must be implemented on both frontend and backend with clear error messages
- **LTI 1.3 JWKS Endpoint**: The public key must be exposed at `/.well-known/jwks.json`, and this path must not be behind authentication; the LMS periodically polls this endpoint to verify token signatures

## Further Learning

- [LTI 1.3 Core Specification](https://www.imsglobal.org/spec/lti/v1p3/)
- [LTI Advantage - Names and Roles](https://www.imsglobal.org/spec/lti-nrps/v2p0)
- [LTI Advantage - Assignment and Grade Services](https://www.imsglobal.org/spec/lti-ags/v2p0)
- [Canvas LTI Integration Documentation](https://canvas.instructure.com/doc/api/file.lti_dev_key_config.html)

## Related Technologies

- [Authentication Architecture](authentication.md) - LTI authentication's position within the overall authentication system
- [Express Backend](../backend/express.md) - Host framework for LTI routes
- [GraphQL](../backend/graphql.md) - ltiSignIn mutation and classroom data queries
