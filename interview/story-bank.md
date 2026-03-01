# Interview Story Bank

## Project: Colleague AI

### Story 1: 复杂宿主环境下的浏览器扩展稳定性 (Technical Lead / Problem Solving)

**30-Second Pitch:**
在 Colleague AI 项目中，我解决了浏览器扩展在第三方 LMS（如 Canvas）中由于 DOM 动态变化导致的渲染失效问题。通过引入 `MutationObserver` 结合状态机管理的注入策略，我将扩展的挂载成功率从 65% 提升到了 98% 以上，确保了 AI 评分工具在教师工作流中的稳定性。

**STAR Detail:**
- **Situation**: 我们的浏览器扩展需要嵌入到第三方教育平台的作业详情页。由于这些平台多为单页应用（SPA），页面局部刷新频繁，且 DOM 结构经常变动，导致扩展的辅助按钮经常消失或挂载错位。
- **Task**: 作为 Technical Lead，我需要设计一套鲁棒的 DOM 注入机制，适应多变的宿主环境。
- **Action**:
  1. **主动监听机制**: 废弃了定时轮询方案，引入 `MutationObserver` 深度监听目标容器的变化。
  2. **锚点特征提取**: 设计了一套基于文本特征和邻近节点的“多重锚点”算法，而非单纯依赖不稳定的 CSS Class。
  3. **状态机控制**: 引入有限状态机来管理注入逻辑（Searching -> Injecting -> Mounted -> Validating），防止重复注入和死循环。
  4. **带教**: 制定了注入逻辑的单元测试规范，指导后续同事在适配新网站时遵循此模式。
- **Result**: 扩展的交互故障率大幅下降，支撑了 10+ 个不同教学平台的无缝嵌入，用户反馈“AI 评分建议”始终触手可及。

**Metrics & Trade-offs:**
- **Metrics**: 注入成功率 98%+，渲染延迟 < 300ms。
- **Trade-offs**: 增加了一定的内存开销用于监听 DOM，但通过有条件的监听范围限制（Targeted subtree）控制在可接受水平。

**Learning:**
在处理不受控的第三方环境时，防御性编程和基于特征的动态匹配比硬编码的选择器更可靠。

---

### Story 2: SSE 流式 AI 响应架构迁移 (Architecture / Problem Solving)

**30-Second Pitch:**
在 Colleague AI 中，我主导了从 WebSocket 到 SSE 的流式响应架构迁移。通过在后端实现流控与错误重试逻辑、在客户端构建基于状态机的 Chunk 聚合器，将断连故障率降低 80%，首字渲染延迟优化至 200ms 以内。

**STAR Detail:**
- **Situation**: 系统初期使用 WebSocket 处理 AI 回复，但在网络环境较差的学校场景下频繁断连，教师使用 AI 辅助时经常看到回复中途消失，体验极差。
- **Task**: 重新设计一套稳定、低延迟的 AI 回复分发机制，确保在不稳定网络下也能可靠工作。
- **Action**:
  1. **技术选型分析**: 对比了 SSE vs WebSocket vs Long Polling 的 trade-off，选择 SSE 作为 AI 流式输出的传输层——单向推送场景下 SSE 更轻量、支持原生自动重连。
  2. **后端统一封装**: 封装了标准 SSE 响应格式，实现了流控（backpressure）、心跳保活和错误传播逻辑。
  3. **客户端状态机聚合器**: 在 Web 和扩展端实现了基于 FSM 的 Chunk 聚合器，管理 Connecting → Streaming → Done/Error 状态，确保断点续传和错误恢复。
  4. **Nginx 配置优化**: 配置 `X-Accel-Buffering: no` 禁用代理缓冲，解决了事件被批量发送导致的延迟问题。
- **Result**: 断连故障率降低 80%，首字渲染延迟（TTFB）从秒级优化至 200ms 以内，教师反馈"AI 回复终于不会中途断掉了"。

**Metrics & Trade-offs:**
- **Metrics**: 断连率 -80%，TTFB < 200ms，SSE 连接成功率 99%+。
- **Trade-offs**: SSE 是单向的，不适合客户端主动推送的场景（实时协作仍使用 Socket.IO）。但对 AI 流式输出这个核心场景，SSE 的轻量和原生重连优势远大于劣势。

**Learning:**
技术选型不应追求"最强大"的方案，而是选择最适合具体场景的方案。SSE 看似比 WebSocket "低级"，但在单向流式推送场景下反而更可靠、更易维护。

