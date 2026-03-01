# Colleague AI Tech Stack Deep Dive

## Project Overview

Colleague AI is a comprehensive educational platform Monorepo designed for lesson plan management, AI-driven content generation, and classroom management scenarios. The project uses Node.js >= 22 + Yarn 4 Workspaces and consists of 7 core modules:

| Module | Purpose | Key Technologies |
|--------|---------|------------------|
| **colleague-be** | Express 5 + Apollo GraphQL backend | TypeScript, Elasticsearch, Redis, BullMQ |
| **colleague-fe** | React single-page application frontend | React 18, Vite 7, MUI 6, Redux Toolkit + Zustand |
| **colleague-pptist** | Vue slideshow editor (micro-frontend sub-app) | Vue 3.4, Pinia, ProseMirror, Qiankun |
| **colleague-connect** | OneRoster data synchronization service | Express 5, Elasticsearch, BullMQ |
| **colleague-processes** | Batch AI processing task scheduler | Anthropic SDK, OpenAI SDK, node-cron |
| **colleague-agent** | Claude Agent SDK autonomous agent | Claude Agent SDK, Playwright, BullMQ |
| **colleague-chat-extension** | Browser extension (Chrome Extension) | Preact, MUI 5, esbuild, Tailwind CSS |

## Architecture Overview

```mermaid
graph TB
    subgraph Client["Client Layer"]
        FE["React 18 + MUI 6<br/>Vite 7 SPA"]
        PPTIST["Vue 3 PPTist<br/>Slideshow Editor"]
        EXT["Browser Extension<br/>Preact + MUI"]
    end

    subgraph API["API Gateway Layer"]
        EXPRESS["Express 5"]
        APOLLO["Apollo Server 4<br/>GraphQL"]
        WS["Socket.IO 4.8<br/>Real-time Communication"]
    end

    subgraph Data["Data Storage Layer"]
        ES["Elasticsearch 8.4<br/>Primary Data Store"]
        REDIS["Redis 4.6<br/>Cache / Pub-Sub"]
    end

    subgraph AI["AI Service Layer"]
        CLAUDE["Anthropic Claude<br/>SDK 0.56+"]
        OPENAI["OpenAI SDK 4.77+"]
        GEMINI["Google GenAI 1.30"]
        BEDROCK["AWS Bedrock<br/>Runtime 3.958"]
    end

    subgraph Workers["Background Worker Layer"]
        BULL["BullMQ 5.56+<br/>Task Queue"]
        AGENT["Claude Agent SDK 0.2<br/>Autonomous Agent"]
        PROC["colleague-processes<br/>Batch Processing"]
        CRON["node-cron<br/>Scheduled Jobs"]
    end

    subgraph Integration["External Integration Layer"]
        LTI["LTI 1.1/1.3<br/>Canvas / Schoology / Blackboard"]
        OAUTH["OAuth 2.0<br/>Google / Microsoft / Clever"]
        ONEROSTER["OneRoster API<br/>Data Sync"]
        STRIPE_INT["Stripe<br/>Payment Integration"]
    end

    FE -->|GraphQL / WS| APOLLO
    PPTIST -->|GraphQL| APOLLO
    EXT -->|REST API| EXPRESS
    APOLLO --> EXPRESS
    WS --> REDIS
    EXPRESS --> ES
    EXPRESS --> REDIS
    EXPRESS --> AI
    BULL --> AI
    AGENT --> AI
    PROC --> AI
    BULL --> REDIS
    EXPRESS --> Integration
```

## Technology Index

### Frontend (8 items)

| Technology | Domain | Version | Description | Details |
|------------|--------|---------|-------------|---------|
| React | UI Framework | ^18.3.1 | Primary frontend framework powering the colleague-fe SPA and rich text editors | [frontend/react.md](frontend/react.md) |
| Vite | Build Tool | ^7.3.1 | Next-generation frontend build tool replacing CRA for blazing-fast HMR and production builds | [frontend/vite.md](frontend/vite.md) |
| Material-UI | Component Library | ^6.4.12 | Google Material Design component library providing a complete enterprise-grade UI component system | [frontend/material-ui.md](frontend/material-ui.md) |
| Redux Toolkit + Zustand | State Management | RTK ^1.9.5 / Zustand ^5.0.8 | Dual state management strategy: Redux for complex global state, Zustand for lightweight local state | [frontend/state-management.md](frontend/state-management.md) |
| Vue 3 + Pinia | Micro-frontend Framework | Vue ^3.4.34 / Pinia ^2.1.7 | Powers the PPTist slideshow editor, embedded into the main app via Qiankun micro-frontend architecture | [frontend/vue.md](frontend/vue.md) |
| Plate Editor (Slate) | Rich Text Editing | ^23.7.0 | Pluggable rich text editing framework built on Slate, supporting tables, code blocks, and math formulas | [frontend/plate-editor.md](frontend/plate-editor.md) |
| Tailwind CSS + Emotion | Styling Solution | TW ^3.3.3 / Emotion ^11.14.0 | Dual styling system: Tailwind utility classes for rapid layout, Emotion CSS-in-JS for dynamic theming | [frontend/styling.md](frontend/styling.md) |
| Framer Motion | Animation Library | ^11.11.9 | Declarative React animation library for page transitions, component enter/exit animations, and gesture interactions | [frontend/framer-motion.md](frontend/framer-motion.md) |

