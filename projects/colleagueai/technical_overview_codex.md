# Colleague Core Monorepo 技术总览（Codex 版）

> 更新时间：2026-02-28
>
> 分析范围：
> 1. 基于当前仓库代码、README、`package.json`、关键入口文件与 git 历史。
> 2. 本文对 `colleague-pptist` 的当前代码结构做分析，但**不把它的提交历史纳入 `ocxers@gmail.com` 贡献结论**。
> 3. `ocxers@gmail.com` 的提交分析以当前 monorepo 主体路径为准：`package.json`、`README.md`、`colleague-fe`、`colleague-be`、`colleague-connect`、`colleague-processes`、`colleague-chat-extension`、`colleague-agent`、`docs`。

## 1. 这是什么项目

`colleague-core` 是一个面向 K-12 教育场景的多项目仓库。它不是“一个单纯的 React + Node 应用”，而是一个围绕教学内容生成、课堂管理、AI 助教、幻灯片生成、课堂洞察、LMS/SIS 集成、浏览器插件、Agent 编排逐步扩张出来的**复合型平台仓库**。

从当前代码看，它至少覆盖了以下业务能力：

- Lesson Plan / Documents / Slides / Podcast / Diagram / Interactive 等内容生产能力
- Classroom / Assignment / AI Tutor / Teaching Aide / Assessment / Student Insight 等教学与课堂能力
- Agent Chat / Claude Agent / AI Grading / 多模型 AI Provider 配置
- OneRoster / Clever / LTI / SSO / Google / Microsoft / Teams 等集成能力
- Browser Extension 与 Web 主站双端入口

这也是为什么这个仓库看起来不像“统一设计后一次性搭建”的系统，而更像一个**持续长时间迭代、叠加多个产品方向、合并多个子仓库/旧项目血缘**之后形成的工程集合体。

## 2. 一句话判断

如果要用一句话概括这个 monorepo：

**它是一个以 `colleague-fe` 和 `colleague-be` 为核心，以 Elasticsearch + Redis/BullMQ + GraphQL/REST/WebSocket 为后端基座，以 AI 能力、Slides 微前端、外部教育系统集成为外延的教育平台仓库。**

## 3. 顶层仓库结构

### 3.1 顶层项目列表

| 项目 | 角色 | 主要技术 | 说明 |
| --- | --- | --- | --- |
| `colleague-fe` | 主 Web 前端 | React 18、Vite、Redux Toolkit、Apollo、MUI、Tailwind、Radix | 平台主入口，体量最大 |
| `colleague-be` | 主后端 | Express 5、Apollo Server、GraphQL、Elasticsearch、Redis、BullMQ、Socket.IO | 平台核心业务与数据层 |
| `colleague-pptist` | Slides 编辑器微前端 | Vue 3、Pinia、Vite、Qiankun、ProseMirror | 被前端以微应用方式加载 |
| `colleague-connect` | SIS/LMS 数据同步服务 | TypeScript、BullMQ、node-cron、Elasticsearch | OneRoster / Clever 同步 |
| `colleague-processes` | 批处理/离线洞察任务 | TypeScript、Anthropic/OpenAI、node-cron | 学生洞察批处理 |
| `colleague-chat-extension` | 浏览器插件 | Preact compat、esbuild、MUI、Tailwind、WebExtension | 浏览器内侧边栏/对话能力 |
| `colleague-agent` | Agent 执行服务 | Claude Agent SDK、BullMQ、Redis、Puppeteer | AI Agent 任务执行器 |

### 3.2 根仓库不是典型 workspace monorepo

这是一个很重要的判断。

虽然根目录使用 Yarn 4，且根 `package.json` 提供了统一脚本，但它**并不是一个强组织性的共享包 monorepo**。更准确地说，它是一个“**脚本编排层**”：

- 根目录没有 `workspaces` 字段。
- 各子项目大多自带独立 `package.json`、独立依赖树、独立构建方式。
- 包管理器并不统一：
  - 根目录偏 Yarn 4
  - `colleague-fe` / `colleague-be` / `colleague-processes` / `colleague-agent` 偏 Yarn
  - `colleague-connect` 偏 npm
  - `colleague-chat-extension` 构建脚本用 npm 风格
  - `colleague-pptist` 的根脚本也走 `npm run dev/build`
- 各项目之间几乎没有共享内部 package；复用更多通过“复制/适配/约定接口”完成。

这意味着：

- 好处是每个子项目相对独立，迁移/拆分成本较低。
- 坏处是依赖版本、工程规范、脚本约定、文档完整度容易漂移。

### 3.3 根脚本现状

根 `package.json` 暴露了一批“统一入口”，但它们并不完全覆盖所有项目，也不完全一致。

当前观察到的几个要点：

- `dev` 和 `dev:all` 实际上是同一条命令，都会同时启动：
  - `colleague-be`
  - `colleague-fe`
  - `colleague-pptist`
- `colleague-connect`、`colleague-processes` 需要单独启动。
- `colleague-agent` 没有被根脚本纳入统一启动。
- `install:all` 没有覆盖 `colleague-connect` 与 `colleague-processes`。
- `build:all` 没有覆盖 `colleague-agent` 与 `colleague-processes`。

这说明根脚本更多是“对主干研发路径友好”，而不是“严格完整地编排所有服务”。

## 4. 运行时全景架构

### 4.1 高层关系图