---

### Story 3: 多 AI 供应商编排与热切换系统 (System Design / Architecture)

**30-Second Pitch:**
在 Colleague AI 中，我设计并实现了一套多 AI 供应商编排系统，支持 OpenAI、Claude、Gemini、AWS Bedrock 等 6+ 供应商。通过多层优先级解析引擎（消息类型 > 用户 > 角色 > 组织 > 默认）、双 Map O(1) 查找、内存缓存 + Redis Pub/Sub 跨实例失效机制，实现了配置变更后秒级全集群同步，供应商按功能粒度灵活分配。

**STAR Detail:**
- **Situation**: 教育 SaaS 平台需要集成多家 AI 供应商——不同功能场景（聊天、图表生成、情感检测、Agent 推理）对模型能力要求不同；不同客户组织对供应商有合规偏好；成本控制需要灵活的额度管理。初期硬编码的供应商切换方式无法满足这些多维度需求。
- **Task**: 设计一套可配置、可热切换、支持多维度（功能/用户/角色/组织）供应商选择的编排系统，并确保多实例部署环境下的配置一致性。
- **Action**:
  1. **多层优先级解析引擎**: 设计了 5 层优先级链——消息类型特定配置 > 环境变量回退 > 用户级 > 角色级 > 组织级 > 全局默认，每层有明确的覆盖语义。
  2. **双 Map O(1) 查找**: 通过 `aiProvidersMap`（按名称）和 `aiProvidersByModel`（按模型名）双索引，将供应商配置查找从遍历数组降低到常量时间。
  3. **缓存与跨实例失效**: 5 分钟 TTL 内存缓存配合 Redis Pub/Sub 通知机制，配置更新时本地缓存失效 + 广播通知其他实例同步失效。
  4. **三层 Credit 额度体系**: 设计了 daily/monthly/extra 三层额度，日额度自动恢复、溢出部分扣月度、月度耗尽扣管理员分配的额外额度，通过 SSE `LIMIT_REACHED` 事件 + Socket.IO 通知双通道反馈用户。
  5. **安全的密钥管理**: API Key 通过 `apiKeyEnvName` 间接引用环境变量，供应商配置中不包含敏感信息，防止配置数据泄露。
- **Result**: 支持 6+ 供应商按功能/组织/用户灵活分配，配置变更后多实例秒级同步，三层额度体系支撑了数百个教育机构的差异化成本管理。

**Metrics & Trade-offs:**
- **Metrics**: 供应商查找 O(1)，缓存命中率 95%+，配置同步延迟 < 5s。
- **Trade-offs**: 多层优先级增加了调试复杂度（某个用户为什么用了某个供应商？），通过 logging 每次解析的决策路径来缓解。5 分钟缓存 TTL 意味着极端情况下配置变更可能有 5 分钟的"幽灵期"，但实际场景中 Pub/Sub 几乎做到秒级失效。

**Learning:**
系统设计中"可观测性"和"可调试性"与功能同等重要。配置驱动的系统如果不提供清晰的决策追踪，运维成本会远超开发成本。

---

### Story 4: 三通道实时通信架构设计 (Architecture / System Design)

**30-Second Pitch:**
在 Colleague AI 中，我设计了 Socket.IO + GraphQL Subscriptions + SSE 的三通道实时通信架构。三个通道共享同一 HTTP 服务器，通过 URL 路径分离 WebSocket upgrade 请求，结合 Redis Adapter 实现多实例消息广播，以及批量通知节流机制避免事件循环阻塞。

**STAR Detail:**
- **Situation**: 教育平台同时需要三种实时能力——系统通知（账号状态变更、用量限制）、结构化数据订阅（课堂信息更新）、AI 流式响应。初期尝试用单一 WebSocket 通道承载所有场景，导致协议设计复杂、不同消息类型相互干扰、且 SSE 场景无法利用原生自动重连。
- **Task**: 在同一个 Express HTTP 服务器上实现三种实时通道共存，并确保多实例部署下的消息一致性。
- **Action**:
  1. **通道职责分离**: Socket.IO（`/colleague/`）处理系统事件和 Agent 交互，graphql-ws（`/graphql/ws`）处理结构化数据订阅，SSE（`/api/ai/chat/v2`）处理 AI 流式响应。
  2. **WebSocket upgrade 路由**: 监听 HTTP `upgrade` 事件，按路径分发——`/graphql/ws` 路径交由 graphql-ws 的 `noServer` 模式处理，`/colleague/` 路径由 Socket.IO 自动接管。
  3. **Redis Adapter 跨实例广播**: Socket.IO 通过 `@socket.io/redis-adapter` 实现 Pub/Sub 跨实例消息广播，独立创建 pub/sub 双客户端避免阻塞。
  4. **批量消息节流**: 向大量用户推送通知时，每 100 人一批，批间通过 `setImmediate` 让出事件循环，防止数千条消息阻塞 Node.js 主线程。
  5. **基于 Email 的 Room 架构**: Socket.IO 使用用户 email 作为 Room 标识，实现精准的单用户消息投递，避免全量广播的性能浪费。
