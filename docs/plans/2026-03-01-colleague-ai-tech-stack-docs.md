# Colleague AI Tech Stack Documentation — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Generate 70 bilingual (CN/EN) tech stack deep-dive documents for the Colleague AI educational platform, based on actual codebase review.

**Architecture:** Documentation generation in 4 phases — CN README first, then CN tech docs by category, then EN translation. Each doc follows the template in `tech-stack/rules.md` with real code snippets from `colleague-core`.

**Tech Stack:** Markdown, Mermaid diagrams, source code from `/Users/chi/360/elance/Kevin/colleague/colleague-core`

**Output Location:** `tech-stack/colleague-ai/{cn,en}/`

**Template Reference:** `tech-stack/rules.md` (lines 90-158 for per-tech template, lines 66-86 for README template)

---

## Key Reference Paths

```
SOURCE CODEBASE:
/Users/chi/360/elance/Kevin/colleague/colleague-core/
├── package.json                    # Monorepo root, Yarn workspaces
├── colleague-be/package.json       # Backend dependencies & versions
├── colleague-fe/package.json       # Frontend dependencies & versions
├── colleague-pptist/package.json   # Vue editor dependencies
├── colleague-connect/package.json  # Integration service deps
├── colleague-processes/package.json # Batch processor deps
├── colleague-agent/package.json    # Agent SDK deps
├── colleague-chat-extension/package.json # Extension deps
├── colleague-be/src/              # Backend source
│   ├── app.ts                     # Express app entry
│   ├── graphql/{resolvers,typeDefs}/ # GraphQL layer
│   ├── models/                    # 50+ Elasticsearch models
│   ├── routes/                    # REST routes
│   ├── controllers/               # Request handlers
│   ├── services/                  # Business logic
│   ├── middleware/                 # Express middleware
│   ├── redis/                     # Redis config
│   ├── socket/                    # Socket.IO setup
│   ├── prompts/                   # AI prompts
│   └── tools/                     # AI tool implementations
├── colleague-fe/src/              # Frontend source
│   ├── App.tsx                    # React app entry
│   ├── pages/                     # 40+ page components
│   ├── components/                # Reusable components
│   ├── state/                     # Redux/Zustand stores
│   ├── contexts/                  # React contexts
│   └── hooks/                     # Custom hooks
├── colleague-pptist/src/          # Vue editor source
│   ├── views/                     # Editor/Screen/Mobile views
│   ├── store/                     # Pinia stores
│   └── components/                # Vue components
└── colleague-agent/src/           # Agent source
    ├── index.ts                   # Agent entry
    ├── tasks/                     # Task implementations
    └── systemPrompts/             # Agent prompts

OUTPUT LOCATION:
/Users/chi/360/MyWork/bruce-fullstack-career-toolkit/tech-stack/colleague-ai/
├── cn/                            # Chinese docs (Phase 1-3)
└── en/                            # English docs (Phase 4)
```

## Per-Document Template (from rules.md)

Every tech doc MUST include these sections:

```markdown
# [技术名称]

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | [链接] |
| 官方文档 | [链接] |
| GitHub | [链接] |
| 项目中的版本 | x.x.x |
| 所属层级 | 前端 / 后端 / DevOps / ... |
| 许可证 | MIT / Apache 2.0 / ... |

## 是什么？
一句话定义 + 2~3 个核心特点。

## 为什么选它？
- 选型理由 + 备选方案对比表

## 在项目中怎么用的？
### 使用场景 1：[场景名]
### 使用场景 2：[场景名]

## 关键概念（3~5 个）

## 踩坑与经验

## 延伸学习

## 关联技术
```

**Quality rules:**
- Version numbers: extract from `package.json` files, NOT guessed
- Code snippets: extract from actual source files, NOT invented
- Official links: must be real and valid URLs
- Selection rationale: mark with `[推断]` if inferred (not from code)
- Length: 100-200 lines per doc, core tech may exceed
- Cross-links: use relative paths like `../backend/graphql.md`

---

## Phase 1: CN README + Backend (8 docs)

### Task 1: Create directory structure

**Step 1: Create all CN subdirectories**

```bash
mkdir -p tech-stack/colleague-ai/cn/{frontend,backend,ai-integration,devops,testing,architecture}
```

**Step 2: Create all EN subdirectories**

