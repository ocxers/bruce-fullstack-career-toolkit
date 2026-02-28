# Colleague Project First-Person Technical Showcase

This document is a first-person technical showcase of the Colleague project.

Use it when I want to explain:
- what I built
- how I designed the system
- where my technical depth shows up
- how I acted as a technical lead

## 中文版

### 1. 60-90 秒第一人称技术介绍

我主导搭建了 Colleague 这个教育 AI 平台的核心工程体系。对我来说，这个项目最有代表性的地方，不是某一个页面或者某一个接口，而是我把后端、前端、浏览器扩展、AI 基础设施、实时通信和异步处理这些能力整合成了一个可持续演进的产品平台。

我做的事情既包括核心架构设计，也包括关键路径代码实现。后端我主要用 Node.js 和 TypeScript 构建 API、流式 AI 响应链路、实时通信和多 AI provider 集成；前端和扩展端我负责把这些能力真正落地到用户工作流里，比如聊天、内容生成、AI grading 和第三方页面嵌入。我在这个项目里的角色本质上是一个非常 hands-on 的 technical lead，我不仅写代码，也负责关键技术决策、方案拆解、代码评审、带教以及跨功能推进。

### 2. 2-3 分钟第一人称技术讲述

我把 Colleague 当成一个真正的 AI product platform 来做，而不是一个简单接大模型接口的应用。这个项目是一个 monorepo，里面有 Node.js + TypeScript 后端、React 前端、浏览器扩展、slides editor、独立的 processes service，还有 agent service。我的目标不是做几个零散功能，而是把 AI chat、lesson planning、content generation、AI grading、课堂交互和实时能力都整合进一个统一的平台里。

从系统设计角度，我重点做了几件事。第一，我把后端做成一个既支持 GraphQL、又支持 REST 风格接口、同时还能处理 SSE 流式响应和 WebSocket/Socket.IO 实时消息的系统。第二，我没有把 AI 层做成单一模型绑定，而是设计成多 provider 路由，可以接 OpenAI、Anthropic Claude、AWS Bedrock、Google GenAI，并且根据不同场景决定 prompt、tool 和模型。第三，我把浏览器扩展做成真正能嵌入第三方页面的产品能力，而不是一个简单 popup，它需要处理 background script、content script、runtime messaging、DOM 注入、PDF 内容提取、流式消息消费和页面变化监控。

我在这个项目里并不是只负责局部实现。我负责很多核心边界定义，比如系统模块如何拆分、实时链路如何组织、扩展端如何和后端交互、AI provider 如何抽象、以及哪些任务应该走同步请求，哪些任务应该进入异步队列。我也做 code review、技术拆解和小范围 mentoring。虽然我正式带人的规模不大，但我的工作方式一直更接近 technical lead，而不是单纯的 IC。

### 3. 我怎么定义这个项目

- 我把它定义为一个教育场景下的 AI 平台，而不是单点功能产品。
- 我做的是平台型工程，不只是页面开发或者接口开发。
- 我负责的是从用户入口到后端能力再到 AI provider 的完整链路。
- 我更看重系统是否可扩展、是否能承载更多场景，而不是只看某个版本能不能先跑起来。

### 4. 我构建了哪些核心技术模块

#### Monorepo 与系统分层

我把整个项目组织成一个 monorepo，里面包含多个可独立演进的模块，包括：

- `colleague-be`：后端核心服务
- `colleague-fe`：Web 前端
- `colleague-chat-extension`：浏览器扩展
- `colleague-pptist`：slides / presentation 编辑器
- `colleague-processes`：异步和批处理服务
- `colleague-agent`：agent service

我喜欢这种结构，因为它让我可以在多个系统表面之间保持一致的工程方式，同时又保留清晰边界。对于一个快速迭代、跨端能力很多的产品来说，这比完全分散的 repo 结构更适合持续演化。

#### Backend 平台

我在后端上做的核心事情包括：

