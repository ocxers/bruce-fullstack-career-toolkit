# Interview Story Bank (EN)

## Project: Colleague AI

### Story 1: Browser Extension Stability in Hostile Environments (Technical Lead)

**30-Second Pitch:**
In Colleague AI, I addressed rendering failures in 3rd-party LMS (like Canvas) caused by partial page updates. By implementing a `MutationObserver` combined with a Finite State Machine (FSM) injection strategy, I improved mount success rates from 65% to over 98%. This highlights my ability to handle "product and technical ambiguity" and "end-to-end ownership" mentioned in Ashby’s JD.

**STAR Detail:**
- **Situation**: Hostile 3rd-party environments with frequent DOM changes caused extension UI loss.
- **Task**: Design a robust cross-platform injection mechanism to ensure AI assistant availability.
- **Action**:
  - Replaced polling with `MutationObserver`.
  - Built a "multi-anchor" feature extraction algorithm.
  - Managed injection lifecycle with an FSM (Searching -> Injecting -> Mounted).
- **Result**: Interaction failures dropped by 80%, supporting 10+ stable platform integrations.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Ownership, Product Ambiguity, Technical Design.
- **Evidence**: Owned the extension project from research to delivery, solving high-reliability challenges in non-standard environments.
- **Interview phrasing**: "I led the stability refactor for our extension, solving rendering conflicts in 3rd-party contexts via FSM and async DOM monitoring—directly mapping to Ashby’s expectation for Product Engineers to handle complex interactions."

### Story 2: SSE Streaming Architecture Migration (Architecture / Problem Solving)

**30-Second Pitch:**
In Colleague AI, I led the streaming architecture migration from WebSocket to SSE. By implementing backend flow control with error retry logic and building a client-side FSM-based chunk aggregator, I reduced disconnection failures by 80% and optimized first-token latency to under 200ms. This demonstrates Ashby’s expectations for "choosing the right technical approach" and "end-to-end ownership."

**STAR Detail:**
- **Situation**: The system initially used WebSocket for AI responses, but frequent disconnections in school environments with poor networks caused AI replies to disappear mid-stream, severely degrading teacher experience.
- **Task**: Redesign a stable, low-latency AI response delivery mechanism that works reliably under unstable networks.
- **Action**:
  - Analyzed trade-offs of SSE vs WebSocket vs Long Polling; chose SSE as the transport layer for AI streaming output.
  - Built unified SSE response format on the backend with flow control (backpressure), heartbeat keepalive, and error propagation.
  - Implemented FSM-based chunk aggregator on clients (Web + Extension) managing Connecting → Streaming → Done/Error states.
  - Configured Nginx to disable proxy buffering (`X-Accel-Buffering: no`), solving the event batching issue.
- **Result**: Disconnection failures dropped by 80%, first-token latency (TTFB) improved from seconds to under 200ms. Teacher feedback: "AI replies finally don’t cut out mid-response."

**Metrics & Trade-offs:**
- **Metrics**: Disconnection rate -80%, TTFB < 200ms, SSE connection success rate 99%+.
- **Trade-offs**: SSE is unidirectional, unsuitable for client-initiated push scenarios (real-time collaboration still uses Socket.IO). But for the core AI streaming use case, SSE’s lightweight nature and native reconnection far outweigh the limitations.

**Learning:**
Technology selection shouldn’t chase the "most powerful" option but the one best suited to the specific scenario. SSE may seem "lower-level" than WebSocket, but for unidirectional streaming push, it’s actually more reliable and maintainable.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, End-to-end Ownership, Leveraging Abstractions.
- **Evidence**: Independently analyzed, selected, implemented, and validated the full streaming pipeline architecture migration—covering backend, frontend, and operations configuration.
- **Interview phrasing**: "I led the streaming architecture migration from WebSocket to SSE, designing the full pipeline from backend flow control to client-side state machine aggregation—reducing disconnection failures by 80%."

### Story 3: Multi-AI Provider Orchestration with Hot-Switching (System Design / Architecture)

**30-Second Pitch:**
In Colleague AI, I designed a multi-AI provider orchestration system supporting 6+ providers (OpenAI, Claude, Gemini, AWS Bedrock, etc.). A 5-layer priority resolution engine (message type > user > role > org > default), dual-Map O(1) lookups, and in-memory cache with Redis Pub/Sub cross-instance invalidation enabled sub-second cluster-wide config sync and per-function provider allocation.