```bash
mkdir -p tech-stack/colleague-ai/en/{frontend,backend,ai-integration,devops,testing,architecture}
```

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/
git commit -m "chore: scaffold colleague-ai tech stack doc directories"
```

---

### Task 2: CN README.md — Tech panorama and index

**Files:**
- Create: `tech-stack/colleague-ai/cn/README.md`

**Step 1: Read key package.json files for version numbers**

Read these files to extract accurate version numbers for the index table:
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/package.json`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/package.json`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/package.json`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-pptist/package.json`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-agent/package.json`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-connect/package.json`

**Step 2: Write cn/README.md**

Must include:
1. **项目简介**: Colleague AI educational platform — monorepo with 6 modules
2. **架构概览**: Mermaid diagram showing all modules, their tech, and how they connect
3. **技术索引**: Complete table of ALL 34 technologies with version, domain, one-liner, link
4. **技术关系图**: Mermaid diagram showing tech dependencies

The Mermaid architecture diagram should show:
```
Client (React/MUI) → API (Express/Apollo/GraphQL) → Data (Elasticsearch/Redis)
                                   ↕
                          AI Services (Claude/OpenAI/Gemini/Bedrock)
                                   ↕
                          Workers (BullMQ/Agent SDK)
                                   ↕
                          Integrations (LTI/OAuth/OneRoster)

Separate: Vue PPTist editor ↔ Backend via GraphQL
```

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/README.md
git commit -m "docs(cn): add colleague-ai tech stack README with architecture diagram"
```

---

### Task 3: CN backend/express.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/express.md`

**Step 1: Read source files for real code snippets**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/app.ts` — Express app setup, middleware chain
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/index.ts` — Route registration
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/middleware/` — Auth, CORS, etc.
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/package.json` — Version: `express ^5.1.0`

**Step 2: Write the document**

Key content areas:
- Express 5 (not 4!) — document the breaking changes and new features
- Middleware chain: CORS, auth, file upload (multer), error handling
- Route organization: 20+ route groups under `src/routes/`
- Integration with Apollo Server via `@as-integrations/express5`
- Comparison table: Express 5 vs Fastify vs Koa

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/express.md
git commit -m "docs(cn): add Express 5 tech deep-dive"
```

---

### Task 4: CN backend/graphql.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/graphql.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/app.ts` — Apollo Server initialization
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/graphql/resolvers/` — List all resolver files
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/graphql/typeDefs/` — Schema definitions
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/directives/` — Custom directives
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/ApolloClient.ts` — Client setup
- Version: `@apollo/server ^4.12.2`, `graphql ^16.12.0`, `graphql-ws ^6.0.6`

**Step 2: Write the document**

Key content areas:
- Apollo Server 4 + GraphQL 16 full stack
- 45+ resolvers — categorize by domain (AI, Classroom, Lesson, etc.)
- WebSocket subscriptions via `graphql-ws`
- Custom directives (auth, rate limiting, etc.)
- DataLoader for N+1 query prevention
- Frontend: `@apollo/client` with cache policies
- Comparison: GraphQL vs REST (and why both are used — GraphQL for queries, REST for file upload)

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/graphql.md
git commit -m "docs(cn): add Apollo GraphQL tech deep-dive"
```

---

### Task 5: CN backend/elasticsearch.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/elasticsearch.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/models/` — 50+ model files, each maps to an ES index
- Pick 2-3 representative models (e.g., `LessonPlanModel.ts`, `ConversationMetaModel.ts`, `ClassroomModel.ts`)
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/initIndices.ts` — Index initialization
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/config/` — ES connection config
- Version: `@elastic/elasticsearch 8.4.0`

**Step 2: Write the document**

Key content areas:
- Elasticsearch as PRIMARY data store (not just search!) — this is an unusual architecture choice
- 50+ indices for different entities
- Model pattern: how each model maps to an ES index with mappings
- Search capabilities: full-text search, aggregations, analytics
- Comparison: ES vs PostgreSQL vs MongoDB as primary store
- Pitfalls: eventual consistency, no transactions, mapping conflicts

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/elasticsearch.md
git commit -m "docs(cn): add Elasticsearch tech deep-dive"
```

---

### Task 6: CN backend/redis.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/redis.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/redis/` — Redis configuration
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/services/CacheService.ts` — Caching layer
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/socket/` — Socket.IO Redis adapter
- Version: `redis ^4.6.15`, `@socket.io/redis-adapter ^8.3.0`

**Step 2: Write the document**