- **Result**: 三种实时通道职责清晰互不干扰，多实例下消息一致，批量推送不阻塞主线程，支撑了同时在线的数千名教师和学生的实时交互。

**Metrics & Trade-offs:**
- **Metrics**: 消息投递延迟 < 100ms，Socket.IO 心跳 25s / 超时 60s，批量推送吞吐 1000+/s。
- **Trade-offs**: 三通道增加了运维复杂度（需分别监控），且 `transports: ['websocket']` 禁用了 Socket.IO 的长轮询降级，在某些学校代理环境下可能需要额外的网络配置。

**Learning:**
不同的实时通信场景有不同的最优协议。强行用一个通道解决所有问题，最终会导致协议设计的"万能膏药"效应——什么都能做，但什么都做不好。

---

### Story 5: Claude Agent SDK 自主教育内容生成系统 (AI Engineering / Innovation)

**30-Second Pitch:**
在 Colleague AI 中，我构建了基于 Claude Agent SDK 的自主教育内容生成系统。通过 BullMQ 任务队列驱动 Agent 执行，YAML 注册表实现配置化任务路由，工作区隔离保障安全，Skill 懒加载优化启动性能，并解决了 SDK 子进程退出误报等生产环境关键问题。

**STAR Detail:**
- **Situation**: 教育平台需要 AI 自主完成复杂的内容创作——幻灯片制作、报告生成、课程规划等任务，需要多步骤推理、文件读写、工具调用。传统的单轮 AI 对话无法胜任，需要一个 Agent 框架让 AI 像开发者一样自主迭代工作。
- **Task**: 构建一套生产级的 Agent 执行系统，支持高并发任务处理、配置化路由、工作区隔离和稳定的错误处理。
- **Action**:
  1. **BullMQ 任务队列集成**: 将 Agent 作为独立微服务（`colleague-agent`），通过 Redis Streams 驱动的 `agentJobQueue` 消费任务，并发度 50，支持高吞吐。
  2. **YAML 注册表路由**: 设计了 `AgentRegistry` 系统，通过 YAML 配置定义 Agent 的 triggers（匹配条件）、toolset（工具集）、skills（技能模块）、prompt（提示词模板），根据 payload 自动匹配合适的 Agent 配置。
  3. **Skill 懒加载**: 通过 PreToolUse hook 检测工具调用引用的技能，按需加载可选 Skill 到工作区，避免预加载所有 Skill 的启动开销，同时通过 `loadedSkillSet` 防止竞态导致的重复加载。
  4. **进程退出误报修复**: 发现 Claude Agent SDK 子进程在正常完成后可能以 code 1 退出。通过维护 `receivedResult` 标志，区分真实失败和正常退出后的清理错误，避免成功任务被误判为失败。
  5. **指数退避重试**: 实现 `queryWithRetry`——最多 3 次重试、初始 1 秒、最大 30 秒退避，提高瞬态错误下的任务成功率。
- **Result**: Agent 系统稳定支撑了教育内容的自动化生成，包括 PPTX 幻灯片、HTML 报告、课程计划等多种输出格式，任务成功率从 ~85% 提升至 97%+。

**Metrics & Trade-offs:**
- **Metrics**: 任务成功率 97%+，并发处理 50 任务，平均任务耗时 30-120s。
- **Trade-offs**: 每个 Agent 任务启动独立子进程，内存开销较大（需根据服务器资源调整并发度避免 OOM）。YAML 配置带来了灵活性但也增加了认知负担，通过完善的 workspace 日志系统缓解调试难度。

**Learning:**
生产环境中使用第三方 SDK 时，"信任但验证"是关键原则。SDK 的行为文档和实际行为之间总有差距，详细的日志和防御性的状态追踪是生产稳定性的基石。