**STAR Detail:**
- **Situation**: Different AI features required different model capabilities; customers had compliance preferences for providers; cost control demanded flexible quota management. Hard-coded provider switching couldn't meet these multi-dimensional needs.
- **Task**: Design a configurable, hot-switchable provider selection system with multi-dimensional granularity and cross-instance consistency.
- **Action**:
  - Built a 5-layer priority chain: message type config > env var fallback > user-level > role-level > org-level > global default.
  - Dual Map indexing (by provider name + by model name) for O(1) config lookups.
  - 5-minute TTL in-memory cache + Redis Pub/Sub for cross-instance invalidation.
  - Three-tier credit system (daily/monthly/extra) with SSE `LIMIT_REACHED` throttling.
  - API keys referenced via `apiKeyEnvName` (env var indirection), never stored in config data.
- **Result**: 6+ providers flexibly allocated by function/org/user, config changes sync in seconds, three-tier credits support hundreds of education institutions with differentiated cost management.

**Metrics & Trade-offs:**
- **Metrics**: O(1) provider lookup, 95%+ cache hit rate, config sync latency < 5s.
- **Trade-offs**: Multi-layer priority increases debugging complexity (why did this user get this provider?), mitigated by logging the resolution decision path. 5-minute cache TTL means a theoretical "ghost period," but Pub/Sub achieves near-instant invalidation in practice.

**Learning:**
In system design, observability and debuggability are as important as functionality. Configuration-driven systems without clear decision tracing will have operational costs that far exceed development costs.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, System Architecture, Leveraging Abstractions.
- **Evidence**: Designed the complete provider orchestration system from priority resolution to cache invalidation to usage control, demonstrating holistic system thinking.
- **Interview phrasing**: "I designed a multi-provider AI orchestration system with a 5-layer priority resolution engine, O(1) lookups via dual-map indexing, and cross-instance cache invalidation via Redis Pub/Sub—enabling per-function, per-org provider allocation with sub-second config sync."

### Story 4: Tri-Channel Real-Time Communication Architecture (Architecture / System Design)

**30-Second Pitch:**
In Colleague AI, I designed a tri-channel real-time architecture: Socket.IO for system events, GraphQL Subscriptions (graphql-ws) for structured data, and SSE for AI streaming. All three share one HTTP server with path-based WebSocket upgrade routing, Redis Adapter for cross-instance broadcast, and batch notification throttling to protect the event loop.

**STAR Detail:**
- **Situation**: The platform needed three types of real-time capabilities—system notifications, structured data subscriptions, and AI streaming responses. A single WebSocket channel for everything led to complex protocols and message type interference.
- **Task**: Implement three real-time channels coexisting on one Express HTTP server with multi-instance message consistency.
- **Action**:
  - Socket.IO (`/colleague/`) for system events + Agent interactions, graphql-ws (`/graphql/ws`) for data subscriptions, SSE for AI streaming.
  - HTTP `upgrade` event routing by pathname; graphql-ws uses `noServer` mode to avoid conflict.
  - Socket.IO Redis Adapter with dedicated pub/sub clients for cross-instance broadcast.
  - Batch notification throttling: 100 users per batch with `setImmediate` yielding between batches.
  - Email-based Room architecture for precise per-user message delivery.
- **Result**: Three channels with clear separation of concerns, consistent cross-instance messaging, non-blocking batch notifications supporting thousands of concurrent teachers and students.

**Metrics & Trade-offs:**
- **Metrics**: Message delivery latency < 100ms, Socket.IO heartbeat 25s / timeout 60s, batch notification throughput 1000+/s.
- **Trade-offs**: Three channels increase operational complexity (separate monitoring needed). `transports: ['websocket']` disables Socket.IO's long-polling fallback, which may require network configuration in some school proxy environments.

**Learning:**
Different real-time communication scenarios have different optimal protocols. Forcing one channel to solve everything creates a "silver bullet" effect—it can do everything but does nothing well.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, System Architecture, Performance Awareness.
- **Evidence**: Designed a tri-channel coexistence architecture handling WebSocket upgrade routing, cross-instance broadcast, and event loop protection.
- **Interview phrasing**: "I designed a tri-channel real-time architecture—Socket.IO for system events, graphql-ws for subscriptions, SSE for AI streaming—sharing one HTTP server with path-based upgrade routing and Redis-backed cross-instance broadcast."

### Story 5: Claude Agent SDK Autonomous Content Generation System (AI Engineering / Innovation)

**30-Second Pitch:**
In Colleague AI, I built an autonomous educational content generation system using Claude Agent SDK. Through BullMQ task queue integration, YAML registry-based task routing, workspace isolation, Skill lazy-loading, and fixing SDK process exit false positives, I improved task success rates from ~85% to 97%+.

