# Tech: SSE 流式 AI 响应实现 (CN)

## Problem Statement
AI 对话场景中，大语言模型生成长文本需要数秒。传统 HTTP 模式会导致长时间空白等待。

## Mental Model
SSE (Server-Sent Events) 基于传统 HTTP 协议的单向长连接。服务器持续向客户端推送数据碎片。

## How I Used It
- **Where**: Colleague AI 后端 (Express) 与前端 (React)。
- **Why**: 轻量、原生支持断线重连，适合推送 AI 文本流。

## Pitfalls & Edge Cases
- **连接中断恢复**: SSE 虽支持自动重连（`retry` 字段），但重连后需要从正确的 offset 续传，否则会丢失或重复 chunk。
- **Nginx/代理缓冲**: 反向代理（Nginx, CloudFront）默认会缓冲响应体，导致 SSE 事件被批量发送而非逐条推送。需设置 `X-Accel-Buffering: no` 或 `Cache-Control: no-cache`。
- **浏览器并发限制**: 同一域名下 SSE 连接受浏览器并发连接数限制（HTTP/1.1 下通常 6 个）。多 Tab 场景需要考虑连接复用或升级 HTTP/2。
- **内存泄漏**: 长时间运行的 SSE 连接若不正确关闭，可能导致服务端连接对象堆积。需实现心跳检测和超时清理。
- **错误边界**: AI Provider 返回的流中途报错时，需要在 SSE 事件中传递错误状态，客户端需区分"正常结束"和"异常中断"。

## Trade-offs & Alternatives
| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|---------|
| SSE | 轻量、原生重连、HTTP 兼容 | 单向、浏览器并发限制 | AI 文本流式输出 |
| WebSocket | 双向、低延迟 | 需要额外握手、代理配置复杂 | 实时协作、聊天 |
| Long Polling | 兼容性最好 | 延迟高、资源浪费 | 遗留系统兼容 |
| gRPC Streaming | 高性能、类型安全 | 浏览器支持差、需要 gRPC-Web | 服务间通信 |

**本项目选择 SSE 的理由**: AI 响应是纯粹的服务端到客户端单向推送，不需要客户端向服务端发送流式数据。SSE 的自动重连和 HTTP 原生兼容性在学校网络环境下表现最稳定。

## Practical Checklist
- [ ] 设置响应头: `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `Connection: keep-alive`
- [ ] 配置反向代理禁用缓冲 (`X-Accel-Buffering: no`)
- [ ] 实现 `event-id` 和 `retry` 字段支持断线续传
- [ ] 客户端实现状态机管理流状态 (Connecting → Streaming → Done/Error)
- [ ] 定义统一的 chunk 格式 (`data: {"content":"...","done":false}`)
- [ ] 实现心跳机制 (`:ping` 注释行) 防止连接被代理超时关闭
- [ ] 处理 AI Provider 级别的错误传播到 SSE 事件
- [ ] 客户端实现 chunk 聚合器，支持按序渲染和去重
- [ ] 监控连接数和内存使用，设置连接上限

## Interview Q&A
- **Q: SSE 和 WebSocket 有什么区别？什么时候用哪个？**
  - A: SSE 是单向（服务端→客户端）、基于 HTTP、浏览器原生支持自动重连。WebSocket 是双向全双工、独立协议。AI 文本流推送用 SSE 更合适，因为不需要客户端反向发流数据；实时聊天或协作编辑用 WebSocket，因为需要双向通信。
- **Q: 你是如何处理 SSE 连接中断的？**
  - A: 三层策略：1) 利用 SSE 原生 `retry` 字段实现自动重连；2) 通过 `event-id` 实现断点续传；3) 客户端状态机在重连后根据已接收内容决定是续传还是重新请求。
- **Q: 在生产环境中 SSE 遇到过什么问题？**
  - A: 最大的问题是 Nginx 默认开启代理缓冲，导致 SSE 事件被攒成批量发送。解决方案是设置 `X-Accel-Buffering: no`。另一个是学校网络环境下连接不稳定，通过心跳检测和客户端重试策略解决。
- **Q: SSE 如何处理背压（backpressure）？**
  - A: 服务端通过 Node.js Stream 的 `drain` 事件控制写入速率。如果客户端消费慢，服务端会暂停从 AI Provider 读取直到客户端 buffer 释放。这防止了内存溢出。
- **Q: 你如何确保流式渲染的 UI 一致性？**
  - A: 客户端维护一个 chunk 聚合器，使用递增序号保证顺序。UI 层通过 requestAnimationFrame 节流渲染更新，避免高频 chunk 导致的重绘性能问题。同时区分"正在流式传输"、"完成"、"出错"三种 UI 状态。

## Used In Projects
- [Colleague AI](../../projects/colleagueai/output/project-retrospective.cn.md)