- 用 Node.js 和 TypeScript 搭建核心服务
- 组织 Express 5、Apollo Server、GraphQL 和中间件体系
- 同时支持 GraphQL、REST 风格接口、SSE streaming 和 WebSocket/Socket.IO
- 把认证、配置注入、上传、健康检查、订阅、AI 聊天和实时消息放进统一的服务框架里
- 处理 Redis、Elasticsearch、BullMQ、Stripe、AWS 等外围能力的集成

我比较重视后端不是“功能堆砌”，而是接口和通信模型的清晰性。不同场景下我会刻意区分什么适合 request-response，什么适合 streaming，什么适合 realtime，什么应该走后台异步队列。

#### Web 前端

我在前端层主要不是做单一页面，而是做承接复杂 AI workflow 的产品界面。我会用 React、TypeScript、Apollo Client、Redux Toolkit、MUI、Radix UI 和其他富交互组件体系，把 AI chat、内容编辑、生成式工作流、状态同步和复杂交互体验组织起来。

从我的视角看，前端的难点不是把页面画出来，而是把复杂系统行为稳定地表达给用户。尤其是当后端存在 streaming、realtime 和长链路 AI 处理的时候，前端状态管理、加载反馈和交互一致性就会非常关键。

#### 浏览器扩展

浏览器扩展是我认为这个项目里非常能体现技术能力的一部分，因为它处在一个我并不完全控制的宿主环境里。我要处理：

- background script 和 content script 的分工
- runtime messaging
- 第三方页面 DOM 注入
- MutationObserver 监听页面变化
- PDF 或文本内容提取
- 与后端 AI 服务之间的流式通信
- 在真实页面中触发 grading、chat 和内容增强流程

这类系统的挑战不是“能不能写出来”，而是“能不能在复杂、不稳定、变化中的页面环境里长期稳定工作”。我在这里做的工作很适合体现 cross-browser 和 cross-platform integration 的经验。

#### AI 基础设施

我没有把 AI 接入做成最简单的单 provider SDK 包装。我做的是一个面向产品场景的 AI orchestration layer。这里包括：

- 多 provider 集成
- 多模型选择
- 动态 prompt 策略
- tool calling
- 根据 user role、organization、conversation type、message type 等信息做 provider 和 tool 控制
- streaming output 的处理

我更看重 AI 这一层的工程化，而不是模型名字本身。真正困难的是把 AI 能力变成平台能力，并且可以随着产品演进继续扩展。

#### Realtime 与异步处理

我把系统里的通信和执行模型拆得比较明确：

- 需要实时增量输出的场景，我用 SSE
- 需要长连接和事件推送的场景，我用 WebSocket 或 Socket.IO
- 需要后台处理的场景，我用 BullMQ、Redis、process service、cron 或 agent service

我不喜欢把所有问题都塞到一种模式里。对我来说，架构设计的关键之一就是：根据场景选择合适的处理方式，而不是根据自己熟悉的库去套。

### 5. 我在架构设计和关键技术决策中的作用

我在这个项目里最大的价值，不只是实现，而是做出了很多系统级决策。

例如：

- 我决定系统要支持多种 API 交互方式，而不是只押注单一 GraphQL 或单一 REST
- 我决定 AI 能力要抽象成 provider-aware 的能力层，而不是把某个模型写死在业务流里
- 我决定浏览器扩展不能只做 popup，而要真正进入用户所在的工作页面
- 我决定实时链路和异步链路要分开设计，避免把整个系统做成一条难以维护的同步链
- 我决定在快速迭代时仍然保留比较清晰的模块边界，不让复杂度失控

我做这些决策的时候，通常会同时考虑四件事：

- 用户体验
- 研发效率
- 系统可扩展性
- 长期维护成本

我不认为技术决策只是选一个框架。我更在意这些决策是否能让团队后面继续走得动。

### 6. 我如何体现 technical lead，而不只是写代码

我对 technical lead 的理解，不是“少写代码、多开会”，而是保持 hands-on 的同时，承担更高层次的技术责任。在这个项目里，我的 lead 作用主要体现在：