Key content areas:
- Three roles: cache, pub/sub for Socket.IO scaling, BullMQ job storage
- CacheService pattern
- Redis adapter for Socket.IO horizontal scaling
- Pub/Sub for cross-service events
- Comparison: Redis vs Memcached

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/redis.md
git commit -m "docs(cn): add Redis tech deep-dive"
```

---

### Task 7: CN backend/bullmq.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/bullmq.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/services/AgentJobQueueService.ts` — Job queue service
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-processes/src/` — Worker processes
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-processes/package.json` — Version
- Version: `bullmq ^5.56.9` (BE), `^5.52.1` (connect), `^5.62.0` (agent)

**Step 2: Write the document**

Key content areas:
- Job queue for background AI tasks, batch processing, roster sync
- Worker pattern: separate `colleague-processes` service
- Agent job queue for Claude Agent SDK tasks
- Job types: AI generation, student insights, data sync
- Retry strategies, concurrency control
- Comparison: BullMQ vs Bull vs Agenda vs Bee-Queue

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/bullmq.md
git commit -m "docs(cn): add BullMQ tech deep-dive"
```

---

### Task 8: CN backend/socket-io.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/socket-io.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/socket/` — Socket.IO server setup
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/` — Search for socket.io-client usage
- Version: `socket.io 4.8.1` (BE), `socket.io-client ^4.7.2` (FE)

**Step 2: Write the document**

Key content areas:
- Real-time features: AI streaming responses, collaborative editing, notifications
- Redis adapter for horizontal scaling
- Room-based architecture (per-classroom, per-conversation)
- Client reconnection strategies
- Comparison: Socket.IO vs native WebSocket vs SSE

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/socket-io.md
git commit -m "docs(cn): add Socket.IO tech deep-dive"
```

---

### Task 9: CN backend/stripe.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/backend/stripe.md`

**Step 1: Read source files**

- Search for `stripe` usage in `colleague-be/src/` — controllers, routes, services
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/package.json` — Version: `stripe ^14.17.0`
- Look for webhook handlers, subscription logic, credit system

**Step 2: Write the document**

Key content areas:
- Payment integration for educational SaaS
- Credit system (FREE_TIER_CREDIT_MONTHLY_LIMIT, PLUS_TIER, etc.)
- Subscription management
- Webhook handling for payment events
- Trial period logic (TRIAL_PERIOD_DAYS)
- Comparison: Stripe vs Paddle vs LemonSqueezy

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/backend/stripe.md
git commit -m "docs(cn): add Stripe tech deep-dive"
```

---

## Phase 2: CN AI Integration + Frontend (13 docs)

### Task 10: CN ai-integration/anthropic-claude.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/ai-integration/anthropic-claude.md`

**Step 1: Read source files**

- Search for `@anthropic-ai/sdk` usage in `colleague-be/src/`
- Look at `colleague-be/src/prompts/` — system prompts
- Look at `colleague-be/src/tools/` — tool implementations for function calling
- Version: `@anthropic-ai/sdk 0.56.0` (BE), `^0.71.2` (processes)

**Step 2: Write the document**

Key content areas:
- Primary AI provider for content generation, grading, chat
- System prompts architecture
- Tool use / function calling (16 tools)
- Streaming responses
- Token management and credit tracking
- Model selection (Claude Sonnet, Opus, Haiku)

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/ai-integration/anthropic-claude.md
git commit -m "docs(cn): add Anthropic Claude SDK tech deep-dive"
```

---

### Task 11: CN ai-integration/openai.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/ai-integration/openai.md`

**Step 1: Read source files**

- Search for `openai` usage in `colleague-be/src/`
- Version: `openai ^4.77.0` (BE), `^6.14.0` (processes)

**Step 2: Write the document**

Key content areas:
- Secondary AI provider — GPT-4, GPT-3.5
- Embeddings generation
- Image generation (DALL-E)
- Comparison with Claude: when each is used
- Fallback strategy between providers

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/ai-integration/openai.md
git commit -m "docs(cn): add OpenAI SDK tech deep-dive"
```

---

### Task 12: CN ai-integration/google-gemini.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/ai-integration/google-gemini.md`

**Step 1: Read source files**

- Search for `@google/genai` or `gemini` in `colleague-be/src/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/gemini/`
- Version: `@google/genai ^1.30.0`

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/ai-integration/google-gemini.md
git commit -m "docs(cn): add Google Gemini tech deep-dive"
```

---

### Task 13: CN ai-integration/aws-bedrock.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/ai-integration/aws-bedrock.md`

