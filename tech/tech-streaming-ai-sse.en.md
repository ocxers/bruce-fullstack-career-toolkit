# Tech: Streaming AI via SSE (EN)

## Problem Statement
LLMs take seconds to generate text. Traditional HTTP patterns cause long, blank waiting periods.

## Mental Model
SSE (Server-Sent Events) is a unidirectional long-lived HTTP connection where the server pushes data chunks.

## How I Used It
- **Where**: Colleague AI Backend (Express) and Frontend (React).
- **Why**: Lightweight, native re-connection support, ideal for AI text streams.

## Pitfalls & Edge Cases
- **Reconnection offset**: SSE supports auto-reconnect via `retry`, but resuming from the correct offset is critical to avoid lost or duplicated chunks.
- **Proxy buffering**: Reverse proxies (Nginx, CloudFront) buffer response bodies by default, batching SSE events instead of streaming them. Set `X-Accel-Buffering: no` and `Cache-Control: no-cache`.
- **Browser connection limits**: SSE connections count toward per-domain connection limits (typically 6 for HTTP/1.1). Multi-tab scenarios need connection pooling or HTTP/2.
- **Memory leaks**: Long-lived SSE connections without proper cleanup can accumulate server-side connection objects. Implement heartbeat detection and timeout cleanup.
- **Error boundaries**: When AI providers error mid-stream, propagate error state through SSE events. Clients must distinguish "normal completion" from "abnormal interruption."

## Trade-offs & Alternatives
| Approach | Pros | Cons | Best For |
|----------|------|------|----------|
| SSE | Lightweight, native reconnect, HTTP-compatible | Unidirectional, browser connection limits | AI text streaming |
| WebSocket | Bidirectional, low latency | Extra handshake, complex proxy config | Real-time collaboration |
| Long Polling | Best compatibility | High latency, resource waste | Legacy system compat |
| gRPC Streaming | High performance, type-safe | Poor browser support, needs gRPC-Web | Service-to-service |

**Why SSE for this project**: AI responses are purely server-to-client unidirectional push. SSE's automatic reconnection and HTTP-native compatibility performed most reliably in school network environments.

## Practical Checklist
- [ ] Set headers: `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `Connection: keep-alive`
- [ ] Configure reverse proxy to disable buffering (`X-Accel-Buffering: no`)
- [ ] Implement `event-id` and `retry` fields for reconnection support
- [ ] Build client-side state machine (Connecting → Streaming → Done/Error)
- [ ] Define unified chunk format (`data: {"content":"...","done":false}`)
- [ ] Implement heartbeat (`:ping` comment lines) to prevent proxy timeout
- [ ] Propagate AI provider errors through SSE events
- [ ] Build client chunk aggregator with ordered rendering and dedup
- [ ] Monitor connection count and memory; set connection caps

## Interview Q&A
- **Q: What's the difference between SSE and WebSocket? When do you use each?**
  - A: SSE is unidirectional (server→client), HTTP-based, with native browser reconnection. WebSocket is full-duplex on a separate protocol. For AI text streaming, SSE is better because the client doesn't need to stream data back. For real-time chat or collaborative editing, WebSocket is preferred for bidirectional communication.
- **Q: How did you handle SSE connection interruptions?**
  - A: Three-layer strategy: 1) Native SSE `retry` field for auto-reconnect; 2) `event-id` for resumption from last offset; 3) Client state machine decides whether to resume or re-request based on already-received content.
- **Q: What production issues did you encounter with SSE?**
  - A: The biggest was Nginx's default proxy buffering, which batched SSE events. Fixed by setting `X-Accel-Buffering: no`. Another was unstable school networks—solved with heartbeat detection and client retry strategies.
- **Q: How does SSE handle backpressure?**
  - A: The server uses Node.js Stream `drain` events to control write rate. If the client is slow, the server pauses reading from the AI provider until the client buffer drains. This prevents memory overflow.
- **Q: How did you ensure UI consistency during streaming?**
  - A: The client maintains a chunk aggregator with incremental sequence numbers for ordering. The UI layer throttles render updates via requestAnimationFrame to avoid repaint performance issues. Three distinct UI states are maintained: "streaming," "complete," and "error."

## Used In Projects
- [Colleague AI](../../projects/colleagueai/output/project-retrospective.en.md)