```mermaid
flowchart LR
  FE[colleague-fe]
  BE[colleague-be]
  PPT[colleague-pptist]
  CONN[colleague-connect]
  PROC[colleague-processes]
  EXT[colleague-chat-extension]
  AGENT[colleague-agent]
  ES[(Elasticsearch)]
  REDIS[(Redis)]
  AGQL[agents.colleague.ai / Agents GraphQL]
  AI[OpenAI / Anthropic / Google / Bedrock / Replicate]
  SIS[OneRoster / Clever / LMS / SSO]

  FE -->|GraphQL / REST| BE
  FE -->|GraphQL + GraphQL-WS| AGQL
  FE -->|Qiankun micro-app| PPT
  FE -->|Socket.IO / /colleague/| BE

  BE --> ES
  BE --> REDIS
  BE --> AI
  BE -->|BullMQ queues| AGENT

  AGENT --> REDIS
  AGENT --> AI
  AGENT -->|saveAgentMessage queue| BE

  CONN -->|sync users/classes/enrollments| SIS
  CONN --> ES
  CONN --> REDIS

  PROC --> ES
  PROC --> AI

  EXT -->|HTTP / auth / background flows| BE
  EXT -->|inject UI into arbitrary pages| FE
```

ASCII 版本：

```text
+--------------------------+      GraphQL / REST      +--------------------------+
|       colleague-fe       | -----------------------> |       colleague-be       |
+--------------------------+                          +--------------------------+
| 主 Web 前端              | <----- Socket.IO ------- | 主后端 / 平台内核        |
+--------------------------+      (/colleague/)      +--------------------------+
            |                                                     |
            | Qiankun micro-app                                   | BullMQ queues
            v                                                     v
+--------------------------+                          +--------------------------+
|    colleague-pptist      |                          |     colleague-agent      |
+--------------------------+                          +--------------------------+
| Slides 微前端            |                          | Agent 执行服务           |
+--------------------------+                          +--------------------------+
                                                              |            |
                                                              |            |
                                                              v            v
                                                      +------------+  +------------------------------+
                                                      |   Redis    |  | OpenAI / Anthropic / Google |
                                                      +------------+  | Bedrock / Replicate         |
                                                              ^       +------------------------------+
                                                              |
                                   +--------------------------+--------------------------+
                                   |                                                     |
                                   v                                                     v
                         +--------------------------+                         +--------------------------+
                         |    colleague-connect     |                         |   colleague-processes    |
                         +--------------------------+                         +--------------------------+
                         | SIS/LMS 同步服务         |                         | 离线批处理 / 洞察任务    |
                         +--------------------------+                         +--------------------------+
                         | -> OneRoster / Clever    |                         | -> Elasticsearch         |
                         | -> Elasticsearch         |                         | -> AI Providers          |
                         | -> Redis                 |                         +--------------------------+
                         +--------------------------+

+--------------------------+      HTTP / auth / bg flows      +--------------------------+
| colleague-chat-extension | -------------------------------> |       colleague-be       |
+--------------------------+                                  +--------------------------+
| 浏览器插件               | -------- inject UI ----------->  |       colleague-fe       |
+--------------------------+                                  +--------------------------+

+--------------------------+
| agents.colleague.ai      |
+--------------------------+
| Agents GraphQL / WS      |
+--------------------------+
          ^
          |
          | GraphQL + GraphQL-WS
          |
+--------------------------+
|       colleague-fe       |
+--------------------------+
```

### 4.2 实际通信层不是单一协议，而是“多轨并存”

这个仓库最显著的工程特点之一，是**并行使用了多种通信方式**：

- GraphQL
  - `colleague-be` 的 Apollo GraphQL 是主业务接口之一
  - `colleague-fe` 使用 RTK Query 封装大量 GraphQL endpoint
- REST
  - 文件上传、AI、speech、operation、insight、LTI、agent/dify 等都保留了 Express route
- GraphQL Subscriptions / `graphql-ws`
  - 后端在 `/graphql/ws` 上提供 GraphQL WebSocket
  - 前端 `ApolloClient.ts` 已配置 HTTP + WS split link
- Socket.IO
  - 后端独立维护 `/colleague/` 的 Socket.IO 通道
  - 用于系统消息、实时通知、Gemini Live、Agent Chat socket 等
- Redis Pub/Sub + BullMQ
  - 用于缓存同步、后台队列、跨服务消息
- 微前端事件总线
  - `colleague-fe` 与 `colleague-pptist` 通过事件总线和 props 协作

这类设计说明平台不是“一个 API 风格从头坚持到底”的系统，而是功能增长过程中不断叠加了更合适的通道。

### 4.3 基础设施依赖

从代码和脚本看，当前系统的关键基础设施至少包括：

- Node.js 22+
- Elasticsearch
- Redis
- BullMQ
- GraphQL/Apollo
- Socket.IO
- 多家 AI 平台：
  - OpenAI
  - Anthropic
  - Google GenAI
  - AWS Bedrock
  - Replicate
- 云与平台能力：
  - AWS S3 / SES / Secrets Manager
  - Microsoft Graph / MSAL
  - Google OAuth / Google APIs
  - Stripe
  - LTI / OneRoster / Clever / ClassLink

## 5. 工程风格与系统性特征

### 5.1 这是一个“功能堆叠型”平台，而不是单领域纯净架构

从目录和依赖可以直接看出，平台逐步吸收了很多能力：

- 文档与备课
- 幻灯片生成与编辑
- 多轮对话与 Agent
- AI Grading
- Classroom Live
- 交互式内容
- 洞察分析
- 浏览器扩展
- 教育系统同步

因此工程上的主矛盾不是“功能不够多”，而是“**功能越来越多之后，如何保持边界清晰**”。

### 5.2 Elasticsearch 在这里不是单纯搜索引擎，而是主数据存储之一

这是理解整个后端的关键。

`colleague-be/src/models` 下大量模型直接以 ES index 为核心：

- `UserModel`
- `LessonPlanModel`
- `OrganizationModel`
- `ConversationMessageModel`
- `ClassroomModel`
- `IntegrationModel`
- 等等