**Step 1: Read source files**

- Search for `@aws-sdk/client-bedrock` in `colleague-be/src/`
- Look for model invocation patterns

**Step 2: Write the document**

Key content areas:
- Multi-model gateway for enterprise customers
- Model access: Claude via Bedrock, Llama, etc.
- AWS credential management
- Comparison: direct API vs Bedrock (latency, cost, compliance)

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/ai-integration/aws-bedrock.md
git commit -m "docs(cn): add AWS Bedrock tech deep-dive"
```

---

### Task 14: CN ai-integration/claude-agent-sdk.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/ai-integration/claude-agent-sdk.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-agent/src/index.ts`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-agent/src/tasks/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-agent/src/systemPrompts/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-agent/package.json`
- Version: `@anthropic-ai/claude-agent-sdk ^0.2.15`

**Step 2: Write the document**

Key content areas:
- Autonomous agent for complex educational tasks
- Task system: lesson plan generation, document analysis
- System prompts architecture
- Tool integration: Playwright, Puppeteer for web scraping
- File generation: DOCX, PPTX output
- Job queue integration with BullMQ

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/ai-integration/claude-agent-sdk.md
git commit -m "docs(cn): add Claude Agent SDK tech deep-dive"
```

---

### Task 15: CN frontend/react.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/react.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/App.tsx`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/ColleagueRouter.tsx`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/ColleagueProvider.tsx`
- Pick 2-3 representative page components from `src/pages/`
- Version: `react ^18.3.1`

**Step 2: Write the document**

Key content areas:
- React 18 with TypeScript — functional components, hooks
- 40+ page components organized by feature domain
- Provider pattern (ColleagueProvider wraps app)
- Router setup with React Router 6
- Custom hooks architecture
- Comparison: React vs Vue (and why both are used — React for main app, Vue for pptist)

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/react.md
git commit -m "docs(cn): add React 18 tech deep-dive"
```

---

### Task 16: CN frontend/vite.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/vite.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/vite.config.ts` (or similar)
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-pptist/vite.config.ts`
- Version: Vite `7.3.1` (FE), `5.3.5` (pptist)

**Step 2: Write the document**

Key content areas:
- Two Vite configs: FE (7.3.1) and pptist (5.3.5)
- Plugin configuration
- Build optimization, chunking strategy
- Dev server with HMR
- Comparison: Vite vs Webpack vs Turbopack

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/vite.md
git commit -m "docs(cn): add Vite tech deep-dive"
```

---

### Task 17: CN frontend/material-ui.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/material-ui.md`

**Step 1: Read source files**

- Search for `@mui/material` usage patterns in `colleague-fe/src/`
- Look for theme configuration
- Version: `@mui/material ^6.4.12`

**Step 2: Write the document**

Key content areas:
- MUI 6 with Emotion styling engine
- Theme customization for educational UI
- Component usage patterns (DataGrid, Dialog, etc.)
- Integration with Tailwind CSS
- Comparison: MUI vs Ant Design vs Chakra UI

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/material-ui.md
git commit -m "docs(cn): add Material-UI tech deep-dive"
```

---

### Task 18: CN frontend/state-management.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/state-management.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/state/` — Redux stores
- Search for `zustand` usage in `colleague-fe/src/`
- Version: `@reduxjs/toolkit ^1.9.5`, `zustand ^5.0.8`

**Step 2: Write the document**

Key content areas:
- Dual state management: Redux Toolkit (global) + Zustand (local/component)
- Redux slices: assistant, chat, app, etc.
- Zustand for lightweight stores
- When to use which
- Comparison: Redux vs Zustand vs MobX vs Recoil

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/state-management.md
git commit -m "docs(cn): add state management tech deep-dive"
```

---

### Task 19: CN frontend/vue.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/vue.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-pptist/src/views/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-pptist/src/store/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-pptist/src/components/`
- Version: `vue 3.4.34`, `pinia 2.1.7`, `vue-router 4.4.5`

**Step 2: Write the document**

Key content areas:
- Vue 3 Composition API for slides editor
- Pinia state management
- Micro-frontend integration via Qiankun
- ProseMirror for rich text within slides
- PPTXGenJS for export
- Why Vue for this module (vs React for main app)

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/vue.md
git commit -m "docs(cn): add Vue 3 tech deep-dive"
```

---

### Task 20: CN frontend/plate-editor.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/plate-editor.md`

