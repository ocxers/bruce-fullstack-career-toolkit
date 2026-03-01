# Google Gemini SDK

## Basic Information

| Property | Value |
|----------|-------|
| Official Website | https://ai.google.dev/ |
| Documentation | https://ai.google.dev/docs |
| GitHub | https://github.com/google/generative-ai-js |
| Version in Project | colleague-be: `^1.30.0` |
| Layer | AI Integration |
| License | Apache-2.0 |

## What Is It?

The Google GenAI SDK (`@google/genai`) is Google's official Node.js client library for accessing the Gemini family of large language models. In Colleague AI, Gemini is primarily used for **real-time voice conversations (Live API)** and **image generation**, fully leveraging its unique strengths in multimodal and real-time interaction.

Key features:
- **Live API**: WebSocket bidirectional real-time communication, supporting low-latency voice input/output conversations
- **Native multimodal**: Unified processing of text, image, and audio without additional conversion
- **Large context window**: Gemini 1.5/2.0 supports 1M+ tokens

## Why Was It Chosen?

| Dimension | Gemini Live API | OpenAI Realtime API | Claude (no real-time voice) |
|-----------|----------------|--------------------|-----------------------------|
| Real-time voice conversation | Native support, low latency | Supported but newer | Not supported |
| Audio PCM streaming | WebSocket native | WebSocket | N/A |
| Image generation | Native support (Imagen 4) | DALL-E series | Not supported |
| Cost | Highly competitive pricing | Higher | N/A |

Selection rationale: Colleague AI's real-time voice chat (Live Chat) feature is a differentiating capability of the education platform. The Gemini Live API provides mature WebSocket-based real-time voice communication with bidirectional PCM audio stream support, making it the best choice for enabling teacher-student voice interactions. Additionally, Gemini's image generation capabilities are accessed through both Replicate and AI Studio dual channels, covering scenarios such as slide illustrations.

## How Is It Used in the Project?

### Use Case 1: Real-time Voice Conversations (Gemini Live API)

This is Gemini's most critical use in the project. It wraps the Gemini Live API's WebSocket connection via Socket.IO to enable real-time voice AI conversations between teachers and students:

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

// Establish real-time session
const session = await aiClient.live.connect({
  model,
  config: liveConfig,
  callbacks: {
    onopen: handleOpen,
    onmessage: handleMessage,  // Handle model audio/text responses
    onerror: handleError,
    onclose: handleClose
  }
})
```

Complete event flow:
1. **`livechat:connect`** - Client initiates connection, server establishes Gemini Live session
2. **`livechat:send`** - Client sends audio/text data
3. **`livechat:message`** - Server forwards model responses (including PCM audio stream)
4. **`livechat:save`** - Save conversation records and token usage statistics
5. **`livechat:disconnect`** - Close the real-time session

### Use Case 2: Classroom Discussion Context Injection

For teacher-initiated classroom discussion scenarios, the system automatically injects the discussion topic and conversation history into the Gemini Live session's system instructions:

```typescript
// Get the teacher discussion system instruction
const teacherDiscussionSystemInstruction =
  await getTeacherDiscussionSystemInstruction(conversationId)

// Append to the Live Config's systemInstruction
appendInstruction(liveConfig, teacherDiscussionSystemInstruction)

// Also inject the most recent 20 conversation messages
const historyContext = await getConversationHistory({
  conversationId,
  formatForLiveChat: true,
  messageCharLimit: 500
})
appendInstruction(liveConfig, historyContext)
```

### Use Case 3: Image Generation

Gemini models are used for image generation through two channels:
- **Replicate**: `google/gemini-2.5-flash-image`, `google/nano-banana`, etc.
- **AI Studio direct**: `aistudio/google/gemini-3-pro-image-preview`, `aistudio/google/imagen-4.0-generate-001`

```typescript
// colleague-be/src/utils/imageModelResolver.ts
// Default configuration for slide image generation
generateSlidesImage: {
  model: 'aistudio/google/gemini-3-pro-image-preview',
  unitPrice: 0.134,
  fallbackModel: 'google/gemini-2.5-flash-image',
  fallbackUnitPrice: 0.039
}
```

## Key Concepts

### 1. Live API Architecture

The fundamental difference between Gemini Live API and conventional REST APIs is the use of persistent WebSocket connections. The project uses Socket.IO as the transport layer, mounting an independent Gemini Live session on each client socket connection, with lifecycle management via the `activeConnections` Map.

### 2. Token Usage Tracking

The `usageMetadata` from each Gemini response is accumulated in real time:

```typescript
// Extract usage from server messages
const metadata = (message.serverContent as any)?.usageMetadata
connection.totalInputTokens += metadata.promptTokenCount
connection.totalOutputTokens += metadata.responseTokenCount ?? metadata.candidatesTokenCount
```

### 3. Singleton Client Pattern

The `GoogleGenAI` instance uses a module-level singleton to avoid repeatedly creating HTTP clients for each connection, reducing resource overhead.

### 4. `v1alpha` API Version

The project uses the `v1alpha` API version to access Live API features, indicating this is a relatively new capability with potential API change risks.

## Pitfalls & Lessons Learned

1. **Audio format handling**: The Gemini Live API returns audio in PCM format (`audio/pcm`), and the frontend must correctly handle sample rate and bit depth conversion. The server identifies audio chunks by filtering `inlineData.mimeType.startsWith('audio/pcm')`.
2. **Connection state management**: WebSocket connections may be interrupted due to network issues. The project handles disconnections through the `isConnected` flag and `onclose` callback, but has no automatic reconnection logic [Inferred]. Clients need to rebuild connections themselves.
3. **Message deduplication**: `handleMessage` compares JSON payloads against `lastForwardedMessage` for deduplication, preventing occasional duplicate messages pushed by Gemini.
4. **Empty `routes/gemini/` directory**: Although the route directory has been created, all Gemini interactions are implemented through Socket.IO events rather than REST APIs. This is a reasonable choice for real-time communication scenarios.

## Further Learning

- [Gemini Live API Documentation](https://ai.google.dev/gemini-api/docs/live)
- [Google GenAI Node.js SDK](https://github.com/google/generative-ai-js)
- [Gemini Image Generation](https://ai.google.dev/gemini-api/docs/image-generation)
- [Socket.IO Documentation](https://socket.io/docs/v4/)

## Related Technologies

- [Anthropic Claude](./anthropic-claude.md) - Primary text AI provider
- [OpenAI](./openai.md) - Compatible API provider
- [AWS Bedrock](./aws-bedrock.md) - Enterprise-grade multi-model gateway
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - Provider orchestration architecture