- 我定义了关键模块的边界和交互方式
- 我负责关键路径代码，而不是只接边缘任务
- 我会把复杂需求拆成可执行的技术方案
- 我会在产品、设计和工程之间对齐风险、范围和实现路径
- 我会做 code review，确保关键代码质量和一致性
- 我带教过工程师，帮助他们理解方案、拆解任务、完成实现
- 我会在功能推进时平衡短期交付和长期系统健康

对我来说，lead 不是 title，而是你是否能在复杂度上升的时候，让系统和团队都保持可前进状态。

### 7. 我认为这个项目里最值得讲的技术难点

#### 难点 1：流式 AI 响应的端到端稳定性

我处理的不是一次性返回完整答案的简单接口，而是 streaming AI response。这里真正困难的是整条链路：

- provider 如何输出 chunk
- 后端如何把 chunk 组织成稳定的 SSE 流
- 前端或扩展端如何增量消费
- UI 如何在 streaming 过程中保持状态正确
- 中断、异常、DONE 信号如何处理

我把这个问题当成数据流和状态一致性问题来解决，而不是单纯地“读一下流”。

#### 难点 2：浏览器扩展运行在不受控环境里

扩展不是跑在自己的 React app 里，而是嵌入到真实第三方页面中。页面结构可能变、iframe 可能影响访问、PDF 和文本的来源也不同。所以我必须设计：

- 更稳健的页面定位方式
- 重试和 fallback 机制
- runtime messaging 协议
- 内容提取的多路径策略
- 页面变化监听

这部分非常考验工程的鲁棒性。

#### 难点 3：多 AI provider 的工程抽象

真正的难点从来不是“接一个 SDK”，而是如何让多个 provider 能在产品系统里长期共存。我要解决的问题包括：

- 如何做 provider routing
- 如何控制不同场景下的 prompt 和 tool
- 如何处理不同模型的能力差异
- 如何让业务层不被某一个 provider 深度绑定

我希望 AI 能力成为平台资产，而不是未来的重写负担。

#### 难点 4：实时系统和异步系统并存时的边界设计

我不认为所有任务都应该实时完成。有些任务就是应该异步化，有些场景就是适合 streaming，有些事件就是更适合 socket。我在这个项目里做的一个重要工作，就是区分这些路径，而不是把所有调用都堆到统一模式中。

#### 难点 5：在快速交付中控制系统复杂度

平台型项目最容易出问题的地方，是每加一个功能，整个系统就更乱一点。我比较有意识地去控制这一点。我会尽量让能力层次清楚、边界清楚、入口清楚，这样系统增长时不会很快失控。

### 8. 技术栈全景

#### 核心语言与运行时

- JavaScript
- TypeScript
- Node.js 22+

#### 后端

- Express 5
- Apollo Server
- GraphQL
- GraphQL subscriptions
- REST 风格接口
- SSE streaming
- Socket.IO
- Redis
- `@socket.io/redis-adapter`
- Elasticsearch
- BullMQ
- JWT
- OAuth / SSO 相关集成
- Stripe
- Multer
- Sharp
- AWS SDK
- S3
- SES
- Secrets Manager
- AWS Bedrock

#### AI 与模型集成

- OpenAI SDK
- Anthropic SDK
- Claude Agent SDK
- Google GenAI
- AWS Bedrock Runtime
- provider routing
- prompt orchestration
- tool calling
- streaming AI integration

#### Web 前端

- React 18
- TypeScript
- Vite
- Apollo Client
- Redux Toolkit
- MUI
- Radix UI
- Slate / Plate editor ecosystem
- Monaco Editor
- Excalidraw
- Mermaid
- Remotion
- Framer Motion
- Socket.IO Client
- Zod
- Vitest
- Playwright

#### 浏览器扩展

- Preact
- `@preact/compat`
- webextension-polyfill
- background scripts
- content scripts
- runtime messaging
- DOM APIs
- MutationObserver
- PDF.js
- screenshot utilities
- SSE parsing

#### 工程化与质量

- Yarn 4
- npm scripts
- monorepo workflow
- ESLint
- Prettier
- Husky
- lint-staged
- TypeScript type checking
- GraphQL code generation
- tsx
- esbuild
- Vite
- chokidar

