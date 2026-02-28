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