**STAR Detail:**
- **Situation**: The platform needed AI to autonomously complete complex content creation—slide decks, reports, lesson plans—requiring multi-step reasoning, file I/O, and tool calling. Traditional single-turn AI chat couldn't handle this.
- **Task**: Build a production-grade Agent execution system supporting high concurrency, configurable routing, workspace isolation, and robust error handling.
- **Action**:
  - Agent runs as an independent microservice (`colleague-agent`), consuming from BullMQ `agentJobQueue` with concurrency of 50.
  - `AgentRegistry` uses YAML configs defining triggers/toolset/skills/prompt; auto-matches the right Agent config by payload.
  - PreToolUse hooks detect referenced skills and lazy-load them, with `loadedSkillSet` preventing race-condition duplicates.
  - Maintained `receivedResult` flag to distinguish genuine failures from SDK process exit false positives (code 1 after successful completion).
  - `queryWithRetry` with exponential backoff (3 attempts, 1s-30s).
- **Result**: Agent system reliably generates PPTX slides, HTML reports, and lesson plans with 97%+ success rate.

**Metrics & Trade-offs:**
- **Metrics**: Task success rate 97%+, concurrent processing of 50 tasks, average task duration 30-120s.
- **Trade-offs**: Each Agent task spawns an independent subprocess with significant memory overhead (concurrency must be tuned to avoid OOM). YAML configs add flexibility but also cognitive load, mitigated by comprehensive workspace logging.

**Learning:**
When using third-party SDKs in production, "trust but verify" is the key principle. There's always a gap between SDK documentation and actual behavior—detailed logging and defensive state tracking are the foundation of production stability.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, Innovation, End-to-end Ownership.
- **Evidence**: Built the complete Agent execution pipeline from scratch—task queue, config routing, workspace management, error handling—demonstrating rapid adoption of cutting-edge AI tooling.
- **Interview phrasing**: "I built the autonomous AI content generation system using Claude Agent SDK, implementing BullMQ-driven task processing with YAML-based agent routing, workspace isolation, and production-hardened error handling—improving task success rates from 85% to 97%."

### Story 6: Elasticsearch as Primary Database — Architecture in Practice (Architecture Decision / Trade-offs)

**30-Second Pitch:**
In Colleague AI, Elasticsearch serves as the sole primary datastore (not just a search engine), housing 29+ models across 41 indices. I implemented soft deletes, application-level cascading, PIT-based deep pagination, and multi-strategy full-text search while systematically addressing the lack of ACID transactions and eventual consistency.

**STAR Detail:**
- **Situation**: The education AI platform's core needs—full-text search on conversation content, aggregation analytics on classroom discussions, flexible schema for lesson plans—are ES's strengths. The team chose ES as the sole store to avoid dual-datasource sync complexity.
- **Task**: Deliver complete business data management on ES: CRUD, search, aggregation, pagination, and data integrity.
- **Action**:
  - Standardized CRUD via `ESHelpers`: `getById` (term query), `add` (index API), `update` (partial update), `delete` (soft delete flag).
  - Soft delete via `deleted: true` marker with unified `must_not` filter on all queries.
  - Application-level cascading with try-catch for partial failure tolerance and log tracking.
  - `Point-in-Time` + `search_after` for deep pagination beyond the 10,000-document default limit.
  - Multi-strategy search: term (boost 8) > match_phrase (boost 10) > fuzzy query_string (boost 3) > wildcard (boost 1).
- **Result**: 29+ models unified in ES, full-text search < 50ms, aggregation < 200ms, supporting the platform's growth from zero to tens of thousands of users.

**Metrics & Trade-offs:**
- **Metrics**: 41 indices, full-text search response < 50ms, aggregation queries < 200ms.
- **Trade-offs**: No ACID transactions means cascading operations can partially fail; `refresh: true` ensures immediate visibility but costs write performance; soft deletes cause data bloat requiring periodic cleanup; field types are immutable after mapping creation, demanding careful upfront design.

**Learning:**
Unconventional architecture decisions require the team to have crystal-clear awareness of trade-offs. ES as a primary database excels in search-intensive scenarios, but you must systematically compensate for missing relational database capabilities at the application layer.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Technical Design, Trade-off Analysis, Pragmatism.
- **Evidence**: Systematically compensated for missing relational DB capabilities in an unconventional architecture, demonstrating deep understanding of architectural trade-offs and pragmatic engineering.
- **Interview phrasing**: "I operated Elasticsearch as the sole primary database for 29+ models, implementing application-level cascading, PIT-based deep pagination, and multi-strategy search—systematically compensating for the lack of ACID transactions while leveraging ES's native search and aggregation strengths."

### Story 7: Micro-Frontend Cross-Framework Slide Editor Integration (Frontend Architecture / Integration)

**30-Second Pitch:**
In Colleague AI, I worked on integrating a Vue 3 slide editor (PPTist) into the React main application via Qiankun micro-frontend architecture. Solved cross-framework communication, routing conflicts, style isolation, and dual build tool versions (Vite 5/7) coexistence.