**Step 1: Read source files**

- Search for `@udecode/plate` in `colleague-fe/src/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-fe/src/editor/` or `newEditor/`
- Count the number of Plate plugins used (23 packages noted)

**Step 2: Write the document**

Key content areas:
- Plate (built on Slate) — modular rich text editor
- 23+ plugins used (list the key ones)
- Lesson plan content editing
- Custom plugins for educational content
- Comparison: Plate vs TipTap vs ProseMirror vs Quill

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/plate-editor.md
git commit -m "docs(cn): add Plate Editor tech deep-dive"
```

---

### Task 21: CN frontend/styling.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/styling.md`

**Step 1: Read source files**

- Search for Tailwind config: `tailwind.config.js` or `tailwind.config.ts` in `colleague-fe/`
- Search for Emotion usage (`@emotion/react`, `@emotion/styled`) in `colleague-fe/`
- PostCSS config
- Version: `tailwindcss ^3.3.3`, `@emotion/react ^11.14.0`

**Step 2: Write the document**

Key content areas:
- Dual styling: Tailwind CSS (utility) + Emotion (CSS-in-JS)
- When to use which approach
- MUI theme integration with both
- Class Variance Authority for component variants
- Comparison: Tailwind vs styled-components vs CSS Modules

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/styling.md
git commit -m "docs(cn): add styling tech deep-dive"
```

---

### Task 22: CN frontend/framer-motion.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/frontend/framer-motion.md`

**Step 1: Read source files**

- Search for `framer-motion` usage in `colleague-fe/src/`
- Version: `framer-motion ^11.11.9`

**Step 2: Write the document**

Key content areas:
- Animation for educational UI interactions
- Page transitions
- Gesture handling
- Layout animations
- Comparison: Framer Motion vs react-spring vs CSS animations

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/frontend/framer-motion.md
git commit -m "docs(cn): add Framer Motion tech deep-dive"
```

---

## Phase 3: CN DevOps + Testing + Architecture (14 docs)

### Task 23: CN devops/docker.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/devops/docker.md`

**Step 1: Read source files**

- Find all Dockerfiles: `colleague-be/Dockerfile`, `colleague-fe/Dockerfile`, etc.
- `docker-compose.yml` at root (if exists)
- Look for multi-stage builds, base images

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/devops/docker.md
git commit -m "docs(cn): add Docker tech deep-dive"
```

---

### Task 24: CN devops/kubernetes.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/devops/kubernetes.md`

**Step 1: Read source files**

- Search for K8s manifests, Helm charts in the repo
- Look for deployment, service, ingress configs

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/devops/kubernetes.md
git commit -m "docs(cn): add Kubernetes tech deep-dive"
```

---

### Task 25: CN devops/jenkins.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/devops/jenkins.md`

**Step 1: Read source files**

- Search for `Jenkinsfile`, pipeline configs
- Look for Kaniko references for container building

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/devops/jenkins.md
git commit -m "docs(cn): add Jenkins CI/CD tech deep-dive"
```

---

### Task 26: CN devops/nginx.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/devops/nginx.md`

**Step 1: Read source files**

- Search for nginx configs in the repo
- Look for reverse proxy, SSL termination config

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/devops/nginx.md
git commit -m "docs(cn): add Nginx tech deep-dive"
```

---

### Task 27: CN devops/aws-services.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/devops/aws-services.md`

**Step 1: Read source files**

- Search for `@aws-sdk` usage in BE and Agent
- Look at S3 upload, SES email, Secrets Manager usage
- Versions from package.json files

**Step 2: Write the document**

Key content areas:
- S3: file storage for uploads, generated content
- SES: transactional email
- Secrets Manager: credential management
- Bedrock: covered separately in ai-integration
- Comparison: AWS vs GCP vs Azure

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/devops/aws-services.md
git commit -m "docs(cn): add AWS Services tech deep-dive"
```

---

### Task 28: CN testing/vitest.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/testing/vitest.md`

**Step 1: Read source files**

- Search for vitest config in `colleague-fe/`
- Look for test files in `colleague-fe/src/`
- Version from `colleague-fe/package.json`

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/testing/vitest.md
git commit -m "docs(cn): add Vitest tech deep-dive"
```

---

### Task 29: CN testing/playwright.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/testing/playwright.md`

**Step 1: Read source files**