而且很多模型名、resolver 名、typeDefs 名是一一对应的，这意味着：

- GraphQL 层并不是一个“数据库之上的薄 API”，而是与 ES 模型耦合很深。
- Elasticsearch 在这个项目里承担了远超搜索功能的职责，接近“应用主存储层”。
- 同时仓库里又存在 `pg` 依赖和多个 `postgres` 导入脚本，说明系统历史上有过或仍在进行 ES / PG 混合演进。

### 5.3 文档与命名存在历史残留

这是新工程师非常容易踩坑的地方。

已确认的几个例子：

- `colleague-be/package.json` 的包名仍然叫 `trends-dashboard-be`
- `colleague-be/README.md` 里仍写着 “Trends Dashboard Frontend”
- `colleague-processes/README.md` 说“每天 12:00 AM PST 跑批”，但当前代码 `src/index.ts` 实际写的是每天 **4:00 PM Los Angeles time**
- `colleague-chat-extension/README.md` 大量保留了上游 “ChatGPT for Google” 项目的文案
- 根 README 对 `dev:all` 的说明与实际脚本不完全一致

这并不代表代码不可用，但意味着：

- 任何关键事实都要优先信代码，不要只信 README。
- 阅读时要有“项目经历过多次嫁接和迁移”的心理预期。

### 5.4 “Agent” 一词在本仓库里是重载词

目前至少有三层语义：

- 前端上的 Agent Chat / Agent UI
- `colleague-agent` 这个独立执行服务
- `colleague-be` 的 `/api/agent` route，但它当前实际绑定的是 `DifyController`

这会导致新同事在第一次阅读时很容易误判服务边界。建议在团队内部沟通时区分：

- “Agent UI”
- “Agent queue runner”
- “Dify-compatible backend route”

## 6. 分项目详细分析

## 6.1 `colleague-fe`

### 6.1.1 定位

`colleague-fe` 是整个平台的主 Web 前端，也是当前仓库中最庞大的项目。

它不仅负责传统页面渲染，还承担：

- 主业务导航与认证流
- Lesson Plan / Documents / Slides / Classroom 等核心业务 UI
- AI Chat / Agent Chat / AI Grading / LiveChat 等 AI 相关体验
- 微前端容器（加载 Slides 应用）
- GraphQL / REST / WebSocket / Socket.IO 多通道接入

### 6.1.2 技术栈

核心技术：

- React 18
- TypeScript 5
- Vite 7
- Redux Toolkit
- RTK Query
- Apollo Client
- GraphQL WS
- React Router 6

UI/样式层：

- MUI 6
- Emotion
- Tailwind CSS 3
- Radix UI
- SCSS / CSS Variables
- Framer Motion / GSAP / React Spring

编辑与富媒体能力：

- Plate（`@udecode/plate-*`）
- Slate
- Monaco Editor
- Excalidraw
- Mermaid
- Remotion
- pdfjs-dist
- docx / mammoth-plus
- Speech / TTS 相关 SDK

### 6.1.3 规模快照

基于当前目录统计：

- 一级组件目录约 `184` 个
- 一级页面目录约 `38` 个
- 一级 hooks 域目录约 `27` 个

这已经不是普通 SPA 的规模，而是接近“平台前端”的复杂度。

### 6.1.4 关键入口与阅读顺序

建议按这个顺序读：

1. `src/index.tsx`
   - 注入全局样式
   - 加载 `App`
2. `src/App.tsx`
   - `ColleagueProvider` + `ColleagueRouter` + `Root`
3. `src/ColleagueProvider.tsx`
   - 串起 Redux、Apollo、Snackbar、Socket、MSAL、GoogleAuth、LiveAPI 等 provider
4. `src/root.tsx`
   - 真正的页面装配中心
   - 处理 app bootstrap、版本轮询、错误提示、路由渲染、全局弹层
5. `src/routes.ts`
   - 理解平台有哪些一级业务域
6. `src/store.ts`
   - 看全局 state 有哪些 slice、哪些 RTK Query service
7. `src/services/rtkQueries/*`
   - 看前端如何消费后端 GraphQL / REST
8. `src/ApolloClient.ts`
   - 看 agent 相关 GraphQL / subscription 通道
9. `src/microApp/MicroAppSlides.tsx`
   - 看 Slides 微前端如何被挂载

### 6.1.5 架构特征

#### A. 状态管理是混合式的

`src/store.ts` 暴露了大量 slice：

- app / user / classroom / lessonPlan / chat / slides / liveChat / aiGrading / assistant / simulate 等
- 同时挂了多个 RTK Query API：
  - `graphqlRoute`
  - `apiRoute`
  - `agentsGraphqlRoute`
  - `insightRoute`
  - `usageCheckRoute`
  - `publicGraphqlRoute`

这意味着状态管理不是单一范式，而是：

- 本地 UI 状态：Redux slice
- 数据获取与 cache：RTK Query
- Agent / subscription：Apollo
- 局部场景：Context / hooks / 部分第三方 store

#### B. 前端同时连两个后端世界

从 `src/config.ts` 和 `src/ApolloClient.ts` 可以看出：

- 一部分请求走 `REACT_APP_API_URL` / `REACT_APP_COLLEAGUE_GRAPHQL_URL`，面向 `colleague-be`
- 另一部分 agent 能力走 `REACT_APP_AGENTS_GRAPHQL_URL`，默认值直接指向 `https://agents.colleague.ai/graphql`

这说明前端在逻辑上面对的不是单一后端，而是：

- 平台核心后端
- 独立 agent 服务域

#### C. Slides 是微前端，不是普通组件

`src/microApp/MicroAppSlides.tsx` 使用 `qiankun` 的 `loadMicroApp()`：