**STAR Detail:**
- **Situation**: The platform needed a powerful slide editor for educational content creation. The open-source PPTist (Vue 3 + ProseMirror) was feature-complete, but the main app was React. A full rewrite would be prohibitively expensive.
- **Task**: Embed the Vue 3 editor as a micro-frontend sub-app in the React main app, ensuring functional independence and UX consistency.
- **Action**:
  - Registered the Vue app as a Qiankun sub-app via `vite-plugin-qiankun`; React host loads it by route.
  - Configured independent `base` paths for Vue Router and React Router to prevent routing conflicts.
  - Used Qiankun's style isolation + CSS Modules to prevent Vue's global SCSS from polluting React's Tailwind + Emotion styles.
  - Cross-framework state sync via Qiankun `props` (host → sub) + EventBus (sub → host).
  - Maintained separate build configurations for Vite 7 (main app) and Vite 5 (PPTist sub-app).
- **Result**: Slide editor seamlessly embedded in the React app. Teachers create and edit PPTX courseware directly within the platform with PowerPoint import/export support.

**Metrics & Trade-offs:**
- **Metrics**: Sub-app load time < 2s, smooth editing of 50+ slides, PPTX import/export fidelity 90%+.
- **Trade-offs**: Micro-frontend adds build/deploy complexity; two frameworks increase total bundle size (~2MB gzip). But compared to the rewrite cost (estimated 3-6 months), micro-frontend integration delivers clearly superior ROI.

**Learning:**
Technology decisions shouldn't be bound by the dogma of "stack uniformity." When a mature open-source project can significantly reduce development cost, integrating a different tech stack via micro-frontend is a pragmatic architectural decision.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Frontend Architecture, Pragmatic Decision-making, Integration.
- **Evidence**: Chose micro-frontend over rewrite after pragmatic ROI evaluation, successfully integrating a complex cross-stack component.
- **Interview phrasing**: "I integrated a Vue 3 slide editor into our React app via Qiankun micro-frontend, solving cross-framework communication, routing conflicts, and style isolation—a pragmatic decision that saved 3-6 months of rewrite effort."

### Story 8: Deep Customization of 33+ Plugin Rich Text Editor (Frontend Engineering / Product)

**30-Second Pitch:**
In Colleague AI, I deeply customized a Plate (Slate.js) rich text editor with 33 official plugins plus 4 custom education-specific plugins—LaTeX formulas, Excalidraw whiteboard, interactive charts, and inline video. Integrated an AI toolbar for in-context rewriting/translation/expansion and DOCX bidirectional conversion.

**STAR Detail:**
- **Situation**: Educational lesson plan editing requires math formulas, whiteboard drawing, interactive charts, video embedding, and Word document import/export—far beyond standard rich text editors.
- **Task**: Build a full-featured, education-oriented rich text editing system on Plate with multiple professional content types and AI-assisted editing.
- **Action**:
  - Organized 33 official plugins into 5 categories: node types → mark types → block styles → functional → collaboration/serialization.
  - Built custom plugins: `createLatexPlugin` (MathJax rendering + floating edit panel), `createExcalidrawPlugin`, `createInteractiveChartPlugin` (ECharts), `createInlineVideoPlugin`.
  - AI toolbar: text selection triggers AI rewrite/translate/expand, results written directly back into the editor.
  - `plate-serializer-docx` + `mammoth-plus` for bidirectional DOCX conversion.
  - Locked at Plate v23.7.0 to avoid v24 breaking changes; fixed DnD Scroller bug (#2891), React 18 StrictMode NodeId duplication, and Slate + CJK IME cursor jumping.
- **Result**: The editor became the platform's core authoring tool. Teachers create comprehensive courseware with formulas, charts, whiteboards, and video in a single editor, exportable to standard Word documents.

**Metrics & Trade-offs:**
- **Metrics**: 33+ plugins, 4 custom plugins, support for LaTeX/Excalidraw/ECharts/Video content types.
- **Trade-offs**: Deep customization makes major Plate version upgrades expensive (v23 → v24 requires plugin registration rewrite), so the team chose version-locking + self-patching. Editor complexity also creates a steep onboarding curve for new developers.

**Learning:**
Rich text editing is among the highest-complexity domains in frontend engineering. Choosing a modular plugin architecture (vs. a monolithic editor) is key to managing complexity—each capability can be independently developed, tested, and disabled without cascading effects.

#### JD Mapping — jd-ashby-2026-02-28
- **Matching requirements**: Frontend Engineering, Product Sense, Technical Depth.
- **Evidence**: Deep customization on a complex plugin architecture with domain-specific extensions, demonstrating both frontend engineering depth and product understanding.
- **Interview phrasing**: "I customized a Plate/Slate rich-text editor with 33+ plugins and 4 custom education plugins—LaTeX, Excalidraw, interactive charts, and inline video—plus AI-powered editing and DOCX serialization, making it the core authoring tool for the platform."