---

### Story 6: Elasticsearch 作为主数据库的架构决策与实践 (Architecture Decision / Trade-offs)

**30-Second Pitch:**
在 Colleague AI 中，Elasticsearch 被用作唯一的主数据存储（而非仅作搜索引擎），承载了 29+ Model、41 个索引的全部业务数据。我在这一非常规架构上实现了软删除、级联操作、深度分页（PIT + search_after）、多策略全文搜索等关键能力，同时系统性地应对了无事务、最终一致性等挑战。

**STAR Detail:**
- **Situation**: 教育 AI 平台的核心需求包括对话内容全文搜索、课堂讨论聚合分析、课程计划灵活结构化存储。这些恰好是 Elasticsearch 的强项。团队选择了将 ES 作为唯一主存储，避免引入传统数据库 + ES 双写的同步复杂度。
- **Task**: 在 ES 作为主数据库的约束下，实现完整的业务数据管理能力——CRUD、搜索、聚合、分页、数据完整性。
- **Action**:
  1. **统一 CRUD 封装**: 在 `ESHelpers` 中封装标准化的增删改查方法，每个 Model 遵循一致的模式——`getById`（term query）、`add`（index API）、`update`（partial update）、`delete`（软删除标记）。
  2. **软删除策略**: 删除操作通过 `deleted: true` 标记实现，查询时统一附加 `must_not: [{ term: { deleted: true } }]` 过滤，保留数据审计和恢复能力。
  3. **应用层级联操作**: 由于 ES 没有事务和外键，删除 Classroom 时通过 try-catch 逐步级联删除关联的 Assignment 和 Submission，接受部分失败并通过日志追踪。
  4. **深度分页**: 使用 `Point-in-Time` + `search_after` API 替代传统的 `from + size` 分页，突破 10,000 条的默认限制，支持大数据量遍历。
  5. **多策略全文搜索**: 实现了精确匹配（term, boost 8）> 短语匹配（match_phrase, boost 10）> 模糊匹配（query_string ~2, boost 3）> 前缀通配（wildcard, boost 1）的多层搜索策略，确保搜索结果的相关性排序。
- **Result**: 29+ Model 统一存储在 ES 中，全文搜索和聚合分析开箱即用，避免了双数据源同步的复杂度，支撑了平台从 0 到数万用户的增长。

**Metrics & Trade-offs:**
- **Metrics**: 41 个索引，全文搜索响应 < 50ms，聚合查询 < 200ms。
- **Trade-offs**: 无 ACID 事务导致级联操作可能部分失败；`refresh: true` 保证即时可见但牺牲写入性能；软删除导致数据膨胀需定期清理；Mapping 创建后字段类型不可更改，要求前期设计谨慎。

**Learning:**
非常规的架构决策需要团队对其 trade-off 有清晰的认知。ES 作为主数据库在搜索密集型场景下优势明显，但需要在应用层系统性地补偿其缺失的关系数据库能力（事务、外键、严格一致性）。

---

### Story 7: 微前端 + 跨框架幻灯片编辑器集成 (Frontend Architecture / Integration)

**30-Second Pitch:**
在 Colleague AI 中，我参与了将基于 Vue 3 的幻灯片编辑器（PPTist）通过 Qiankun 微前端架构嵌入 React 主应用的工作。解决了跨框架通信、路由冲突、样式隔离、双构建工具版本（Vite 5/7）共存等核心挑战，实现了两个技术栈的无缝集成。

**STAR Detail:**
- **Situation**: 平台需要一个强大的幻灯片编辑器用于教育课件制作。开源项目 PPTist（Vue 3 + ProseMirror）功能完善，但主应用是 React 技术栈。直接重写成本过高，需要找到跨框架集成方案。
- **Task**: 将 Vue 3 的幻灯片编辑器作为微前端子应用嵌入 React 主应用，确保两个技术栈的功能独立性和用户体验一致性。
- **Action**:
  1. **Qiankun 微前端集成**: 使用 `vite-plugin-qiankun` 将 Vue 应用注册为子应用，通过 `registerMicroApps` 在 React 主应用中按路由加载。
  2. **路由隔离**: Vue Router 和 React Router 共存时配置独立的 `base` 路径（开发环境 `/`，生产环境 `/system/`），避免路由跳转冲突。
  3. **样式隔离**: 通过 Qiankun 的样式隔离机制和 CSS Modules 防止 Vue 子应用的全局 SCSS 污染 React 主应用的 Tailwind + Emotion 样式。
  4. **跨框架状态同步**: React 主应用通过 Qiankun `props` 向 Vue 子应用传递课程数据和用户上下文，Vue 应用的 6 个 Pinia store 管理内部状态，通过 EventBus 回传编辑结果。
  5. **双版本构建工具**: 主应用使用 Vite 7（从 CRA 迁移），子应用使用 Vite 5（与 PPTist 上游兼容），分别配置构建优化。