- 本地开发加载 `http://localhost:5173`
- 生产环境加载 `/system/`
- 通过 props 传入：
  - `eventBus`
  - `uploadSlideJson`
  - `uploadBase64`
  - `isSuperAdmin`
  - `baseApiUrl`

也就是说，Slides 编辑器并不是 React 组件，而是一个**独立部署、独立运行时、通过事件总线和上传接口耦合进来的子系统**。

#### D. 前端已经明显进入“多编辑器栈并存”阶段

从目录和依赖可以看到至少有这些编辑相关技术并存：

- `src/editor`
- `src/newEditor`
- Plate
- Slate
- Monaco
- Excalidraw

这通常意味着项目经历过多轮编辑器能力演进。学习时不要假定“只有一套编辑器体系”。

### 6.1.6 目录重点

值得优先理解的目录：

- `src/pages`
  - 业务域入口
- `src/components`
  - 可复用组件库
- `src/hooks`
  - 业务逻辑复用层
- `src/services/rtkQueries`
  - 前后端数据契约的实际消费面
- `src/state`
  - 全局状态
- `src/contexts`
  - 与 Redux 并行的上下文能力
- `src/microApp`
  - 微前端桥接层
- `src/event`
  - 与 slides 微前端等系统协作的事件总线

### 6.1.7 我对这个前端的判断

`colleague-fe` 的本质不是“一个 React 页面项目”，而是**平台壳层 + 多业务域聚合器 + AI 交互主入口 + 微前端宿主**。

优点：

- 能力集中，业务迭代很快
- 新功能接入成本低
- UI 侧对 AI 与文档场景支持很强

风险：

- 技术栈过宽
- 状态源较多
- 页面与组件数量大，认知负担高
- 与独立子系统（agent / slides）的边界容易模糊

## 6.2 `colleague-be`

### 6.2.1 定位

`colleague-be` 是核心后端。它不仅是 GraphQL API 服务，同时也是：

- REST API 聚合层
- Socket.IO 实时消息服务
- GraphQL Subscription 服务
- Redis / BullMQ / Cache / Worker 编排中心
- Slides 生成任务编排中心
- Agent 任务入队与落库中心
- 多 AI Provider 的接入层

### 6.2.2 技术栈

核心运行时：

- Express 5
- Apollo Server 4
- GraphQL
- `graphql-ws`
- Socket.IO
- TypeScript
- `tsx`

数据与任务层：

- Elasticsearch 8
- Redis
- BullMQ
- DataLoader

AI 与云能力：

- OpenAI
- Anthropic
- Google GenAI
- AWS Bedrock
- AWS S3 / SES / Secrets Manager
- Replicate
- Pexels
- YouTubei

身份与集成：

- JWT
- MSAL / Microsoft Graph
- Google APIs
- IMS LTI
- Stripe

### 6.2.3 构建与运行特点

这个后端有一个值得注意的工程细节：

- `build` 脚本本质上是：
  - `clean`
  - `typings`
  - `tsc --noEmit`
- 它**不产出 dist**，更像“类型校验 + codegen gate”
- 真正启动依赖 `tsx src/app.ts`

也就是说，这不是传统意义上“先编译 dist、再跑 Node”的后端，而是偏 `tsx` 运行时模式。

### 6.2.4 规模快照

当前目录统计：

- `src/models` 顶层模型文件约 `46` 个
- GraphQL resolvers `41` 个
- GraphQL typeDefs `42` 个
- 一级 route 域目录 `18` 个

这已经是一个相当完整的中大型后端。

### 6.2.5 关键入口与阅读顺序

建议阅读顺序：

1. `src/app.ts`
   - 服务总装配
2. `src/routes/index.ts`
   - REST 路由分组
3. `src/graphql/typeDefs/index.ts`
4. `src/graphql/resolvers/index.ts`
5. `src/models/UserModel.ts`
6. `src/models/LessonPlanModel.ts`
7. `src/socket/socket.ts`
8. `src/core/ServiceLocator.ts`
9. `src/redis/RedisPubSubClient.ts`
10. `src/services/slides/SlidesGenerationService.ts`
11. `src/services/AgentJobQueueService.ts`
12. `src/services/EducationIndexService.ts`

### 6.2.6 架构特征

#### A. 一个进程里同时装配了四层接口能力

`src/app.ts` 明确做了以下事情：

- 初始化 Express
- 初始化 Apollo GraphQL
- 初始化 `graphql-ws` WebSocket server
- 初始化 Socket.IO
- 初始化 Redis / cache / index / slides generation 等服务

这意味着 `colleague-be` 不是“只做 GraphQL”的服务，而是平台网关式核心。

#### B. GraphQL WS 与 Socket.IO 并存，并做了升级路径分流

在 `src/app.ts` 中：

- `/graphql/ws` 走 `graphql-ws`
- `/colleague/` 留给 Socket.IO

这是一个重要实现细节，说明团队明确知道两个 WebSocket 栈会冲突，并做了显式分流。

#### C. Redis 不是可有可无，而是系统协调层

`src/core/ServiceLocator.ts` 与 `src/redis/RedisPubSubClient.ts` 表明 Redis 被用于：

- cache warmup
- Pub/Sub
- AI provider 配置变更广播
- 用户缓存失效
- 多服务同步

而且系统专门实现了 degraded mode：

- Redis 挂掉时，服务仍尝试以受限模式启动
- 但会失去缓存、跨服务同步、实时失效等能力

这说明 Redis 被视为强依赖，但又不得不容忍它偶发不可用。

#### D. Slides 生成在后端内部已经演变成独立子平台

`src/services/slides/SlidesGenerationService.ts` 很有代表性：

- description queue
- image queue
- Worker
- QueueEvents
- Redis 高频计数
- Elasticsearch 持久状态
- 任务恢复
- 单 lesson plan 单任务约束