### Backend (7 items)

| Technology | Domain | Version | Description | Details |
|------------|--------|---------|-------------|---------|
| Express 5 | Web Framework | ^5.1.0 | Latest major version of the Node.js web framework with async route handlers and native Promise error handling | [backend/express.md](backend/express.md) |
| Apollo Server + GraphQL | API Layer | Apollo ^4.12.2 / GraphQL ^16.12.0 | Type-safe GraphQL API layer with codegen for end-to-end type inference | [backend/graphql.md](backend/graphql.md) |
| Elasticsearch | Primary Data Store | 8.4.0 | Used as the primary database (not in a traditional search engine role), storing all business data and documents | [backend/elasticsearch.md](backend/elasticsearch.md) |
| Redis | Cache / Messaging | ^4.6.15 | Multi-role: session caching, Socket.IO adapter, BullMQ backend, Pub-Sub message bus | [backend/redis.md](backend/redis.md) |
| BullMQ | Task Queue | ^5.56.9 | Redis-based distributed task queue managing async heavy workloads such as AI generation and file processing | [backend/bullmq.md](backend/bullmq.md) |
| Socket.IO | Real-time Communication | 4.8.1 | WebSocket abstraction layer + Redis adapter enabling cross-instance real-time collaboration and push notifications | [backend/socket-io.md](backend/socket-io.md) |
| Stripe | Payment Integration | ^14.17.0 | SaaS subscription payments managing user plans, billing cycles, and usage limits | [backend/stripe.md](backend/stripe.md) |

### AI Integration (5 items)

| Technology | Domain | Version | Description | Details |
|------------|--------|---------|-------------|---------|
| Anthropic Claude SDK | Primary AI Model | ^0.56.0 (BE) / ^0.71.2 (Proc) | Primary AI provider for lesson generation, content analysis, and conversational interactions | [ai-integration/anthropic-claude.md](ai-integration/anthropic-claude.md) |
| OpenAI SDK | Secondary AI Model | ^4.77.0 (BE) / ^6.14.0 (Proc) | Secondary AI provider offering GPT model series and embedding capabilities | [ai-integration/openai.md](ai-integration/openai.md) |
| Google Gemini | Multimodal AI | ^1.30.0 | Google's multimodal AI for image understanding, video analysis, and other visual tasks | [ai-integration/google-gemini.md](ai-integration/google-gemini.md) |
| AWS Bedrock | AI Gateway | ^3.958.0 | AWS managed AI gateway providing enterprise-grade Claude access and compliance guarantees | [ai-integration/aws-bedrock.md](ai-integration/aws-bedrock.md) |
| Claude Agent SDK | Autonomous Agent | ^0.2.15 | Anthropic's official agent framework enabling tool-use, multi-step reasoning autonomous AI agents | [ai-integration/claude-agent-sdk.md](ai-integration/claude-agent-sdk.md) |

### DevOps (5 items)

| Technology | Domain | Version | Description | Details |
|------------|--------|---------|-------------|---------|
| Docker | Containerization | — | Containerized deployment for all modules with docker-compose orchestration for local dev and production environments | [devops/docker.md](devops/docker.md) |
| Kubernetes | Container Orchestration | — | Production cluster orchestration managing multi-instance scaling and rolling updates | [devops/kubernetes.md](devops/kubernetes.md) |
| Jenkins | CI/CD | — | Continuous integration/delivery pipeline automating build, test, and deployment workflows | [devops/jenkins.md](devops/jenkins.md) |
| Nginx | Reverse Proxy | — | Load balancing and static asset serving, handling SSL termination and request routing | [devops/nginx.md](devops/nginx.md) |
| AWS Services (S3/SES) | Cloud Services | S3 ^3.614.0 / SES ^3.614.0 | S3 file storage + SES email service as core AWS ecosystem infrastructure | [devops/aws-services.md](devops/aws-services.md) |

### Testing (2 items)

| Technology | Domain | Version | Description | Details |
|------------|--------|---------|-------------|---------|
| Vitest | Unit Testing | ^4.0.17 | Vite-native testing framework with browser mode support and Istanbul coverage reporting | [testing/vitest.md](testing/vitest.md) |
| Playwright | E2E Testing | ^1.57.0 (FE) / ^1.58.2 (Agent) | Cross-browser end-to-end testing, also serving as the browser automation engine for the Agent module | [testing/playwright.md](testing/playwright.md) |