- Search for playwright config in the repo
- Look at `colleague-agent/` for Playwright usage (browser automation)
- Version from package.json

**Step 2: Write the document**

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/testing/playwright.md
git commit -m "docs(cn): add Playwright tech deep-dive"
```

---

### Task 30: CN architecture/authentication.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/authentication.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/sso/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/middleware/` — auth middleware
- Search for JWT, OAuth, LTI, MSAL usage
- Look at `jsonwebtoken`, `jwks-rsa`, `@azure/msal-node`, `ims-lti`

**Step 2: Write the document**

Key content areas:
- Multi-mode auth: JWT, OAuth (Google/Microsoft/Clever/ClassLink), LTI 1.3
- SSO flow diagrams (Mermaid)
- LTI integration for Canvas, Schoology, Blackboard
- RBAC and permissions
- Session management

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/authentication.md
git commit -m "docs(cn): add authentication architecture deep-dive"
```

---

### Task 31: CN architecture/monorepo-architecture.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/monorepo-architecture.md`

**Step 1: Read source files**

- Root `package.json` — workspace config, scripts
- `.yarnrc.yml` — Yarn 4 config
- Each module's `package.json` — dependency relationships

**Step 2: Write the document**

Key content areas:
- Yarn 4 workspaces with 6+ modules
- Module responsibilities and boundaries
- Shared dependencies management
- Build orchestration (concurrently)
- Comparison: Yarn Workspaces vs Nx vs Turborepo vs Lerna

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/monorepo-architecture.md
git commit -m "docs(cn): add monorepo architecture deep-dive"
```

---

### Task 32: CN architecture/lti-integration.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/lti-integration.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/lti/`
- Search for `ims-lti` usage
- Look for grade passback, deep linking, assignment sync

**Step 2: Write the document**

Key content areas:
- LTI 1.3 standard for education platforms
- Canvas, Schoology, Blackboard integration
- Grade passback flow
- Deep linking for content embedding
- Assignment sync

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/lti-integration.md
git commit -m "docs(cn): add LTI integration architecture deep-dive"
```

---

### Task 33: CN architecture/file-processing.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/file-processing.md`

**Step 1: Read source files**

- Search for `officeparser`, `pptxgenjs`, `sharp`, `multer` in BE
- Look at upload routes, file processing services
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/upload/`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/routes/fileUpload/`

**Step 2: Write the document**

Key content areas:
- Upload pipeline: Multer → S3 → Processing
- PPTX/DOCX parsing (officeparser) and generation (pptxgenjs, docx)
- Image processing with Sharp
- PDF rendering with pdf.js (FE)
- File type detection and validation

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/file-processing.md
git commit -m "docs(cn): add file processing architecture deep-dive"
```

---

### Task 34: CN architecture/real-time.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/real-time.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/socket/`
- Redis pub/sub config
- GraphQL subscriptions setup
- Socket.IO rooms and events

**Step 2: Write the document**

Key content areas:
- Three real-time channels: Socket.IO, GraphQL subscriptions, SSE
- Redis pub/sub for cross-instance messaging
- Room-based architecture
- AI streaming responses
- Scaling with Redis adapter

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/real-time.md
git commit -m "docs(cn): add real-time architecture deep-dive"
```

---

### Task 35: CN architecture/ai-provider-orchestration.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/ai-provider-orchestration.md`

**Step 1: Read source files**

- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/models/AIProviderModel.ts`
- `/Users/chi/360/elance/Kevin/colleague/colleague-core/colleague-be/src/models/AIParametersOptionsModel.ts`
- Search for provider selection logic in routes/ai/
- Look at credit system integration

**Step 2: Write the document**

Key content areas:
- Multi-provider strategy: Claude, OpenAI, Gemini, Bedrock
- Provider selection logic
- Credit-based usage tracking
- Fallback and retry patterns
- Per-organization provider configuration
- Cost optimization strategies

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/ai-provider-orchestration.md
git commit -m "docs(cn): add AI provider orchestration architecture deep-dive"
```

---

### Task 36: CN architecture/data-flow.md

**Files:**
- Create: `tech-stack/colleague-ai/cn/architecture/data-flow.md`

**Step 1: Read source files**

- Trace a complete request flow: FE → GraphQL → Resolver → Service → Model → ES
- Trace an AI generation flow: FE → REST → Controller → AI SDK → Stream → FE
- Trace a background job flow: API → BullMQ → Worker → Result