这不是简单的“调用一次 AI 生成图片”，而是一个完整的并行任务编排系统。

#### E. Agent 执行服务与主后端通过 BullMQ 解耦

`src/services/AgentJobQueueService.ts` 做了两件事：

- 把 Agent 对话任务投递到 `agentJobQueue`
- 监听 `saveAgentMessage` 队列，把 Agent 输出保存回主库/会话模型

这说明：

- `colleague-agent` 是执行器
- `colleague-be` 仍然掌控任务创建、会话状态、usage 落库、标题生成等平台业务逻辑

#### F. 路由命名存在历史包袱

`src/routes/agent/index.ts` 当前实际调用的是 `DifyController`。这很容易让人误以为它直接对应 `colleague-agent`，但实际上并不是一回事。

### 6.2.7 重要目录含义

- `src/models`
  - 主数据访问层，强依赖 ES
- `src/graphql`
  - schema + resolver 对外能力面
- `src/routes`
  - REST 能力面
- `src/socket`
  - 实时通信层
- `src/services`
  - 复杂业务编排层
- `src/workers`
  - 异步 worker
- `scripts`
  - 数据导入、迁移、索引初始化、批量修复脚本

### 6.2.8 我对这个后端的判断

`colleague-be` 的本质是**平台内核**，而不是单纯 API 服务。

优点：

- 业务能力集中
- 对 AI、实时通信、任务编排的支撑很强
- ES / Redis / BullMQ 组合让很多场景落地很快

风险：

- 服务职责很重
- 模型层与 ES 强绑定
- GraphQL / REST / Socket / Worker / AI orchestration 全部汇聚在一个项目，演进压力大
- 命名历史与文档漂移会增加新同事理解成本

## 6.3 `colleague-pptist`

> 提醒：本节只分析**当前代码结构**；根据你的要求，不把它的提交历史纳入贡献分析结论。

### 6.3.1 定位

`colleague-pptist` 是平台中的 Slides 编辑器/播放/导出子系统。

它不是主前端里的一个页面目录，而是一个**独立 Vue 微前端**，由 `colleague-fe` 通过 Qiankun 动态加载。

### 6.3.2 技术栈

- Vue 3
- Pinia
- Vite 5
- Qiankun / `vite-plugin-qiankun`
- ProseMirror
- Dexie / IndexedDB
- ECharts
- `pptxgenjs`
- `pptxtojson`
- Vue Router / Vue I18n

### 6.3.3 关键入口

- `src/main.ts`
  - 使用 `renderWithQiankun`
  - 在独立运行与微前端运行之间切换
- `vite.config.ts`
  - 生产 `base` 是 `/system/`
  - 微前端名是 `slides`
- `src/store/*`
  - Pinia store
- `src/event/eventBus.ts`
  - 与主应用共享的事件契约

### 6.3.4 架构特征

#### A. 这是独立运行 + 被嵌入运行双模式

`src/main.ts` 同时支持：

- standalone 运行
- 被 Qiankun 托管运行

这对本地开发很方便，但也意味着：

- 运行时状态和路由上下文必须小心处理
- 与宿主应用的契约必须非常稳定

#### B. 主应用与微应用存在显式事件契约

`src/event/eventBus.ts` 顶部注释直接写明：

- 该文件需要与主应用中的同名文件保持同步

这意味着当前集成方式不是共享 npm package，而是**跨项目复制约定**。这能工作，但长期维护有漂移风险。

#### C. 功能密度很高

当前目录统计：

- hooks 文件约 `31` 个
- components 文件约 `28` 个
- utils 文件约 `17` 个

结合 README，可判断这是一个能力非常完整的 slides/productivity 编辑器，而非简单导出工具。

### 6.3.5 我对这个项目的判断

`colleague-pptist` 更像一个“被并入平台的独立产品”，不是普通子模块。

这解释了两件事：

- 为什么它的技术栈与主前端完全不同
- 为什么它在工程组织上更像一个单独项目，而不是 `colleague-fe` 的一个 feature folder

## 6.4 `colleague-connect`

### 6.4.1 定位

`colleague-connect` 是外部教育系统同步服务，核心职责是把 OneRoster / Clever 等外部平台的数据同步到 Colleague 自己的数据模型中。

### 6.4.2 技术栈

- TypeScript
- BullMQ
- node-cron
- Elasticsearch
- Axios
- Express（依赖存在，但当前入口更像 worker/scheduler）

### 6.4.3 关键入口

- `src/main/syncWorker.ts`
  - 监听 `oneRosterSyncQueue`
  - 按 integration provider 分派同步逻辑
- `src/scheduler/daily.ts`
  - 每天定时把需要 daily sync 的 integration 加入队列
- `src/integrations/oneRoster/*`
- `src/integrations/clever/*`
- `src/colleague/*`
  - Colleague 数据模型适配层

### 6.4.4 架构特征

- 集成提供商目前至少有两类：
  - OneRoster / ClassLink / Synergy by Edupoint
  - Clever
- 通过 `SyncHandler` + provider-specific service 做分派
- 使用 `ColleagueRole`、`ColleagueIntegration` 等对象把外部数据映射到平台内部结构
- 调度器把 integration 分批延迟入队，避免同时冲击外部系统

### 6.4.5 我对这个项目的判断

这是一个**边界很清晰的 integration service**。

相较主后端，它更专注，但也有明显特征：

- 代码风格与主仓库不完全一致
- 文档仍有 TODO
- 更像“针对外部系统同步而抽离出来的配套服务”

## 6.5 `colleague-processes`

### 6.5.1 定位

`colleague-processes` 是离线批处理服务，当前 README 说主要用于 student growth insights，但从代码看它实际覆盖的任务已不止一个。

### 6.5.2 技术栈