- **Result**: Vue 幻灯片编辑器无缝嵌入 React 主应用，教师可以直接在平台内创建和编辑 PPTX 课件，支持导入/导出 PowerPoint 格式。

**Metrics & Trade-offs:**
- **Metrics**: 子应用加载时间 < 2s，编辑器支持 50+ 幻灯片流畅编辑，PPTX 导入/导出完整度 90%+。
- **Trade-offs**: 微前端增加了构建和部署复杂度，两套框架的 bundle size 总计较大（~2MB gzip）。但相比重写编辑器的工程成本（估算 3-6 个月），微前端集成是明显更优的 ROI 选择。

**Learning:**
技术选型不应被"技术栈统一"的教条束缚。当有成熟的开源项目能显著降低开发成本时，通过微前端等集成方案引入不同技术栈，是一种务实的架构决策。

---

### Story 8: 33+ 插件富文本编辑器深度定制 (Frontend Engineering / Product)

**30-Second Pitch:**
在 Colleague AI 中，我深度定制了基于 Plate（Slate.js）的富文本编辑器系统。在 33 个官方插件基础上自研了 LaTeX 公式、Excalidraw 白板、交互式图表、行内视频等 4 个教育领域专用插件，并集成 AI 工具栏实现选中内容的 AI 改写/翻译/扩展，以及 DOCX 双向转换能力。

**STAR Detail:**
- **Situation**: 教育课程计划的编辑需求远超普通富文本——需要数学公式渲染、白板绘图、交互式图表、视频嵌入、Word 文档导入导出。现成的富文本编辑器无法满足这些垂直领域需求。
- **Task**: 基于 Plate 编辑器框架构建一个功能完整、面向教育场景的富文本编辑系统，支持多种专业内容类型和 AI 辅助编辑。
- **Action**:
  1. **插件架构设计**: 在 Plate 的 33 个官方插件基础上，按"节点类型 → 标记类型 → 块样式 → 功能性 → 协作序列化"5 大类组织插件，确保架构清晰可维护。
  2. **自研教育插件**: 开发了 `createLatexPlugin`（MathJax 实时渲染 + 浮动编辑面板）、`createExcalidrawPlugin`（白板嵌入）、`createInteractiveChartPlugin`（ECharts 图表）、`createInlineVideoPlugin`（行内视频）等专用插件。
  3. **AI 工具栏集成**: 实现浮动 AI 工具栏（`AiToolbar`），教师选中文本后可触发 AI 改写、翻译、扩展等操作，AI 结果直接替换或追加到编辑器内容中。
  4. **DOCX 序列化**: 集成 `plate-serializer-docx` + `mammoth-plus` 实现 Word 文档的双向转换，满足教师与学校行政系统对接的刚需。
  5. **性能与兼容处理**: 锁定 Plate v23.7.0 避免 v24 的 breaking change，修复 DnD Scroller bug（#2891），处理 React 18 StrictMode 下的 NodeId 重复生成，以及 Slate + 中文输入法的光标跳动问题。
- **Result**: 编辑器成为平台的核心创作工具，教师能在一个编辑器中完成包含公式、图表、白板、视频的综合课件制作，并导出为标准 Word 文档。

**Metrics & Trade-offs:**
- **Metrics**: 33+ 插件，4 个自研插件，支持 LaTeX/Excalidraw/ECharts/Video 四种专业内容类型。
- **Trade-offs**: 深度定制意味着升级 Plate 大版本的成本较高（v23 → v24 需要重写插件注册方式），因此选择了锁定版本 + 自行修复 bug 的策略。编辑器复杂度也带来了较陡的新人上手曲线。

**Learning:**
富文本编辑器是前端工程中复杂度最高的领域之一。选择模块化的插件架构（而非 monolithic 编辑器）是管理复杂度的关键——每个能力独立开发、测试、禁用，避免牵一发动全身。
