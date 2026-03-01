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

### Story 3: 多 AI 供应商编排与热切换系统 (System Design / Architecture)

**30-Second Pitch:**
在 Colleague AI 中，我设计并实现了多 AI 供应商编排系统，支持 6+ 供应商。通过多层优先级解析引擎（消息类型 > 用户 > 角色 > 组织 > 默认）、双 Map O(1) 查找、内存缓存 + Redis Pub/Sub 跨实例失效，实现了配置变更后秒级全集群同步和按功能粒度的供应商分配。

**STAR Detail:**
- **Situation**: 不同功能场景对模型能力要求不同，不同客户对供应商有合规偏好，成本控制需要灵活的额度管理。硬编码的供应商切换无法满足多维度需求。
- **Task**: 设计可配置、可热切换、多维度供应商选择的编排系统，确保多实例环境下配置一致性。
- **Action**:
  - 设计 5 层优先级链：消息类型 > 环境变量 > 用户级 > 角色级 > 组织级 > 全局默认。
  - 双 Map 索引（按名称 + 按模型名）实现 O(1) 查找。
  - 5 分钟 TTL 内存缓存 + Redis Pub/Sub 跨实例失效。
  - 三层 Credit 额度体系（daily/monthly/extra）+ SSE `LIMIT_REACHED` 限流。
  - API Key 通过 `apiKeyEnvName` 间接引用环境变量，不落库。
- **Result**: 6+ 供应商按功能/组织/用户灵活分配，配置变更秒级同步，三层额度支撑数百机构的差异化成本管理。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, System Architecture, Leveraging Abstractions.
- **Evidence**: 设计了完整的供应商编排系统，从优先级解析到缓存失效到用量控制，体现了对复杂系统的全局把控。
- **Interview phrasing**: "I designed a multi-provider AI orchestration system with a 5-layer priority resolution engine, O(1) lookups via dual-map indexing, and cross-instance cache invalidation via Redis Pub/Sub—enabling per-function, per-org provider allocation with sub-second config sync."

### Story 4: 三通道实时通信架构设计 (Architecture / System Design)

**30-Second Pitch:**
在 Colleague AI 中，我设计了 Socket.IO + GraphQL Subscriptions + SSE 的三通道实时通信架构。三通道共享同一 HTTP 服务器，通过 URL 路径分离 WebSocket upgrade，结合 Redis Adapter 多实例广播和批量通知节流。

**STAR Detail:**
- **Situation**: 平台同时需要系统通知、结构化数据订阅、AI 流式响应三种实时能力。单一 WebSocket 通道承载所有场景导致协议复杂、消息类型互相干扰。
- **Task**: 在同一 Express HTTP 服务器上实现三种实时通道共存，并确保多实例下消息一致性。
- **Action**:
  - Socket.IO（`/colleague/`）处理系统事件 + Agent，graphql-ws（`/graphql/ws`）处理数据订阅，SSE 处理 AI 流式响应。
  - HTTP `upgrade` 事件按路径分发，graphql-ws 使用 `noServer` 模式。
  - Socket.IO 通过 Redis Adapter 跨实例广播。
  - 批量通知每 100 人一批 + `setImmediate` 让出事件循环。
  - 基于 email 的 Room 架构实现精准消息投递。
- **Result**: 三通道职责清晰，多实例消息一致，批量推送不阻塞主线程，支撑数千用户同时在线。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, System Architecture, Performance Awareness.
- **Evidence**: 设计了三通道共存的实时架构，处理了 WebSocket 升级路由、跨实例广播、事件循环保护等工程细节。
- **Interview phrasing**: "I designed a tri-channel real-time architecture—Socket.IO for system events, graphql-ws for subscriptions, SSE for AI streaming—sharing one HTTP server with path-based upgrade routing and Redis-backed cross-instance broadcast."

### Story 5: Claude Agent SDK 自主教育内容生成系统 (AI Engineering / Innovation)

**30-Second Pitch:**
在 Colleague AI 中，我构建了基于 Claude Agent SDK 的自主内容生成系统。通过 BullMQ 任务队列、YAML 注册表配置化路由、工作区隔离、Skill 懒加载，并解决了 SDK 进程退出误报等生产关键问题，将任务成功率从 ~85% 提升至 97%+。

**STAR Detail:**
- **Situation**: 教育平台需要 AI 自主完成幻灯片制作、报告生成、课程规划等多步骤任务，传统单轮对话无法胜任。
- **Task**: 构建生产级 Agent 执行系统，支持高并发、配置化路由、工作区隔离和稳定错误处理。
- **Action**:
  - Agent 作为独立微服务通过 BullMQ `agentJobQueue` 消费任务，并发度 50。
  - `AgentRegistry` 通过 YAML 配置定义 triggers/toolset/skills/prompt，按 payload 自动路由。
  - PreToolUse hook 实现 Skill 懒加载，通过 `loadedSkillSet` 防重复。
  - 维护 `receivedResult` 标志区分进程退出误报与真实失败。
  - `queryWithRetry` 指数退避重试（3 次，1s-30s）。
- **Result**: Agent 系统稳定生成 PPTX/HTML/课程计划，任务成功率 97%+。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, Innovation, End-to-end Ownership.
- **Evidence**: 从零构建了 Agent 执行系统的完整链路——任务队列、配置路由、工作区管理、错误处理——展现了对新技术的快速落地能力。
- **Interview phrasing**: "I built the autonomous AI content generation system using Claude Agent SDK, implementing BullMQ-driven task processing with YAML-based agent routing, workspace isolation, and production-hardened error handling—improving task success rates from 85% to 97%."