- TypeScript（ESM）
- node-cron
- OpenAI
- Anthropic
- Elasticsearch
- Slack 通知

### 6.5.3 关键入口

- `src/index.ts`
  - 任务调度入口
- `src/tasks/*`
  - `discussions.ts`
  - `metaAiTutor.ts`
  - `metaAssessments.ts`
  - `metaClassromLevelDiscussion.ts`
  - `metaTeachingAide.ts`
  - `studentMetaAiTutor.ts`
  - `studentMetaAssessments.ts`
  - `studentMetaTeachingAide.ts`

### 6.5.4 重要观察

#### A. README 与代码已漂移

README 写的是“每天 12:00 AM PST 跑批”，但 `src/index.ts` 现在写的是：

- `cron.schedule('0 16 * * *', ..., timezone: 'America/Los_Angeles')`

也就是**每天 16:00（洛杉矶时区）**。

所以如果以后要排查定时任务，不要以 README 为准，要以代码为准。

#### B. 它更像离线洞察流水线，而不是简单 cron 集合

从 `src/index.ts` 看：

- 有并行 promise
- 有 LLM JSON 解析失败处理
- 有 batch failure 通知
- 有 meta 层与 student 层分任务

这说明该服务承担的是“洞察生成流水线”，而不是几个独立脚本。

### 6.5.5 我对这个项目的判断

这是平台分析/洞察能力的离线一面。

如果主站是实时交互层，那么 `colleague-processes` 就是**每天异步沉淀分析结果**的后台工厂。

## 6.6 `colleague-chat-extension`

### 6.6.1 定位

`colleague-chat-extension` 是浏览器扩展，为用户在浏览器环境中提供 Colleague AI 能力。

它不是 `colleague-fe` 的壳子，而是一个独立分发的浏览器产品。

### 6.6.2 技术栈

- Preact（通过 `react` / `react-dom` alias 到 `@preact/compat`）
- esbuild
- Tailwind CSS
- Emotion
- MUI 5
- Redux Toolkit
- WebExtension API

### 6.6.3 关键入口

- `build.mjs`
  - 统一构建 content script / background / options / popup
  - 输出 chromium/firefox 两套产物并 zip
- `src/background/index.ts`
  - service worker 背景逻辑
- `src/content-script/index.tsx`
  - 注入页面的主 UI
- `src/manifest.json`
  - MV3
- `src/manifest.v2.json`
  - Firefox 等兼容

### 6.6.4 架构特征

#### A. UI 注入采用 Shadow DOM 隔离

`src/content-script/index.tsx` 会：

- 在页面 body 下创建宿主元素
- attach shadow root
- 手动注入 CSS
- 用 Emotion cache 指向 shadow root

这是浏览器扩展里比较成熟的做法，可以避免宿主页面 CSS 污染。

#### B. 不是单一聊天插件，而是多能力插件

当前 background 逻辑包含：

- sign in / sign out
- screenshot
- conversation 状态维护
- speak / stopSpeaking
- runtime message 分发
- grading / auth check / speech token 等附加流程

说明这个插件已经深度 Colleague 化，不再只是一个通用 ChatGPT sidebar。

#### C. README 仍保留上游项目血统

README 中大量文案仍然是 “ChatGPT for Google” 风格，这说明该项目很可能源自已有扩展代码库，再逐步改造成 Colleague AI。

这是理解代码风格差异的关键背景。

### 6.6.5 我对这个项目的判断

这是一个**强改造型 fork 项目**：

- 保留了浏览器扩展成熟的工程骨架
- 逐步接入了 Colleague 自己的认证、对话、批注、grading 等能力

## 6.7 `colleague-agent`

### 6.7.1 定位

`colleague-agent` 是独立的 Agent 执行器服务。

它的职责不是管理整个平台用户，而是：

- 从队列中消费 agent 任务
- 调 Claude Agent SDK
- 在临时 workspace 中执行任务
- 把流式结果通过 Redis 发布出去
- 把消息再回灌给 `colleague-be` 进行会话持久化

### 6.7.2 技术栈

- TypeScript
- BullMQ
- Redis
- `@anthropic-ai/claude-agent-sdk`
- Puppeteer
- `fs-extra`

### 6.7.3 关键入口

- `src/index.ts`
  - 监听 `agentJobQueue`
- `src/agent/run.ts`
  - 执行真实 agent job
- `src/agent/prompt.ts`
  - allowed tools 与系统 prompt
- `src/agent/workspace.ts`
  - 准备 job workspace
- `src/service/redis.ts`
  - 发布流式消息
- `src/service/agentMessageQueue.ts`
  - 把 agent 输出推入 `saveAgentMessage`

### 6.7.4 架构特征

#### A. 它与 `colleague-be` 是队列协作关系

可以明确确认：

- `colleague-be` 用 `AgentJobQueueService` 往 `agentJobQueue` 投递任务
- `colleague-agent` 消费这些任务
- `colleague-agent` 再把结果写入 `saveAgentMessage`
- `colleague-be` 有对应 worker 负责落库

所以真正的职责分工是：

- `colleague-be`：业务编排、会话状态、usage、持久化
- `colleague-agent`：执行

#### B. Workspace 是显式准备的

`src/agent/workspace.ts` 会为每个 job：

- 建立独立工作目录
- 初始化 `.claude`
- 准备 `input` / `output` / `script`
- 写入 `inputData.json`

这说明 Agent 不只是“发个 prompt”，而是预留了文件型/脚本型任务执行场景。

#### C. 权限模型偏强

`src/agent/run.ts` 中给 Claude Agent SDK 传入了：

- `permissionMode: 'bypassPermissions'`
- 本地 plugin 路径

这意味着该服务具备较强执行能力，设计上更偏可信后端 worker，而不是受限前端代理。

