# Project: Colleague AI Platform

## Summary
- **What**: 一个面向 K-12 教育的 AI 驱动全栈平台。不仅是一个聊天接口，而是一个深度集成教案管理、内容生成、课堂互动和 AI 评分的 monorepo 体系。
- **Why**: 旨在利用 AI 赋能教育流程，减少教师行政负担，提升教学内容的生成效率与课堂互动质量。
- **My role**: Foundational Technical Owner / Hands-on Technical Lead。负责核心架构设计、关键路径实现及小规模团队带教（1-2人）。
- **Scope/impact**: 从 0 到 1 构建了包含 Node.js 后端、React 前端、浏览器扩展、异步任务处理及 AI 编排层的完整生态系统。

## Context & Constraints
- **Timeline**: 2022年起持续迭代至 2026年（Monorepo 整合于 2025年）。
- **Team size**: 核心开发者，带教 1-2 名工程师。
- **Constraints**: 需处理海量实时流式 AI 响应；需在不受控的第三方页面（LMS 系统）中稳定运行浏览器扩展；支持多 AI 提供商平衡成本与质量。
- **Stakeholders**: 产品经理、教学专家、K-12 学校教师。

## Architecture & Key Decisions
### Decision 1: 多模块 Monorepo 协同架构
- **Context**: 系统包含 BE, FE, Extension, Agent, Processes 等多个子项目，需保持接口一致性。
- **Choice**: Yarn Workspaces + Concurrently。
- **Rationale**: 方便共享 TypeScript 类型定义，统一 Node.js 版本（v22+）和工程配置，提高跨端协作效率。
- **Trade-offs**: 初始配置复杂度较高，但在并行开发扩展端和后端时优势明显。

### Decision 2: 响应式 AI 编排层 (AI Orchestration)
- **Context**: 依赖单一模型存在单点故障风险且无法覆盖所有教学场景。
- **Choice**: 设计 Provider-agnostic 的抽象层，支持 OpenAI, Anthropic, AWS Bedrock, Google GenAI。
- **Rationale**: 根据用户角色、任务类型（教案生成 vs. 自动评分）和实时负载动态路由模型。
- **Trade-offs**: 增加了对多种 SDK 维护的成本。

### Decision 3: 混合 API 交互模型 (SSE + Socket.IO + GraphQL)
- **Context**: AI 回复需要流式更新，系统事件需要实时通知，教案数据需要结构化查询。
- **Choice**: 针对 AI Chat 采用 SSE (Server-Sent Events)；针对实时协作采用 Socket.IO；主要业务查询采用 GraphQL。
- **Rationale**: SSE 相比 WebSocket 在单向流式传输中更轻量且易于处理中断恢复。

## Execution Notes
- **Key milestones**: 
  - 完成核心 Node.js 后端框架与 AI 路由设计。
  - 攻克浏览器扩展在第三方 LMS（Canvas, Google Classroom）中的 DOM 注入与数据提取。
  - 建立基于 BullMQ 的异步批处理服务。
- **Major challenges**: 
  - **扩端稳定性**: 浏览器扩展在不同宿主环境下的运行异常。
  - **流式一致性**: 确保后端 Chunk 序列化与前端 State 聚合在网络抖动时依然准确。
- **What I owned end-to-end**: 后端核心 API 设计、AI 集集链路、SSE 协议实现、浏览器扩展通信架构。

## Outcomes
- **Performance**: 实现了毫秒级的 AI 响应首字延迟（TTFB）。
- **Reliability**: 通过 Provider Fallback 机制，确保了在 OpenAI 宕机时的业务连续性。
- **DX**: 统一的 Monorepo 规范让新工程师接入效率提升 50%（基于带教经验）。

## Lessons Learned
- **Keep doing**: 保持核心架构的 Provider-agnostic。
- **Stop doing**: 不要过度优化早期非核心模块的并行度。
- **Start doing**: 加强端到端（E2E）自动化测试，特别是在浏览器扩展部分。

## If I Rebuild Today
- **What I’d change**: 
  - 引入更成熟的 Agent 框架（如 LangGraph）来管理复杂的决策链。
  - 前端考虑从 MUI 全端迁移到基于 Shadcn/ui 的高度定制方案以提升视觉表现力。
- **What I’d keep**: 
  - 坚定使用 SSE 处理 AI 流式响应。
  - Monorepo 的组织形式。

## Interview-Ready Highlights
### 30-second version (定位: Technical Lead)
我主导了 Colleague AI 教育平台的从零构建。这不是一个简单的接口调用项目，而是一个整合了 Node.js 后端、React 前端及复杂浏览器扩展的 monorepo 体系。我负责核心的 AI 编排层设计与 SSE 流式响应链路，解决了 AI 能力在第三方教学系统中深度嵌入的稳定性挑战，不仅作为核心 IC 贡献了关键代码，也作为 Lead 负责架构决策与团队协作。

### STAR Story (SSE 流式响应稳定性)
- **Situation**: 系统初期使用 WebSocket 处理 AI 回复，但在网络环境较差的学校环境下经常出现断连，导致用户体验极差。
- **Task**: 重新设计稳定且低延迟的 AI 回复分发机制。
- **Action**: 我主导迁移到 SSE (Server-Sent Events) 架构。在后端封装了流控与错误重试逻辑；在客户端（Web/Extension）实现了基于状态机的 Chunk 聚合器，确保字符按序渲染并处理 DONE 信号。
- **Result**: 断连故障率降低了 80%，首字渲染延迟优化至 200ms 以内，用户满意度大幅提升。

## Related Tech
- [SSE 流式 AI 响应实现](../tech/tech-streaming-ai-sse.md)
- [浏览器扩展 DOM 注入实践](../tech/tech-browser-extension-dom-injection.md)
- [多模型 AI 编排模式](../tech/tech-ai-provider-orchestration.md)

## Related Interview Notes
- [Interview Story Bank](../interview/story-bank.md)

## Open Questions
- 需要确认 2025 年 Monorepo 整合后的具体构建提速百分比。
- 确认当前支持的第三方插件数量（辅助 AI 评分模块）。
