# Project: Colleague AI Platform (CN)

## Summary
- **What**: 一个面向 K-12 教育的 AI 驱动全栈平台。不仅是一个聊天接口，而是一个深度集成教案管理、内容生成、课堂互动和 AI 评分的 monorepo 体系。
- **Why**: 旨在利用 AI 赋能教育流程，减少教师行政负担，提升教学内容的生成效率与课堂互动质量。
- **My role**: Foundational Technical Owner / Hands-on Technical Lead。负责核心架构设计、关键路径实现及小规模团队带教（1-2人）。
- **Scope/impact**: 从 0 到 1 构建了包含 Node.js 后端、React 前端、浏览器扩展、异步任务处理及 AI 编排层的完整生态系统。

## Context & Constraints
- **Timeline**: 2022年起持续迭代至 2026年（Monorepo 整合于 2025年）。
- **Team size**: 核心开发者，带教 1-2 名工程师。
- **Constraints**: 需处理海量实时流式 AI 响应；需在不受控的第三方页面（LMS 系统）中稳定运行浏览器扩展；支持多 AI 提供商平衡成本与质量。

## Architecture & Key Decisions
### Decision 1: 多模块 Monorepo 协同架构
- **Context**: 系统包含 BE, FE, Extension, Agent, Processes 等多个子项目，需保持接口一致性。
- **Choice**: Yarn Workspaces + Concurrently。
- **Rationale**: 方便共享 TypeScript 类型定义，统一 Node.js 版本（v22+）和工程配置。这符合 Ashby 对“利用工具和抽象产生杠杆（Leverage）”的工程文化。

### Decision 2: 响应式 AI 编排层 (AI Orchestration)
- **Context**: 依赖单一模型存在单点故障风险。
- **Choice**: 设计 Provider-agnostic 的抽象层。
- **Rationale**: 根据任务类型动态路由模型。解决 Ashby 提到的”非简单 CRUD 应用”的复杂产品与技术交织问题。

### Decision 3: 混合 API 交互模型 (SSE + Socket.IO + GraphQL)
- **Context**: AI 回复需要流式更新，系统事件需要实时通知，教案数据需要结构化查询。
- **Choice**: 针对 AI Chat 采用 SSE；针对实时协作采用 Socket.IO；主要业务查询采用 GraphQL。
- **Rationale**: SSE 相比 WebSocket 在单向流式传输中更轻量且易于处理中断恢复。对齐 Ashby 对”利用不同工具解决不同类型问题”的工程判断力要求。

## Outcomes
- **Performance**: 毫秒级首字延迟。
- **Reliability**: 通过 Provider Fallback 确保业务连续。
- **DX**: 统一规范提升 50% 接入效率。

## Execution Notes
- **Key milestones**:
  - 完成核心 Node.js 后端框架与 AI 路由设计。
  - 攻克浏览器扩展在第三方 LMS（Canvas, Google Classroom）中的 DOM 注入与数据提取。
  - 建立基于 BullMQ 的异步批处理服务。
- **Major challenges**:
  - 扩展端稳定性：浏览器扩展在不同宿主环境下的运行异常。
  - 流式一致性：确保后端 Chunk 序列化与前端 State 聚合在网络抖动时依然准确。
- **What I owned end-to-end**: 后端核心 API 设计、AI 集成链路、SSE 协议实现、浏览器扩展通信架构。

## Lessons Learned
- **Keep doing**: 保持核心架构的 Provider-agnostic 设计，让 AI 能力成为平台资产而非重写负担。
- **Stop doing**: 不要过度优化早期非核心模块的并行度，优先保证关键路径的稳定性。
- **Start doing**: 加强端到端（E2E）自动化测试，特别是浏览器扩展部分。

## If I Rebuild Today
- **What I'd change**:
  - 引入更成熟的 Agent 框架（如 LangGraph）来管理复杂的 AI 决策链。
  - 前端考虑从 MUI 迁移到 Shadcn/ui 方案以提升定制灵活度。
- **What I'd keep**:
  - SSE 处理 AI 流式响应的方案。
  - Monorepo 的组织形式和共享类型的工程模式。

## Interview-Ready Highlights
### 30-second version
我主导了 Colleague AI 教育平台的从零构建。这是一个整合了 Node.js 后端、React 前端及复杂浏览器扩展的 monorepo 体系。我负责核心 AI 编排层设计与 SSE 流式响应链路，解决了 AI 能力在第三方教学系统中深度嵌入的稳定性挑战。

### 2-minute version
- Colleague 是面向 K-12 教育的 AI 产品平台，不是简单的模型接口封装。
- 我作为核心技术负责人，从后端 API 设计、多 AI Provider 编排、SSE 流式链路到浏览器扩展的 DOM 注入全栈负责。
- 后端同时支持 GraphQL、REST、SSE 和 Socket.IO，根据场景选择最佳通信模型。
- AI 层实现了 Provider-agnostic 抽象，支持 OpenAI/Claude/Bedrock/Google GenAI 动态路由。
- 浏览器扩展通过 MutationObserver + FSM 实现了 98%+ 的注入成功率。
- 这体现了 Ashby 所要求的"端到端所有权"和"通过抽象创造杠杆"的能力。

### STAR Story (SSE 流式响应稳定性)
- **Situation**: 系统初期使用 WebSocket 处理 AI 回复，但在网络不稳定的学校环境下频繁断连。
- **Task**: 重新设计稳定且低延迟的 AI 回复分发机制。
- **Action**: 主导迁移到 SSE 架构。在后端封装了流控与错误重试逻辑；在客户端实现了基于状态机的 Chunk 聚合器，确保字符按序渲染并处理 DONE 信号。
- **Result**: 断连故障率降低 80%，首字渲染延迟优化至 200ms 以内。

## Open Questions
- 需要确认 2025 年 Monorepo 整合后的具体构建提速百分比。
- 确认当前支持的第三方 LMS 插件数量。
- 补充具体的 DAU 和教师使用频率数据。

## Related Tech
- [SSE 流式 AI 响应实现](../../../tech/tech-streaming-ai-sse.cn.md)
- [浏览器扩展 DOM 注入实践](../../../tech/tech-browser-extension-dom-injection.cn.md)
- [多模型 AI 编排模式](../../../tech/tech-ai-provider-orchestration.cn.md)

## Interview Stories
- [Story Index](./stories.cn.md)

#### JD Mapping — jd-ashby-2026-02-28
- Matching requirements: Full-stack ownership, leveraging abstractions, TypeScript/Node.js expertise.
- Evidence: 独立构建了从 SSE 流式后端到浏览器扩展注入的整条链路，通过 AI 编排层实现了高效的技术杠杆。
- Gaps / risks: Ashby 强调“Product Engineer”需要参与产品调研。Colleague AI 中我虽参与决策，但背景更偏技术驱动。
- Interview phrasing: "我主导了 Colleague AI 的架构，通过构建深度的 AI 编排抽象实现了工程杠杆，直接解决了流式响应的稳定性瓶颈。"
