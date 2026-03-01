# Google Gemini SDK

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://ai.google.dev/ |
| 官方文档 | https://ai.google.dev/docs |
| GitHub | https://github.com/google/generative-ai-js |
| 项目中的版本 | colleague-be: `^1.30.0` |
| 所属层级 | AI 集成 |
| 许可证 | Apache-2.0 |

## 是什么？

Google GenAI SDK (`@google/genai`) 是 Google 官方的 Node.js 客户端库，用于访问 Gemini 系列大语言模型。在 Colleague AI 中，Gemini 主要用于**实时语音对话（Live API）**和**图片生成**两个场景，充分发挥其多模态和实时交互的独特优势。

核心特点：
- **Live API**：WebSocket 双向实时通信，支持语音输入/输出的低延迟对话
- **多模态原生**：文本、图像、音频统一处理，无需额外转换
- **大上下文窗口**：Gemini 1.5/2.0 支持 1M+ tokens

## 为什么选它？

| 维度 | Gemini Live API | OpenAI Realtime API | Claude (无实时语音) |
|------|----------------|--------------------|--------------------|
| 实时语音对话 | 原生支持，低延迟 | 支持但较新 | 不支持 |
| 音频 PCM 流 | WebSocket 原生 | WebSocket | N/A |
| 图片生成 | 原生支持（Imagen 4） | DALL-E 系列 | 不支持 |
| 成本 | 价格竞争力强 | 较高 | N/A |

选型理由：Colleague AI 的实时语音聊天（Live Chat）功能是教育平台的差异化特色。Gemini Live API 提供了成熟的 WebSocket 实时语音通信能力，支持 PCM 音频流的双向传输，是实现师生语音互动的最佳选择。同时 Gemini 的图片生成能力通过 Replicate 和 AI Studio 双通道接入，覆盖幻灯片配图等场景。

## 在项目中怎么用的？

### 使用场景 1：实时语音对话（Gemini Live API）

这是 Gemini 在项目中最核心的用途。通过 Socket.IO 封装 Gemini Live API 的 WebSocket 连接，实现师生之间的实时语音 AI 对话：

```typescript
// colleague-be/src/socket/geminiLiveHandler.ts
import { GoogleGenAI } from '@google/genai'
import type { LiveConnectConfig, Session } from '@google/genai'

function getGoogleGenAI(apiKey: string) {
  if (!googleGenAIInstance) {
    googleGenAIInstance = new GoogleGenAI({
      apiKey,
      httpOptions: { apiVersion: 'v1alpha' }
    })
  }
  return googleGenAIInstance
}

// 建立实时会话
const session = await aiClient.live.connect({
  model,
  config: liveConfig,
  callbacks: {
    onopen: handleOpen,
    onmessage: handleMessage,  // 处理模型音频/文本响应
    onerror: handleError,
    onclose: handleClose
  }
})
```

完整的事件流程：
1. **`livechat:connect`** - 客户端发起连接，服务端建立 Gemini Live 会话
2. **`livechat:send`** - 客户端发送音频/文本数据
3. **`livechat:message`** - 服务端转发模型响应（包含 PCM 音频流）
4. **`livechat:save`** - 保存对话记录和 Token 使用统计
5. **`livechat:disconnect`** - 关闭实时会话

### 使用场景 2：课堂讨论上下文注入

对于教师发起的课堂讨论场景，系统会自动将讨论主题和历史对话注入到 Gemini Live 会话的系统指令中：

```typescript
// 获取教师讨论的系统指令
const teacherDiscussionSystemInstruction =
  await getTeacherDiscussionSystemInstruction(conversationId)

// 追加到 Live Config 的 systemInstruction
appendInstruction(liveConfig, teacherDiscussionSystemInstruction)

// 同时注入最近 20 条对话历史
const historyContext = await getConversationHistory({
  conversationId,
  formatForLiveChat: true,
  messageCharLimit: 500
})
appendInstruction(liveConfig, historyContext)
```

### 使用场景 3：图片生成

Gemini 模型通过两个通道用于图片生成：
- **Replicate**：`google/gemini-2.5-flash-image`、`google/nano-banana` 等
- **AI Studio 直连**：`aistudio/google/gemini-3-pro-image-preview`、`aistudio/google/imagen-4.0-generate-001`

```typescript
// colleague-be/src/utils/imageModelResolver.ts
// 幻灯片图片生成的默认配置
generateSlidesImage: {
  model: 'aistudio/google/gemini-3-pro-image-preview',
  unitPrice: 0.134,
  fallbackModel: 'google/gemini-2.5-flash-image',
  fallbackUnitPrice: 0.039
}
```

## 关键概念

### 1. Live API 架构

Gemini Live API 与常规 REST API 的根本区别是使用 WebSocket 持久连接。项目通过 Socket.IO 作为传输层，在每个客户端 socket 连接上挂载独立的 Gemini Live 会话，通过 `activeConnections` Map 管理生命周期。

### 2. Token 使用追踪

每条 Gemini 响应中的 `usageMetadata` 被实时累加：

```typescript
// 从服务端消息中提取使用量
const metadata = (message.serverContent as any)?.usageMetadata
connection.totalInputTokens += metadata.promptTokenCount
connection.totalOutputTokens += metadata.responseTokenCount ?? metadata.candidatesTokenCount
```

### 3. 单例模式客户端

`GoogleGenAI` 实例使用模块级单例，避免为每个连接重复创建 HTTP 客户端，减少资源开销。

### 4. `v1alpha` API 版本

项目使用 `v1alpha` API 版本来访问 Live API 功能，表明这是一个较新的特性，API 可能存在变更风险。

## 踩坑与经验

1. **音频格式处理**：Gemini Live API 返回的音频是 PCM 格式（`audio/pcm`），前端需要正确处理采样率和位深转换。服务端通过过滤 `inlineData.mimeType.startsWith('audio/pcm')` 来识别音频块。
2. **连接状态管理**：WebSocket 连接可能因网络问题中断。项目通过 `isConnected` 标志和 `onclose` 回调处理断线，但没有自动重连逻辑 [推断]。客户端需自行重建连接。
3. **消息去重**：`handleMessage` 中通过 `lastForwardedMessage` 对比 JSON payload 进行去重，避免 Gemini 偶尔推送的重复消息。
4. **`routes/gemini/` 目录为空**：虽然路由目录已创建，但 Gemini 的所有交互都通过 Socket.IO 事件而非 REST API 实现。这是实时通信场景的合理选择。

## 延伸学习

- [Gemini Live API Documentation](https://ai.google.dev/gemini-api/docs/live)
- [Google GenAI Node.js SDK](https://github.com/google/generative-ai-js)
- [Gemini Image Generation](https://ai.google.dev/gemini-api/docs/image-generation)
- [Socket.IO Documentation](https://socket.io/docs/v4/)

## 关联技术

- [Anthropic Claude](./anthropic-claude.md) - 主要文本 AI 供应商
- [OpenAI](./openai.md) - 兼容 API 供应商
- [AWS Bedrock](./aws-bedrock.md) - 企业级多模型网关
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - 供应商编排架构