#### 异步服务

- BullMQ workers
- Puppeteer
- node-cron
- process service
- agent service

### 9. 我希望面试官从这个项目里看到什么

如果我要用一句话总结，我希望面试官看到的是：我不是只会在既有框架里写功能的人，我更擅长把一个复杂问题拆成系统、把系统做成产品、再把产品做成可持续演进的平台。

我希望他们看到：

- 我能做复杂 Node.js / TypeScript 系统
- 我能处理 streaming、realtime、async 并存的架构
- 我能把 AI integration 做到产品级
- 我能做跨端能力，尤其是浏览器扩展这类复杂环境
- 我有 technical lead 的工作方式，不只是强 IC

## English Version

### 1. 60-90 Second First-Person Technical Intro

I led the build-out of the core engineering system behind Colleague, an AI-powered education platform. What makes this project important to me is not one isolated feature, but the fact that I brought together backend services, frontend applications, browser extension workflows, AI infrastructure, realtime communication, and async processing into a platform that could keep evolving.

My work covered both architecture and implementation. On the backend, I used Node.js and TypeScript to build APIs, streaming AI response pipelines, realtime communication, and multi-provider AI integrations. On the frontend and extension side, I focused on turning those capabilities into real user workflows such as chat, content generation, AI grading, and embedded experiences inside third-party pages. My role on this project was deeply hands-on. I wrote critical code, made key architectural decisions, reviewed code, mentored engineers, and helped drive execution across functions.

### 2. 2-3 Minute First-Person Technical Story

I approached Colleague as an AI product platform rather than a thin application on top of a model API. The system was organized as a monorepo with a Node.js and TypeScript backend, a React frontend, a browser extension, a slides editor, a separate processes service, and an agent service. My goal was to unify AI chat, lesson planning, content generation, AI grading, classroom workflows, and realtime capabilities into one coherent platform.

From a systems perspective, I focused on a few major areas. First, I built the backend to support GraphQL, REST-style endpoints, SSE streaming, and WebSocket or Socket.IO realtime communication instead of forcing every workflow through one pattern. Second, I treated the AI layer as a multi-provider orchestration system rather than a hardcoded single-model integration. That meant supporting OpenAI, Anthropic Claude, AWS Bedrock, and Google GenAI while controlling prompts, tools, and model selection based on workflow context. Third, I treated the browser extension as a real product surface. It had to handle background scripts, content scripts, runtime messaging, DOM injection, PDF or text extraction, streaming updates, and unstable page environments.

My role was not limited to feature implementation. I defined module boundaries, communication models, extension-to-backend interaction patterns, AI provider abstractions, and the separation between synchronous and asynchronous execution. I also reviewed code, broke complex work down into implementable paths, and mentored engineers. Even though my formal people-management scope has been relatively small, the way I operate is clearly closer to a technical lead than to a purely individual contributor role.

### 3. How I Define This Project

- I see it as an AI platform for education rather than a narrow feature product.
- I built platform-level engineering, not just UI screens or isolated endpoints.
- I worked across the full path from user-facing workflows to backend systems to AI providers.
- I optimized for extensibility and long-term system health, not just short-term delivery.

### 4. What I Built Across the System

#### Monorepo and System Organization

I organized the platform as a monorepo with multiple modules that could evolve independently:

- `colleague-be` for the backend core
- `colleague-fe` for the web frontend
- `colleague-chat-extension` for the browser extension
- `colleague-pptist` for slides and presentation editing
- `colleague-processes` for asynchronous and batch processing
- `colleague-agent` for agent-oriented workflows

I like this setup because it gives me consistency across multiple product surfaces while still allowing explicit technical boundaries. For a product that spans backend systems, web applications, extensions, and background services, that matters a lot.

#### Backend Platform

On the backend, I focused on:

- building the core service in Node.js and TypeScript
- organizing Express 5, Apollo Server, GraphQL, and middleware layers
- supporting GraphQL, REST-style APIs, SSE streaming, and WebSocket or Socket.IO
- integrating authentication, config injection, uploads, health checks, AI chat, realtime messaging, and subscriptions into one service framework
- connecting Redis, Elasticsearch, BullMQ, Stripe, AWS services, and other platform dependencies