### 6.7.5 我对这个项目的判断

`colleague-agent` 是平台 AI 能力向“真正代理执行器”演进的关键一步。

它的重要性在于：

- 让 Agent 成为后端可编排能力，而不是纯前端对话 UI
- 为多步任务、文件生成、流程性执行提供了单独运行时

## 7. 测试、构建与工程成熟度快照

| 项目 | 构建 | Lint/Format | Test | 观察 |
| --- | --- | --- | --- | --- |
| `colleague-fe` | 有 | 主要是 `prettier`，无独立 lint script | 有 Vitest/Playwright | 前端测试设施相对完整 |
| `colleague-be` | 有，但 `build` 实际不 emit | 有 ESLint | 有，但更像核心脚本测试 | 后端偏集成/脚本式验证 |
| `colleague-pptist` | 有 | 有 | 无显式 test script | 更像独立产品工程 |
| `colleague-connect` | 有 | 无显式 lint/test | 无 | 偏同步服务 |
| `colleague-processes` | 有 | 有 | 无 | 偏定时任务 |
| `colleague-chat-extension` | 有 | 有 | 无 | 扩展构建成熟，测试薄弱 |
| `colleague-agent` | 有 | 有 | 无 | 执行器测试缺失 |

结论很明确：

- 主平台前端/后端具备基本工程化
- 但周边服务的自动化测试整体偏弱
- 该仓库更像“业务与交付优先”的工程，而不是“测试先行”的工程

## 8. `ocxers@gmail.com` 提交分析

## 8.1 方法说明

为了满足“**不考虑 pptist 的提交历史**”这一要求，我在分析 `ocxers@gmail.com` 时，只统计了以下路径的 git 历史：

- `package.json`
- `README.md`
- `colleague-fe`
- `colleague-be`
- `colleague-connect`
- `colleague-processes`
- `colleague-chat-extension`
- `colleague-agent`
- `docs`

也就是说：

- `colleague-pptist` 当前代码仍被本文分析
- 但它的历史不会进入下面关于 `ocxers@gmail.com` 的结论

## 8.2 身份与别名

同一个邮箱 `ocxers@gmail.com` 在当前仓库历史里至少出现过两个作者名：

- `Bruce Chi <ocxers@gmail.com>`
- `ShengXing Chi <ocxers@gmail.com>`

因此评估贡献时，应按**同一邮箱合并**，不能只看单一显示名。

## 8.3 首次出现时间

在排除 `colleague-pptist` 历史之后，当前 monorepo 主体路径上的最早提交顺序是：

1. `2022-08-01` `Kevin He <kevin@hensuninnovation.com>` `Initial commit`
2. `2022-08-01` `Kevin He <kevin@hensuninnovation.com>` `Initial commit`
3. `2022-08-02` `Bruce Chi <ocxers@gmail.com>` `initial project`

其中，`2022-08-01` 的两个 Kevin 提交在所分析路径内只涉及 `.gitignore`。

而 `ocxers@gmail.com` 的 `2022-08-02` `initial project` 提交则直接创建了一个完整的前端项目骨架，包括：

- `package.json`
- `Dockerfile`
- `Jenkinsfile`
- `config/*`
- `public/*`
- `scripts/*`
- `src/App.tsx`
- `src/routes.ts`
- `src/store.ts`
- 大量 `components / hooks / pages / state / utils`

这说明：

- **他不是这个仓库字面意义上的第一个 commit 作者**
- 但他几乎在仓库启动后的第一时间进入，并且承担了第一个“真正把应用搭起来”的人

## 8.4 贡献规模

按上面限定路径统计，`ocxers@gmail.com` 合计有：

- `793` 个提交
  - 其中 `Bruce Chi` 名义下 `768`
  - `ShengXing Chi` 名义下 `25`

按年份分布：

- `2022`: 2
- `2023`: 32
- `2024`: 81
- `2025`: 458
- `2026`: 220

这说明他的贡献不是“某个早期阶段写了一点代码”，而是持续多年、高频参与。

## 8.5 涉及目录分布

按展开后的改动路径出现次数做近似统计（注意：这是**路径出现频次**，不是精确 LOC 或 commit 数）：

- `colleague-fe`: `2932`
- `colleague-be`: `853`
- `colleague-agent`: `181`
- `package.json`: `124`
- `colleague-chat-extension`: `62`
- `docs`: `7`
- `README.md`: `6`
- `colleague-processes`: `1`

可见他的代码足迹高度集中在：

- `colleague-fe`
- `colleague-be`
- 后期的 `colleague-agent`

同时几乎没有在 `colleague-connect` 留下明显足迹。

## 8.6 贡献阶段划分

### 第一阶段：前端奠基（2022-08）

最早的 `initial project`、`feat: ui (WIP)`、`Home page`、`SignUp page`、`Dashboard`、`Plan`、`My Materials` 等提交，说明他直接参与了**最早期前端信息架构与页面骨架建立**。

这是非常强的“创始开发者”信号。

### 第二阶段：后端起盘与 ChatGPT/OpenAI 接入（2023-02 起）

`2023-02-14` 的 `feat: initial backend project.` 说明主后端也是由他开启的第一版脚手架之一。紧接着大量提交集中在：

- proxy chatgpt api
- chatgpt integrate
- openai integration

也就是说，他并不只是 FE 工程师，而是早期直接把 AI 能力接进主平台的人。

### 第三阶段：架构升级与前端演进（2023-09 起）

例如：

- 切换 webpack 到 vite
- plate/editor 相关升级
- routes 重构
- AIChat UI
- lesson plan upload / docx

这类提交更像“平台成熟期的核心维护者/架构演进者”，而不只是初创期搭脚手架。

### 第四阶段：Extension 项目起盘（2024-01）