**Step 2: Write the document**

Key content areas:
- End-to-end data flows with Mermaid sequence diagrams
- GraphQL query/mutation flow
- AI content generation flow (with streaming)
- Background job processing flow
- File upload and processing flow
- Real-time notification flow

**Step 3: Commit**

```bash
git add tech-stack/colleague-ai/cn/architecture/data-flow.md
git commit -m "docs(cn): add data flow architecture deep-dive"
```

---

## Phase 4: EN Translation (35 docs)

### Task 37: EN README.md

**Files:**
- Create: `tech-stack/colleague-ai/en/README.md`

**Step 1: Translate cn/README.md to English**

- Read `tech-stack/colleague-ai/cn/README.md`
- Translate all Chinese text to English
- Keep code, tech names, Mermaid diagrams, and table structures intact
- Adjust link paths from `../` to stay within `en/` directory
- Adjust section headers to English equivalents:
  - 项目简介 → Project Overview
  - 架构概览 → Architecture Overview
  - 技术索引 → Technology Index
  - 技术关系图 → Technology Relationship Diagram

**Step 2: Commit**

```bash
git add tech-stack/colleague-ai/en/README.md
git commit -m "docs(en): add colleague-ai tech stack README"
```

---

### Task 38: EN Backend docs (7 files)

**Files:**
- Create: `tech-stack/colleague-ai/en/backend/express.md`
- Create: `tech-stack/colleague-ai/en/backend/graphql.md`
- Create: `tech-stack/colleague-ai/en/backend/elasticsearch.md`
- Create: `tech-stack/colleague-ai/en/backend/redis.md`
- Create: `tech-stack/colleague-ai/en/backend/bullmq.md`
- Create: `tech-stack/colleague-ai/en/backend/socket-io.md`
- Create: `tech-stack/colleague-ai/en/backend/stripe.md`