### Architecture (7 items)

| Technology | Domain | Version | Description | Details |
|------------|--------|---------|-------------|---------|
| Authentication (JWT/OAuth/LTI) | Authentication | JWT ^9.0.2 / MSAL ^3.5.3 | Three-tier auth system: JWT tokens + OAuth social login + LTI educational platform SSO | [architecture/authentication.md](architecture/authentication.md) |
| Monorepo Architecture | Repository Architecture | Yarn 4.9.4 | 7-module Monorepo managed with Yarn Workspaces and a unified Node >= 22 runtime | [architecture/monorepo-architecture.md](architecture/monorepo-architecture.md) |
| LTI Integration | Education Integration | ims-lti ^3.0.2 | Deep LTI 1.1/1.3 protocol integration with Canvas, Schoology, Blackboard, and other LMS platforms | [architecture/lti-integration.md](architecture/lti-integration.md) |
| File Processing | File Processing | Sharp ^0.34.5 / officeparser ^5.1.1 | Multi-format file processing pipeline: image compression, PPTX generation, Office document parsing, PDF handling | [architecture/file-processing.md](architecture/file-processing.md) |
| Real-time Architecture | Real-time Architecture | Socket.IO 4.8 + Redis Adapter ^8.3.0 | Socket.IO + Redis adapter for multi-instance real-time communication, supporting collaborative editing and push notifications | [architecture/real-time.md](architecture/real-time.md) |
| AI Provider Orchestration | AI Orchestration | — | Unified multi-provider AI orchestration layer supporting dynamic switching and fallback across Claude/OpenAI/Gemini/Bedrock | [architecture/ai-provider-orchestration.md](architecture/ai-provider-orchestration.md) |
| Data Flow | Data Flow | — | Complete data flow path from client to AI services, covering GraphQL, queue, and caching strategies | [architecture/data-flow.md](architecture/data-flow.md) |

## Technology Relationship Diagram

```mermaid
graph LR
    subgraph Frontend["Frontend Ecosystem"]
        React --> Vite
        React --> MUI["Material-UI"]
        React --> RTK["Redux Toolkit"]
        React --> Zustand
        React --> Plate["Plate Editor"]
        React --> Framer["Framer Motion"]
        React --> Emotion
        React --> Tailwind["Tailwind CSS"]
        Plate --> Slate
        Vue3["Vue 3"] --> Pinia
        Vue3 --> Vite5["Vite 5"]
        Vue3 --> ProseMirror
    end

    subgraph Backend["Backend Ecosystem"]
        Express5["Express 5"] --> Apollo["Apollo Server"]
        Apollo --> GraphQL
        Express5 --> SocketIO["Socket.IO"]
        SocketIO --> RedisAdapter["Redis Adapter"]
        RedisAdapter --> Redis
        Express5 --> ES["Elasticsearch"]
        Express5 --> JWT
        JWT --> OAuth["OAuth 2.0"]
        JWT --> LTI
    end

    subgraph Queue["Task Queue"]
        BullMQ --> Redis
        BullMQ --> Claude["Claude SDK"]
        BullMQ --> OpenAI["OpenAI SDK"]
        AgentSDK["Claude Agent SDK"] --> Claude
        AgentSDK --> Playwright
        AgentSDK --> BullMQ
    end

    subgraph AI["AI Providers"]
        Claude
        OpenAI
        Gemini["Google Gemini"]
        Bedrock["AWS Bedrock"] --> Claude
    end

    subgraph Deploy["Deployment Infrastructure"]
        Docker --> K8s["Kubernetes"]
        Nginx --> Express5
        Nginx --> Vite
        AWS["AWS S3/SES"]
        Jenkins --> Docker
    end

    %% Cross-layer connections
    React -->|"Apollo Client"| Apollo
    Vue3 -->|"Apollo Client"| Apollo
    React -->|"socket.io-client"| SocketIO
    Express5 -->|"Task Dispatch"| BullMQ
    Vitest --> React
    Vitest --> Vite
    Playwright --> React
    Stripe --> Express5
```

## Quick Navigation

- **Interested in Frontend?** Start with [React](frontend/react.md) and [Vite](frontend/vite.md)
- **Interested in Backend?** Start with [Express 5](backend/express.md) and [GraphQL](backend/graphql.md)
- **Interested in AI?** Start with [Anthropic Claude](ai-integration/anthropic-claude.md) and [AI Provider Orchestration](architecture/ai-provider-orchestration.md)
- **Interested in Architecture?** Start with [Monorepo Architecture](architecture/monorepo-architecture.md) and [Data Flow](architecture/data-flow.md)
- **Interested in Deployment?** Start with [Docker](devops/docker.md) and [Kubernetes](devops/kubernetes.md)
