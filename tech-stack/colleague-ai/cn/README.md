# Colleague AI 技术栈深潜

## 项目简介

Colleague AI 是一个综合性教育平台 Monorepo，面向课程计划管理、AI 驱动的内容生成和课堂管理场景。项目采用 Node.js >= 22 + Yarn 4 工作区管理，包含 7 个核心模块：

| 模块 | 定位 | 技术栈 |
|------|------|--------|
| **colleague-be** | Express 5 + Apollo GraphQL 后端 | TypeScript, Elasticsearch, Redis, BullMQ |
| **colleague-fe** | React 单页应用前端 | React 18, Vite 7, MUI 6, Redux Toolkit + Zustand |
| **colleague-pptist** | Vue 幻灯片编辑器（微前端子应用） | Vue 3.4, Pinia, ProseMirror, Qiankun |
| **colleague-connect** | OneRoster 数据同步服务 | Express 5, Elasticsearch, BullMQ |
| **colleague-processes** | 批量 AI 处理任务调度 | Anthropic SDK, OpenAI SDK, node-cron |
| **colleague-agent** | Claude Agent SDK 自治代理 | Claude Agent SDK, Playwright, BullMQ |
| **colleague-chat-extension** | 浏览器扩展（Chrome Extension） | Preact, MUI 5, esbuild, Tailwind CSS |

## 架构概览