**Step 1: Translate each cn/backend/*.md to English**

For each file:
- Read the Chinese version
- Translate all Chinese text to English
- Keep code snippets, version numbers, links unchanged
- Translate section headers:
  - 基本信息 → Basic Information
  - 是什么？ → What Is It?
  - 为什么选它？ → Why Was It Chosen?
  - 在项目中怎么用的？ → How Is It Used in the Project?
  - 使用场景 → Use Case
  - 关键概念 → Key Concepts
  - 踩坑与经验 → Pitfalls & Lessons Learned
  - 延伸学习 → Further Learning
  - 关联技术 → Related Technologies
- Update cross-reference links to point to `en/` paths

**Step 2: Commit**

```bash
git add tech-stack/colleague-ai/en/backend/
git commit -m "docs(en): add backend tech deep-dives"
```

---

### Task 39: EN AI Integration docs (5 files)

**Files:**
- Create: `tech-stack/colleague-ai/en/ai-integration/anthropic-claude.md`
- Create: `tech-stack/colleague-ai/en/ai-integration/openai.md`
- Create: `tech-stack/colleague-ai/en/ai-integration/google-gemini.md`
- Create: `tech-stack/colleague-ai/en/ai-integration/aws-bedrock.md`
- Create: `tech-stack/colleague-ai/en/ai-integration/claude-agent-sdk.md`

**Step 1: Translate each cn/ai-integration/*.md to English**

Same translation process as Task 38.

**Step 2: Commit**

```bash
git add tech-stack/colleague-ai/en/ai-integration/
git commit -m "docs(en): add AI integration tech deep-dives"
```

---

### Task 40: EN Frontend docs (8 files)

**Files:**
- Create: `tech-stack/colleague-ai/en/frontend/react.md`
- Create: `tech-stack/colleague-ai/en/frontend/vite.md`
- Create: `tech-stack/colleague-ai/en/frontend/material-ui.md`
- Create: `tech-stack/colleague-ai/en/frontend/state-management.md`
- Create: `tech-stack/colleague-ai/en/frontend/vue.md`
- Create: `tech-stack/colleague-ai/en/frontend/plate-editor.md`
- Create: `tech-stack/colleague-ai/en/frontend/styling.md`
- Create: `tech-stack/colleague-ai/en/frontend/framer-motion.md`

**Step 1: Translate each cn/frontend/*.md to English**

Same translation process as Task 38.

**Step 2: Commit**

```bash
git add tech-stack/colleague-ai/en/frontend/
git commit -m "docs(en): add frontend tech deep-dives"
```

---

### Task 41: EN DevOps + Testing docs (7 files)

**Files:**
- Create: `tech-stack/colleague-ai/en/devops/docker.md`
- Create: `tech-stack/colleague-ai/en/devops/kubernetes.md`
- Create: `tech-stack/colleague-ai/en/devops/jenkins.md`
- Create: `tech-stack/colleague-ai/en/devops/nginx.md`
- Create: `tech-stack/colleague-ai/en/devops/aws-services.md`
- Create: `tech-stack/colleague-ai/en/testing/vitest.md`
- Create: `tech-stack/colleague-ai/en/testing/playwright.md`

**Step 1: Translate each cn/devops/*.md and cn/testing/*.md to English**

Same translation process as Task 38.

**Step 2: Commit**

```bash
git add tech-stack/colleague-ai/en/devops/ tech-stack/colleague-ai/en/testing/
git commit -m "docs(en): add devops and testing tech deep-dives"
```

---

### Task 42: EN Architecture docs (7 files)

**Files:**
- Create: `tech-stack/colleague-ai/en/architecture/authentication.md`
- Create: `tech-stack/colleague-ai/en/architecture/monorepo-architecture.md`
- Create: `tech-stack/colleague-ai/en/architecture/lti-integration.md`
- Create: `tech-stack/colleague-ai/en/architecture/file-processing.md`
- Create: `tech-stack/colleague-ai/en/architecture/real-time.md`
- Create: `tech-stack/colleague-ai/en/architecture/ai-provider-orchestration.md`
- Create: `tech-stack/colleague-ai/en/architecture/data-flow.md`

**Step 1: Translate each cn/architecture/*.md to English**

Same translation process as Task 38.

**Step 2: Commit**

```bash
git add tech-stack/colleague-ai/en/architecture/
git commit -m "docs(en): add architecture tech deep-dives"
```

---

## Phase 5: Final Verification

### Task 43: Quality checklist verification

**Step 1: Verify all files exist**

```bash
find tech-stack/colleague-ai/ -name "*.md" | sort | wc -l
# Expected: 70 files (35 cn + 35 en)
```

**Step 2: Verify each doc has all required sections**

For each `.md` file (excluding README), check it contains:
- `## 基本信息` (cn) or `## Basic Information` (en)
- `## 是什么？` (cn) or `## What Is It?` (en)
- `## 为什么选它？` (cn) or `## Why Was It Chosen?` (en)
- `## 在项目中怎么用的？` (cn) or `## How Is It Used` (en)
- `## 关键概念` (cn) or `## Key Concepts` (en)
- `## 踩坑与经验` (cn) or `## Pitfalls` (en)
- `## 延伸学习` (cn) or `## Further Learning` (en)
- `## 关联技术` (cn) or `## Related Technologies` (en)

**Step 3: Verify README has Mermaid diagram**

```bash
grep -l "mermaid" tech-stack/colleague-ai/cn/README.md tech-stack/colleague-ai/en/README.md
# Expected: both files
```

**Step 4: Verify cross-links are valid**

Check that all `[→ ...](.../*.md)` links point to files that exist.

**Step 5: Final commit**

```bash
git add tech-stack/colleague-ai/
git commit -m "docs: complete colleague-ai bilingual tech stack documentation (34 technologies, 70 files)"
```

---

## Summary

| Phase | Tasks | Docs | Description |
|-------|-------|------|-------------|
| 1 | 1-9 | 8 | Directory scaffold + CN README + CN Backend (7) |
| 2 | 10-22 | 13 | CN AI Integration (5) + CN Frontend (8) |
| 3 | 23-36 | 14 | CN DevOps (5) + CN Testing (2) + CN Architecture (7) |
| 4 | 37-42 | 35 | EN Translation of all docs |
| 5 | 43 | 0 | Quality verification |
| **Total** | **43** | **70** | **34 technologies × 2 languages + 2 READMEs** |

### Parallelization Notes

- **Within Phase 1:** Tasks 3-9 (backend docs) are independent and can run in parallel
- **Within Phase 2:** Tasks 10-14 (AI) and Tasks 15-22 (frontend) are independent groups
- **Within Phase 3:** Tasks 23-27 (devops), 28-29 (testing), 30-36 (architecture) are independent groups
- **Within Phase 4:** All translation tasks are independent and can run in parallel
- **Cross-phase:** Each phase depends on the previous (CN before EN, README before tech docs for cross-references)