### Story 6: Elasticsearch 作为主数据库的架构实践 (Architecture Decision / Trade-offs)

**30-Second Pitch:**
在 Colleague AI 中，Elasticsearch 被用作唯一主数据存储，承载 29+ Model、41 个索引。我实现了软删除、应用层级联操作、PIT 深度分页、多策略全文搜索等关键能力，系统性应对了无事务和最终一致性的挑战。

**STAR Detail:**
- **Situation**: 教育 AI 平台核心需求——全文搜索、聚合分析、灵活 schema——是 ES 的强项。团队选择 ES 作为唯一存储以避免双数据源同步复杂度。
- **Task**: 在 ES 作为主库的约束下，实现完整的业务数据管理——CRUD、搜索、聚合、分页、数据完整性。
- **Action**:
  - `ESHelpers` 封装标准 CRUD，每个 Model 遵循统一模式。
  - 软删除（`deleted: true`）+ 查询层统一过滤。
  - 应用层 try-catch 级联操作，接受部分失败 + 日志追踪。
  - `Point-in-Time` + `search_after` 突破万条分页限制。
  - 多策略搜索：term(boost 8) > match_phrase(10) > fuzzy(3) > wildcard(1)。
- **Result**: 29+ Model 统一存储，全文搜索 < 50ms，聚合 < 200ms，支撑平台从 0 到数万用户增长。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, Trade-off Analysis, Pragmatism.
- **Evidence**: 在非常规架构下系统性补偿缺失的关系数据库能力，展现了对架构 trade-off 的深刻理解和务实的工程态度。
- **Interview phrasing**: "I operated Elasticsearch as the sole primary database for 29+ models, implementing application-level cascading, PIT-based deep pagination, and multi-strategy search—systematically compensating for the lack of ACID transactions while leveraging ES's native search and aggregation strengths."

### Story 7: 微前端 + 跨框架幻灯片编辑器集成 (Frontend Architecture / Integration)

**30-Second Pitch:**
在 Colleague AI 中，我参与了将 Vue 3 幻灯片编辑器（PPTist）通过 Qiankun 微前端嵌入 React 主应用的工作。解决了跨框架通信、路由冲突、样式隔离、双构建工具版本共存等挑战。

**STAR Detail:**
- **Situation**: 平台需要幻灯片编辑器，开源 PPTist（Vue 3 + ProseMirror）功能完善，但主应用是 React 技术栈，重写成本过高。
- **Task**: 将 Vue 3 编辑器作为微前端子应用嵌入 React 主应用，确保功能独立性和体验一致性。
- **Action**:
  - `vite-plugin-qiankun` 注册 Vue 子应用，React 主应用按路由加载。
  - Vue Router 和 React Router 配置独立 `base` 路径避免冲突。
  - Qiankun 样式隔离 + CSS Modules 防止全局样式污染。
  - 通过 Qiankun `props` + EventBus 实现跨框架状态同步。
  - 主应用 Vite 7 与子应用 Vite 5 分别配置构建优化。
- **Result**: 幻灯片编辑器无缝嵌入，教师直接在平台内创建编辑 PPTX 课件，支持导入/导出 PowerPoint。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Frontend Architecture, Pragmatic Decision-making, Integration.
- **Evidence**: 在务实评估后选择微前端而非重写，成功集成了跨技术栈的复杂组件，展现了 ROI 导向的工程决策能力。
- **Interview phrasing**: "I integrated a Vue 3 slide editor into our React app via Qiankun micro-frontend, solving cross-framework communication, routing conflicts, and style isolation—a pragmatic decision that saved 3-6 months of rewrite effort."

### Story 8: 33+ 插件富文本编辑器深度定制 (Frontend Engineering / Product)

**30-Second Pitch:**
在 Colleague AI 中，我深度定制了基于 Plate（Slate.js）的富文本编辑器，在 33 个官方插件基础上自研了 LaTeX 公式、Excalidraw 白板、交互式图表、行内视频等教育专用插件，并集成 AI 工具栏和 DOCX 双向转换。

**STAR Detail:**
- **Situation**: 教育课程计划需要数学公式、白板绘图、交互式图表、视频嵌入、Word 导入导出等能力，远超普通富文本编辑器。
- **Task**: 基于 Plate 构建面向教育场景的富文本编辑系统，支持多种专业内容类型和 AI 辅助编辑。
- **Action**:
  - 按 5 大类组织 33 个官方插件：节点类型 → 标记类型 → 块样式 → 功能性 → 协作序列化。
  - 自研 `createLatexPlugin`（MathJax 渲染）、`createExcalidrawPlugin`、`createInteractiveChartPlugin`（ECharts）、`createInlineVideoPlugin`。
  - AI 工具栏：选中文本触发 AI 改写/翻译/扩展，结果直接写回编辑器。
  - `plate-serializer-docx` + `mammoth-plus` 实现 DOCX 双向转换。
  - 锁定 v23.7.0 避免 breaking change，修复 DnD bug、React 18 NodeId 重复、中文输入光标跳动。
- **Result**: 编辑器成为平台核心创作工具，教师在一个编辑器中完成含公式、图表、白板、视频的综合课件。

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Frontend Engineering, Product Sense, Technical Depth.
- **Evidence**: 在复杂的插件架构上进行深度定制，自研教育领域专用插件，展现了前端工程深度和产品理解力。
- **Interview phrasing**: "I customized a Plate/Slate rich-text editor with 33+ plugins and 4 custom education plugins—LaTeX, Excalidraw, interactive charts, and inline video—plus AI-powered editing and DOCX serialization, making it the core authoring tool for the platform."