```mermaid
graph TB
    subgraph Client["客户端层"]
        FE["React 18 + MUI 6<br/>Vite 7 SPA"]
        PPTIST["Vue 3 PPTist<br/>幻灯片编辑器"]
        EXT["Browser Extension<br/>Preact + MUI"]
    end

    subgraph API["API 网关层"]
        EXPRESS["Express 5"]
        APOLLO["Apollo Server 4<br/>GraphQL"]
        WS["Socket.IO 4.8<br/>实时通信"]
    end

    subgraph Data["数据存储层"]
        ES["Elasticsearch 8.4<br/>主数据存储"]
        REDIS["Redis 4.6<br/>缓存 / Pub-Sub"]
    end

    subgraph AI["AI 服务层"]
        CLAUDE["Anthropic Claude<br/>SDK 0.56+"]
        OPENAI["OpenAI SDK 4.77+"]
        GEMINI["Google GenAI 1.30"]
        BEDROCK["AWS Bedrock<br/>Runtime 3.958"]
    end

    subgraph Workers["后台任务层"]
        BULL["BullMQ 5.56+<br/>任务队列"]
        AGENT["Claude Agent SDK 0.2<br/>自治代理"]
        PROC["colleague-processes<br/>批量处理"]
        CRON["node-cron<br/>定时调度"]
    end

    subgraph Integration["外部集成层"]
        LTI["LTI 1.1/1.3<br/>Canvas / Schoology / Blackboard"]
        OAUTH["OAuth 2.0<br/>Google / Microsoft / Clever"]
        ONEROSTER["OneRoster API<br/>数据同步"]
        STRIPE_INT["Stripe<br/>支付集成"]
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

## 技术索引

### Frontend 前端（8 项）

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| React | UI 框架 | ^18.3.1 | 前端主框架，驱动 colleague-fe 单页应用和富文本编辑器 | [frontend/react.md](frontend/react.md) |
| Vite | 构建工具 | ^7.3.1 | 下一代前端构建工具，替代 CRA 实现极速 HMR 和生产构建 | [frontend/vite.md](frontend/vite.md) |
| Material-UI | 组件库 | ^6.4.12 | Google Material Design 组件库，提供完整的企业级 UI 组件体系 | [frontend/material-ui.md](frontend/material-ui.md) |
| Redux Toolkit + Zustand | 状态管理 | RTK ^1.9.5 / Zustand ^5.0.8 | 双状态管理方案：Redux 管理全局复杂状态，Zustand 管理轻量局部状态 | [frontend/state-management.md](frontend/state-management.md) |
| Vue 3 + Pinia | 微前端框架 | Vue ^3.4.34 / Pinia ^2.1.7 | 驱动 PPTist 幻灯片编辑器，通过 Qiankun 微前端嵌入主应用 | [frontend/vue.md](frontend/vue.md) |
| Plate Editor (Slate) | 富文本编辑 | ^23.7.0 | 基于 Slate 的可插拔富文本编辑框架，支持表格、代码块、数学公式 | [frontend/plate-editor.md](frontend/plate-editor.md) |
| Tailwind CSS + Emotion | 样式方案 | TW ^3.3.3 / Emotion ^11.14.0 | 双样式系统：Tailwind 实用类快速布局，Emotion CSS-in-JS 动态主题 | [frontend/styling.md](frontend/styling.md) |
| Framer Motion | 动画库 | ^11.11.9 | 声明式 React 动画库，处理页面过渡、组件进出场和手势交互 | [frontend/framer-motion.md](frontend/framer-motion.md) |

### Backend 后端（7 项）

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| Express 5 | Web 框架 | ^5.1.0 | Node.js Web 框架最新大版本，支持 async 路由和原生 Promise 错误处理 | [backend/express.md](backend/express.md) |
| Apollo Server + GraphQL | API 层 | Apollo ^4.12.2 / GraphQL ^16.12.0 | 类型安全的 GraphQL API 层，搭配 codegen 实现端到端类型推导 | [backend/graphql.md](backend/graphql.md) |
| Elasticsearch | 主数据存储 | 8.4.0 | 作为主数据库使用（非传统搜索引擎角色），存储全部业务数据和文档 | [backend/elasticsearch.md](backend/elasticsearch.md) |
| Redis | 缓存/消息 | ^4.6.15 | 多角色：会话缓存、Socket.IO 适配器、BullMQ 后端、Pub-Sub 消息总线 | [backend/redis.md](backend/redis.md) |
| BullMQ | 任务队列 | ^5.56.9 | 基于 Redis 的分布式任务队列，管理 AI 生成、文件处理等异步重任务 | [backend/bullmq.md](backend/bullmq.md) |
| Socket.IO | 实时通信 | 4.8.1 | WebSocket 抽象层 + Redis 适配器，实现跨实例实时协作和消息推送 | [backend/socket-io.md](backend/socket-io.md) |
| Stripe | 支付集成 | ^14.17.0 | SaaS 订阅支付，管理用户计划、计费周期和使用量限制 | [backend/stripe.md](backend/stripe.md) |

### AI Integration AI 集成（5 项）

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| Anthropic Claude SDK | AI 主力模型 | ^0.56.0 (BE) / ^0.71.2 (Proc) | 主要 AI 提供商，用于课程生成、内容分析和对话交互 | [ai-integration/anthropic-claude.md](ai-integration/anthropic-claude.md) |
| OpenAI SDK | AI 辅助模型 | ^4.77.0 (BE) / ^6.14.0 (Proc) | 辅助 AI 提供商，提供 GPT 系列模型和 Embedding 能力 | [ai-integration/openai.md](ai-integration/openai.md) |
| Google Gemini | AI 多模态 | ^1.30.0 | Google 多模态 AI，用于图像理解、视频分析等视觉任务 | [ai-integration/google-gemini.md](ai-integration/google-gemini.md) |
| AWS Bedrock | AI 网关 | ^3.958.0 | AWS 托管 AI 网关，提供企业级 Claude 调用通道和合规保障 | [ai-integration/aws-bedrock.md](ai-integration/aws-bedrock.md) |
| Claude Agent SDK | 自治代理 | ^0.2.15 | Anthropic 官方 Agent 框架，实现工具调用、多步推理的自治 AI 代理 | [ai-integration/claude-agent-sdk.md](ai-integration/claude-agent-sdk.md) |

### DevOps 运维部署（5 项）

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| Docker | 容器化 | — | 所有模块的容器化部署方案，docker-compose 编排本地开发和生产环境 | [devops/docker.md](devops/docker.md) |
| Kubernetes | 容器编排 | — | 生产环境集群编排，管理多实例扩缩容和滚动更新 | [devops/kubernetes.md](devops/kubernetes.md) |
| Jenkins | CI/CD | — | 持续集成/交付管线，自动化构建、测试和部署流程 | [devops/jenkins.md](devops/jenkins.md) |
| Nginx | 反向代理 | — | 负载均衡和静态资源服务，处理 SSL 终止和路由分发 | [devops/nginx.md](devops/nginx.md) |
| AWS Services (S3/SES) | 云服务 | S3 ^3.614.0 / SES ^3.614.0 | S3 文件存储 + SES 邮件服务，AWS 生态核心基础设施 | [devops/aws-services.md](devops/aws-services.md) |

### Testing 测试（2 项）

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| Vitest | 单元测试 | ^4.0.17 | Vite 原生测试框架，支持浏览器模式和 Istanbul 覆盖率报告 | [testing/vitest.md](testing/vitest.md) |
| Playwright | E2E 测试 | ^1.57.0 (FE) / ^1.58.2 (Agent) | 跨浏览器端到端测试，同时作为 Agent 模块的浏览器自动化引擎 | [testing/playwright.md](testing/playwright.md) |

### Architecture 架构设计（7 项）

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| Authentication (JWT/OAuth/LTI) | 身份认证 | JWT ^9.0.2 / MSAL ^3.5.3 | 三层认证体系：JWT 令牌 + OAuth 社交登录 + LTI 教育平台单点登录 | [architecture/authentication.md](architecture/authentication.md) |
| Monorepo Architecture | 仓库架构 | Yarn 4.9.4 | 7 模块 Monorepo，Yarn Workspaces 管理依赖，统一 Node >= 22 运行时 | [architecture/monorepo-architecture.md](architecture/monorepo-architecture.md) |
| LTI Integration | 教育集成 | ims-lti ^3.0.2 | LTI 1.1/1.3 协议深度集成，对接 Canvas、Schoology、Blackboard 等 LMS | [architecture/lti-integration.md](architecture/lti-integration.md) |
| File Processing | 文件处理 | Sharp ^0.34.5 / officeparser ^5.1.1 | 多格式文件处理管线：图片压缩、PPTX 生成、Office 文档解析、PDF 处理 | [architecture/file-processing.md](architecture/file-processing.md) |
| Real-time Architecture | 实时架构 | Socket.IO 4.8 + Redis Adapter ^8.3.0 | Socket.IO + Redis 适配器实现多实例实时通信，支持协作编辑和消息推送 | [architecture/real-time.md](architecture/real-time.md) |
| AI Provider Orchestration | AI 编排 | — | 多 AI 提供商统一编排层，支持 Claude/OpenAI/Gemini/Bedrock 动态切换和降级 | [architecture/ai-provider-orchestration.md](architecture/ai-provider-orchestration.md) |
| Data Flow | 数据流 | — | 从客户端到 AI 服务的完整数据流转路径，涵盖 GraphQL、队列和缓存策略 | [architecture/data-flow.md](architecture/data-flow.md) |

## 技术关系图

```mermaid
graph LR
    subgraph Frontend["前端生态"]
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

    subgraph Backend["后端生态"]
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

    subgraph Queue["任务队列"]
        BullMQ --> Redis
        BullMQ --> Claude["Claude SDK"]
        BullMQ --> OpenAI["OpenAI SDK"]
        AgentSDK["Claude Agent SDK"] --> Claude
        AgentSDK --> Playwright
        AgentSDK --> BullMQ
    end

    subgraph AI["AI 提供商"]
        Claude
        OpenAI
        Gemini["Google Gemini"]
        Bedrock["AWS Bedrock"] --> Claude
    end

    subgraph Deploy["部署基础设施"]
        Docker --> K8s["Kubernetes"]
        Nginx --> Express5
        Nginx --> Vite
        AWS["AWS S3/SES"]
        Jenkins --> Docker
    end

    %% 跨层连接
    React -->|"Apollo Client"| Apollo
    Vue3 -->|"Apollo Client"| Apollo
    React -->|"socket.io-client"| SocketIO
    Express5 -->|"任务分发"| BullMQ
    Vitest --> React
    Vitest --> Vite
    Playwright --> React
    Stripe --> Express5
```

## 快速导航

- **想了解前端？** 从 [React](frontend/react.md) 和 [Vite](frontend/vite.md) 开始
- **想了解后端？** 从 [Express 5](backend/express.md) 和 [GraphQL](backend/graphql.md) 开始
- **想了解 AI？** 从 [Anthropic Claude](ai-integration/anthropic-claude.md) 和 [AI Provider Orchestration](architecture/ai-provider-orchestration.md) 开始
- **想了解架构？** 从 [Monorepo Architecture](architecture/monorepo-architecture.md) 和 [Data Flow](architecture/data-flow.md) 开始
- **想了解部署？** 从 [Docker](devops/docker.md) 和 [Kubernetes](devops/kubernetes.md) 开始
