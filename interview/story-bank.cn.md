# Interview Story Bank (CN)

## Project: Colleague AI

### Story 1: 复杂宿主环境下的浏览器扩展稳定性 (Technical Lead)

**30-Second Pitch:**
在 Colleague AI 中，我通过引入 `MutationObserver` 结合有限状态机管理的注入策略，解决了扩展在第三方 LMS（如 Canvas）中由于页面局部刷新导致的渲染失效问题，将挂载成功率从 65% 提升至 98% 以上。这体现了我在 Ashby JD 中要求的“处理产品与技术模糊性”以及“端到端所有权”的能力。

**STAR Detail:**
- **Situation**: 第三方教育平台多为单页应用（SPA），DOM 频率变动导致扩展按钮经常丢失。
- **Task**: 设计一套鲁棒的跨端注入机制，确保 AI 助手始终可用。
- **Action**: 
  - 引入 `MutationObserver` 替代轮询。
  - 建立“多重锚点”特征提取算法。
  - 使用 FSM 管理注入生命周期。
- **Result**: 断连故障率下降 80%，支持 10+ 平台稳定运行。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Ownership, Product Ambiguity, Technical Design.
- **Evidence**: 独立负责了浏览器扩展从调研到实现的全过程（End-to-end project execution），解决了非标准环境下的高可靠性难题。
- **Interview phrasing**: "我主导了浏览器扩展的稳定性重构，通过 FSM 和异步 DOM 监控解决了第三方环境下的渲染冲突，直接对齐了 Ashby 对 Product Engineer 处理复杂交互的要求。"

### Story 2: SSE 流式 AI 响应架构迁移 (Architecture / Problem Solving)

**30-Second Pitch:**
在 Colleague AI 中，我主导了从 WebSocket 到 SSE 的流式响应架构迁移。通过在后端实现流控与错误重试逻辑、在客户端构建基于状态机的 Chunk 聚合器，将断连故障率降低 80%，首字渲染延迟优化至 200ms 以内。这体现了 Ashby 所要求的"选择正确技术方案解决实际问题"和"端到端所有权"的能力。

**STAR Detail:**
- **Situation**: 系统初期使用 WebSocket 处理 AI 回复，但在网络环境较差的学校场景下频繁断连，教师使用 AI 辅助时经常看到回复中途消失，体验极差。
- **Task**: 重新设计一套稳定、低延迟的 AI 回复分发机制，确保在不稳定网络下也能可靠工作。
- **Action**:
  - 分析了 SSE vs WebSocket vs Long Polling 的 trade-off，选择 SSE 作为 AI 流式输出的传输层。
  - 后端封装了统一的 SSE 响应格式，实现了流控（backpressure）、心跳保活和错误传播逻辑。
  - 客户端（Web + 扩展端）实现了基于 FSM 的 Chunk 聚合器，管理 Connecting → Streaming → Done/Error 状态。
  - 配置 Nginx 禁用代理缓冲（`X-Accel-Buffering: no`），解决了事件被批量发送的问题。
- **Result**: 断连故障率降低 80%，首字渲染延迟（TTFB）从秒级优化至 200ms 以内，教师反馈"AI 回复终于不会中途断掉了"。

**Metrics & Trade-offs:**
- **Metrics**: 断连率 -80%，TTFB < 200ms，SSE 连接成功率 99%+。
- **Trade-offs**: SSE 是单向的，不适合需要客户端主动推送的场景（实时协作仍使用 Socket.IO）。但对 AI 流式输出这个核心场景，SSE 的轻量和原生重连优势远大于劣势。

**Learning:**
技术选型不应追求"最强大"的方案，而是选择最适合具体场景的方案。SSE 看似比 WebSocket "低级"，但在单向流式推送场景下反而更可靠、更易维护。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, End-to-end Ownership, Leveraging Abstractions.
- **Evidence**: 独立分析、选型、实施并验证了整条流式链路的架构迁移，从后端到前端到运维配置全部覆盖。
- **Interview phrasing**: "I led the streaming architecture migration from WebSocket to SSE, designing the full pipeline from backend flow control to client-side state machine aggregation—reducing disconnection failures by 80%."