`2024-01-26` 的 `feat: EDU-167 initial project` 直接创建了 `colleague-chat-extension` 的初始结构。说明他不仅参与主站，还实际起盘过独立浏览器插件项目。

### 第五阶段：Agent / Slides / AI Grading 深度参与（2025-2026）

2025-2026 的提交量非常大，主题集中在：

- AgentChat
- Slides generation
- image generation
- share document
- AI grading
- prompt / file handling / conversation response id

说明他在最近阶段仍然处于核心功能演进前线。

## 8.7 结论：他是否从一开始就参与创建了这个项目？

### 严格结论

**如果“从一开始”指“仓库的第一个提交作者”，答案是否定的。**

因为在我们排除 `colleague-pptist` 提交历史之后，最早的两个提交仍然是：

- `2022-08-01` Kevin He

而 `ocxers@gmail.com` 的首次出现是：

- `2022-08-02` Bruce Chi

### 工程意义上的结论

**如果“从一开始”指“在当前 Colleague 主体应用真正成型的起步阶段就深度参与”，答案是肯定的。**

原因很强：

- 他在仓库启动后的次日就出现
- 第一个实质性应用骨架就是他提交的
- 前端初代结构由他直接搭起
- 后端初代结构也由他发起
- 后续又起盘了 extension
- 长期持续参与到 2026 年

### 我更准确的判断

`ocxers@gmail.com` **不是 git 仓库的字面创建者，但几乎可以确定是当前 Colleague 主体项目的最早期建设者之一，而且是核心建设者。**

如果要给面试/交接语境下一个简洁说法，我会写成：

> `ocxers@gmail.com` 不是仓库第一位提交者，但在当前 Colleague 主体项目真正开始成型的第一时间就参与了建设，先后主导或深度参与了前端初始搭建、后端起盘、浏览器插件起盘，以及后续 Agent/Slides/AI Grading 等核心功能演进，可以视为该项目最早期、最核心的一线贡献者之一。

## 9. 对后续阅读者最有价值的学习路径

如果未来要把这份文档给其他合作程序员，我建议按下面顺序学习，而不是一上来全仓库扫目录。

### 第一步：先建立平台地图

先读：

- 根 `package.json`
- 根 `README.md`
- 本文档

目标是先回答这几个问题：

- 哪些项目是核心？
- 哪些项目是配套？
- 服务之间怎么通信？
- 本地调试需要启动哪些进程？

### 第二步：先吃透 `colleague-fe`

先读：

- `src/index.tsx`
- `src/App.tsx`
- `src/root.tsx`
- `src/routes.ts`
- `src/store.ts`

原因：

- 前端是平台能力暴露最完整的地图
- 从页面路由最容易反推业务域

### 第三步：再读 `colleague-be`

先读：

- `src/app.ts`
- `src/routes/index.ts`
- `src/graphql/*`
- `src/models/UserModel.ts`
- `src/models/LessonPlanModel.ts`

目标是理解：

- 数据到底在哪里
- GraphQL 和 REST 哪些各自负责什么
- Redis / BullMQ / Socket.IO 在哪里接入

### 第四步：补 Slides 微前端

再读：

- `colleague-fe/src/microApp/MicroAppSlides.tsx`
- `colleague-pptist/src/main.ts`
- `colleague-pptist/src/event/eventBus.ts`

目标是理解宿主与微应用的边界。

### 第五步：补 Agent 与离线服务

最后读：

- `colleague-be/src/services/AgentJobQueueService.ts`
- `colleague-agent/src/agent/run.ts`
- `colleague-processes/src/index.ts`
- `colleague-connect/src/main/syncWorker.ts`

这样就能把在线交互、异步任务、外部集成三条线串起来。

## 10. 我认为这个仓库最值得注意的几个风险点

### 10.1 项目边界已经不算清爽

核心平台、微前端、Agent、插件、同步服务、离线批处理都在一个仓库下，但规范和脚本没有完全统一。对协作有利，但也会逐步抬高维护成本。

### 10.2 文档漂移已经发生

README、脚本、命名之间存在明显历史残留。新人如果只看文档，很容易得到错误结论。

### 10.3 ES 作为主数据层带来高灵活度，也带来模型治理压力

这种做法可以快速做搜索、聚合、过滤、权限裁剪，但也意味着：

- schema 演进靠 mapping 管理
- 数据一致性治理难度更高
- 业务模型与索引模型容易混合

### 10.4 前端技术栈过宽

React + MUI + Tailwind + Radix + Plate + Slate + Monaco + Excalidraw + Qiankun + Remotion 全在同一个前端宇宙里，协作时需要更强的约束，否则会继续扩散。

## 11. 最后结论

`colleague-core` 不是一个“整洁、统一、单技术栈”的教科书式 monorepo，而是一个**真实商业产品长期演进后的工程集合体**。它的价值恰恰在于真实：

- 你能看到平台如何从前端起步，逐步长出后端、AI、Slides、Agent、插件、外部集成和批处理能力。
- 你也能看到真实项目常见的问题：技术栈增宽、命名残留、文档漂移、脚本不一致、边界逐渐模糊。

如果你的目标是“全面细致地了解这个项目，并深入学习它”，那最重要的不是死记依赖名，而是抓住这三条主线：

1. `colleague-fe` 如何把复杂业务域组织成一个平台前端
2. `colleague-be` 如何用 ES + Redis + GraphQL/REST/Socket 承接平台核心能力
3. 微前端 / Agent / Connect / Processes / Extension 这些外围子系统如何围绕核心平台协同

而关于 `ocxers@gmail.com`：

**我的最终判断是：他不是仓库第一位提交者，但他几乎可以确定是当前 Colleague 主体项目从最早阶段就深度参与建设的核心开发者之一。**
