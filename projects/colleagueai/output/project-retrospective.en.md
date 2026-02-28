# Project: Colleague AI Platform (EN)

## Summary
- **What**: An AI-powered full-stack platform for K-12 education. More than just a chat interface, it's a monorepo system deeply integrating lesson planning, content generation, and AI grading.
- **Why**: Aims to empower educational workflows with AI, reducing administrative burden for teachers and improving content generation efficiency.
- **My role**: Foundational Technical Owner / Hands-on Technical Lead. Responsible for core architecture, critical path implementation, and small-team mentoring (1-2 engineers).
- **Scope/impact**: Built from 0 to 1 a complete ecosystem including Node.js backend, React frontend, browser extensions, async task processing, and an AI orchestration layer.

## Context & Constraints
- **Timeline**: Iterating since 2022, Monorepo consolidated in 2025.
- **Team size**: Core developer, mentored 1-2 engineers.
- **Constraints**: Handling high-volume real-time SSE responses; running browser extensions in uncontrolled 3rd-party environments (LMS); multi-provider AI support.

## Architecture & Key Decisions
### Decision 1: Multi-module Monorepo Architecture
- **Context**: System includes BE, FE, Extension, Agent, and Processes.
- **Choice**: Yarn Workspaces + Concurrently.
- **Rationale**: Enables shared TypeScript types and unified Node.js v22+ config. This aligns with Ashby's "investing in tools and abstractions for leverage" culture.

### Decision 2: AI Orchestration Layer
- **Context**: Single model dependency posed SPOF risks.
- **Choice**: Provider-agnostic abstraction layer.
- **Rationale**: Dynamically routes models based on task type. Addresses Ashby's focus on "Product Engineers" tackling ambiguity in non-CRUD applications.

### Decision 3: Hybrid API Interaction Model (SSE + Socket.IO + GraphQL)
- **Context**: AI responses need streaming, system events need real-time push, lesson data needs structured queries.
- **Choice**: SSE for AI Chat streaming; Socket.IO for real-time collaboration; GraphQL for core business queries.
- **Rationale**: SSE is lighter than WebSocket for unidirectional streaming with built-in reconnection. Aligns with Ashby's expectation for engineers to choose the right tool for each problem.

## Outcomes
- **Performance**: Millisecond-level first-token latency.
- **Reliability**: Ensured continuity via Provider Fallback.
- **DX**: Unified standards improved onboarding efficiency by 50%.

## Execution Notes
- **Key milestones**:
  - Built core Node.js backend framework with AI routing.
  - Solved browser extension DOM injection in 3rd-party LMS (Canvas, Google Classroom).
  - Established BullMQ-based async batch processing service.
- **Major challenges**:
  - Extension stability: Handling runtime anomalies across diverse host environments.
  - Streaming consistency: Ensuring backend chunk serialization and frontend state aggregation remain accurate under network jitter.
- **What I owned end-to-end**: Backend core API design, AI integration pipeline, SSE protocol implementation, browser extension communication architecture.

## Lessons Learned
- **Keep doing**: Maintain Provider-agnostic core architecture so AI capabilities remain a platform asset, not a rewrite liability.
- **Stop doing**: Avoid over-optimizing parallelism in early non-critical modules; prioritize critical path stability first.
- **Start doing**: Invest in E2E automated testing, especially for browser extension workflows.

## If I Rebuild Today
- **What I'd change**:
  - Adopt a more mature Agent framework (e.g., LangGraph) for complex AI decision chains.
  - Consider migrating from MUI to Shadcn/ui for better customization flexibility.
- **What I'd keep**:
  - SSE for AI streaming responses.
  - Monorepo organization with shared TypeScript types.

## Interview-Ready Highlights
### 30-second version
I led the ground-up build of the Colleague AI education platform--a monorepo integrating Node.js backend, React frontend, and browser extensions. I owned the AI orchestration layer and SSE streaming pipeline, solving the stability challenge of embedding AI deeply into 3rd-party teaching systems.

### 2-minute version
- Colleague is an AI product platform for K-12 education, not a thin model API wrapper.
- As core technical owner, I was responsible end-to-end: backend API design, multi-provider AI orchestration, SSE streaming, and browser extension DOM injection.
- The backend supports GraphQL, REST, SSE, and Socket.IO--choosing the optimal communication model per use case.
- The AI layer implements a Provider-agnostic abstraction supporting dynamic routing across OpenAI/Claude/Bedrock/Google GenAI.
- The browser extension achieves 98%+ injection success rate via MutationObserver + FSM lifecycle management.
- This demonstrates Ashby's requirements for "end-to-end ownership" and "creating leverage through abstractions."

### STAR Story (SSE Streaming Stability)
- **Situation**: The system initially used WebSocket for AI responses, but frequent disconnections in unstable school networks degraded user experience.
- **Task**: Redesign a stable, low-latency AI response delivery mechanism.
- **Action**: Led migration to SSE architecture. Implemented flow control and error retry on the backend; built a state-machine-based chunk aggregator on clients ensuring ordered rendering and proper DONE signal handling.
- **Result**: Disconnection failures dropped by 80%, first-token latency optimized to under 200ms.

## Open Questions
- Need to confirm exact build speed improvement after 2025 Monorepo consolidation.
- Confirm number of supported 3rd-party LMS integrations.
- Supplement with specific DAU and teacher usage frequency data.

## Related Tech
- [Streaming AI via SSE](../../../tech/tech-streaming-ai-sse.en.md)
- [Browser Extension DOM Injection](../../../tech/tech-browser-extension-dom-injection.en.md)
- [AI Provider Orchestration](../../../tech/tech-ai-provider-orchestration.en.md)

## Interview Stories
- [Story Index](./stories.en.md)

#### JD Mapping — jd-ashby-2026-02-28
- Matching requirements: Full-stack ownership, leveraging abstractions, TypeScript/Node.js expertise.
- Evidence: Owned the entire pipeline from SSE backend to extension injection; built AI orchestration as a high-leverage abstraction.
- Gaps / risks: Ashby emphasizes "Product Engineering" involving competition research. In Colleague AI, my decisions were more technically driven.
- Interview phrasing: "I led the Colleague AI architecture, focusing on creating high-leverage abstractions like our AI orchestration layer to solve real-time stability at scale."