What matters most to me here is not just that the backend has many features, but that the communication models remain intentional. I separate synchronous APIs, streaming flows, realtime channels, and async workloads instead of letting them collapse into one messy pattern.

#### Web Frontend

On the frontend side, I focused on building interfaces that could actually support complex AI workflows. I used React, TypeScript, Apollo Client, Redux Toolkit, MUI, Radix UI, and related tooling to build product surfaces around chat, content creation, generation workflows, synchronized state, and advanced interactions.

To me, the frontend challenge is not just rendering UI. It is about making complicated system behavior feel understandable and stable to users, especially when the backend is streaming data or coordinating long-running AI operations.

#### Browser Extension

The browser extension is one of the strongest parts of the technical story because it runs inside environments I do not fully control. I had to handle:

- background and content script boundaries
- runtime messaging
- DOM injection into third-party pages
- MutationObserver-based page change detection
- PDF and text extraction
- streaming communication with backend AI services
- real user workflows such as grading and contextual AI assistance

This kind of system is hard because reliability matters more than novelty. It has to survive page structure changes, embedded contexts, and inconsistent environments.

#### AI Infrastructure

I did not treat AI integration as a thin wrapper around a single provider SDK. I built it more like a product-facing orchestration layer. That included:

- multi-provider integration
- multi-model selection
- dynamic prompt strategies
- tool calling
- provider and tool control based on role, organization, conversation type, and message context
- streaming output handling

What I care about here is turning AI capability into platform capability, not just getting one model call to work.

#### Realtime and Async Systems

I was deliberate about separating communication and execution patterns:

- I used SSE where incremental streaming output made sense
- I used WebSocket or Socket.IO where long-lived interactive channels made sense
- I used BullMQ, Redis, process services, cron, or agent services where background execution made sense

I do not like forcing every workflow into the same abstraction. Good architecture is often about choosing the right model for the job.

### 5. My Role in Architecture and Technical Decisions

The biggest value I added was not just writing code. It was making system-level decisions that allowed the platform to grow.

For example:

- I decided the system should support multiple API interaction patterns rather than relying on only GraphQL or only REST
- I decided AI capabilities should live behind a provider-aware abstraction instead of being tightly coupled to one model vendor
- I decided the browser extension should integrate directly into real working pages rather than stay limited to a lightweight popup experience
- I decided realtime paths and async paths should be designed separately so the system would remain understandable
- I decided to protect module boundaries even while moving quickly

When I make these decisions, I usually weigh four things at the same time:

- user experience
- development speed
- extensibility
- long-term maintenance cost

That is how I think about architecture. It is not only about choosing tools. It is about preserving the ability to keep shipping without letting complexity take over.

### 6. How I Acted as a Technical Lead

My idea of technical leadership is not writing less code. It is staying close to the code while taking responsibility for the shape and direction of the system.

In this project, that meant:

- defining module boundaries and interaction patterns
- owning critical implementation paths rather than only peripheral tasks
- breaking complicated requirements down into implementable technical plans
- aligning product, design, and engineering around risks and trade-offs
- reviewing code and raising the technical bar on important paths
- mentoring engineers through design and implementation
- balancing fast delivery against long-term system health

To me, technical leadership is visible when complexity rises and I can still keep both the system and the execution path clear.

### 7. The Engineering Challenges I Would Highlight

#### Challenge 1: End-to-End Reliability for Streaming AI Responses

I was not dealing with simple one-shot AI responses. I had to make streaming responses work reliably end to end:

- the provider emits chunks
- the backend turns them into a clean SSE stream
- the frontend or extension consumes them incrementally
- the UI stays consistent while the response is still arriving
- interruption, errors, and completion signals are handled correctly

I treated this as a data flow and state management problem, not just a transport problem.

#### Challenge 2: Running a Browser Extension in Uncontrolled Environments

The extension did not run in a clean application shell. It ran inside live third-party pages. That meant I had to design:

- resilient page targeting
- retry and fallback strategies
- messaging protocols between extension layers
- multiple content extraction paths
- change detection for unstable DOM environments

That is a strong example of engineering for robustness.

#### Challenge 3: Abstracting Multiple AI Providers

The real challenge was never just calling an SDK. The challenge was making multiple providers coexist in a product system over time. I had to solve:

- provider routing
- prompt and tool control per workflow
- differences in model behavior and capability
- decoupling business logic from any single provider

My goal was to make AI a platform asset instead of a future rewrite problem.

#### Challenge 4: Designing the Boundary Between Realtime and Async Execution

I do not believe all tasks should be realtime. Some workflows clearly belong in background processing, some are best handled through streaming, and some need true socket-based interactivity. A meaningful part of my work was separating those paths instead of collapsing them into one model.

#### Challenge 5: Controlling Complexity While Shipping Fast

Platform projects become fragile when every new feature increases coupling. I spent a lot of time keeping the structure understandable, keeping layers separated, and making sure new capabilities did not immediately turn into long-term maintenance debt.

### 8. Technology Stack Overview

#### Core Language and Runtime

- JavaScript
- TypeScript
- Node.js 22+

#### Backend

- Express 5
- Apollo Server
- GraphQL
- GraphQL subscriptions
- REST-style APIs
- SSE streaming
- Socket.IO
- Redis
- `@socket.io/redis-adapter`
- Elasticsearch
- BullMQ
- JWT
- OAuth and SSO-related integrations
- Stripe
- Multer
- Sharp
- AWS SDK
- S3
- SES
- Secrets Manager
- AWS Bedrock

#### AI and Model Integrations

- OpenAI SDK
- Anthropic SDK
- Claude Agent SDK
- Google GenAI
- AWS Bedrock Runtime
- provider routing
- prompt orchestration
- tool calling
- streaming AI integration

#### Web Frontend

- React 18
- TypeScript
- Vite
- Apollo Client
- Redux Toolkit
- MUI
- Radix UI
- Slate / Plate editor tooling
- Monaco Editor
- Excalidraw
- Mermaid
- Remotion
- Framer Motion
- Socket.IO Client
- Zod
- Vitest
- Playwright

#### Browser Extension

- Preact
- `@preact/compat`
- webextension-polyfill
- background scripts
- content scripts
- runtime messaging
- DOM APIs
- MutationObserver
- PDF.js
- screenshot utilities
- SSE parsing

#### Engineering Workflow and Quality

- Yarn 4
- npm scripts
- monorepo workflow
- ESLint
- Prettier
- Husky
- lint-staged
- TypeScript type checking
- GraphQL code generation
- tsx
- esbuild
- Vite
- chokidar

#### Async and Supporting Services

- BullMQ workers
- Puppeteer
- node-cron
- process service
- agent service

### 9. What I Want Interviewers to See From This Project

If I had to summarize it in one sentence, I want interviewers to see that I do not just add features inside an existing system. I am strongest when I can turn a complicated problem into a system, turn that system into a product, and turn that product into something that can keep evolving.

I want them to see that:

- I can build complex Node.js and TypeScript systems
- I can design architectures that combine streaming, realtime, and async workflows
- I can turn AI integration into product-grade platform capability
- I can work across backend, frontend, and browser-extension surfaces
- I operate like a technical lead, not just a strong IC

## Repository Anchors

- Monorepo and system structure: `README.md`, `package.json`
- Backend composition: `colleague-be/src/app.ts`
- Streaming AI workflow: `colleague-be/src/controllers/chatFunctions/chatV2.ts`
- Extension streaming integration: `colleague-chat-extension/src/background/fetchAIData.ts`
- Extension conversation state: `colleague-chat-extension/src/model/Conversation.ts`
- LMS grading integration: `colleague-chat-extension/src/content-script/AiGrading/InstructureGrading.tsx`
- Realtime socket system: `colleague-be/src/socket/socket.ts`
- Agent queue layer: `colleague-agent/src/service/agentMessageQueue.ts`
