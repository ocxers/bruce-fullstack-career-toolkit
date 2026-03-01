# Anthropic Claude SDK

## Basic Information

| Property | Value |
|----------|-------|
| Official Website | https://www.anthropic.com/ |
| Documentation | https://docs.anthropic.com/ |
| GitHub | https://github.com/anthropics/anthropic-sdk-node |
| Version in Project | colleague-be: `0.56.0`, colleague-processes: `^0.71.2` |
| Layer | AI Integration |
| License | MIT |

## What Is It?

The Anthropic Claude SDK (`@anthropic-ai/sdk`) is Anthropic's official Node.js client library for accessing the Claude family of large language models. It serves as the **primary AI provider** for the Colleague AI platform, powering core AI capabilities including content generation, grading, conversational chat, and tool calling.

Key features:
- **Messages API**: Supports multi-turn conversations, system prompts, and streaming output
- **Tool Use / Function Calling**: Allows the model to invoke external tools to complete complex tasks
- **Multi-model support**: Different model tiers—Claude Sonnet, Opus, Haiku—can be selected based on the use case

## Why Was It Chosen?

| Dimension | Anthropic Claude | OpenAI GPT | Google Gemini |
|-----------|-----------------|------------|---------------|
| Educational content quality | Stable long-form output, high instruction adherence | Strong general purpose but requires more prompt engineering for education | Strong multimodal capabilities, text quality catching up |
| Tool Use maturity | Native support, clean JSON Schema definitions | Mature Function Calling | Tool calling relatively newer |
| Token context window | 200K tokens (Sonnet 4) | 128K (GPT-4o) | 1M+ (Gemini 1.5) |
| Streaming response | Native SSE support | Native SSE support | SSE support |
| Safety | Constitutional AI, education-friendly | Content filtering system | Safety filtering system |

Selection rationale: Claude excels at instruction adherence and output quality in educational content generation scenarios. Combined with a 200K context window capable of processing large volumes of teaching materials, its Constitutional AI safety strategy is an excellent fit for K-12 education platform requirements.

## How Is It Used in the Project?

### Use Case 1: Multi-turn Conversations and Streaming Responses

Claude is the primary engine for the Colleague AI chat system. The `chatV2` controller uses `aiProviderHelper.ts` to determine the provider type and calls the Messages API for streaming responses with Claude:

```typescript
// colleague-be/src/utils/aiProviderHelper.ts
export const isClaude = (myAiProvider?: AiProvider) => {
  const provider = getActivatedAiProvider(myAiProvider)
  return provider.baseUrl?.includes('api.anthropic.com')
}

export const getClaudeAI = (myAiProvider?: AiProvider) => {
  const providerOption = getActivatedAiProvider(myAiProvider)
  const apiKey = providerOption.apiKeyEnvName
    ? process.env[providerOption.apiKeyEnvName] : undefined
  return new Anthropic({ apiKey })
}
```

Message history is adapted to Claude's required alternating user/assistant format via `processClaudeMessagesArray`.

### Use Case 2: Tool Use / Function Calling (13 Tools)

The project defines 13 tools that Claude can invoke, each providing a JSON Schema-formatted tool definition through the `claudeDefinition` property:

```
colleague-be/src/tools/
  ├── coreDocs.ts              # Core document search (ElasticSearch)
  ├── emotionDetectionChecker.ts # Emotion detection
  ├── praiseDetectionChecker.ts  # Praise detection
  ├── fetchPages.ts            # Web page fetching
  ├── fetchSubtitle.ts         # Subtitle extraction
  ├── imageSearch.ts           # Image search
  ├── scholarSearch.ts         # Academic search
  ├── webSearch.ts             # Web search
  ├── generateImageTool.ts     # Image generation (basic)
  ├── generateImageProTool.ts  # Image generation (advanced)
  ├── imageEditTool.ts         # Image editing
  ├── memoryPersonalization.ts # Memory personalization
  └── youtubeScraper.ts        # YouTube scraping
```

Tool calls are dispatched uniformly through `handleToolUse`, with a maximum of `MAX_TOOL_CALLS = 3` executions. When the limit is exceeded, the model is prompted to answer using the results it already has.

### Use Case 3: System Prompt Architecture

The project maintains a rich system prompt hierarchy, organized by functional module:

```
colleague-be/src/prompts/
  ├── aiCommandPrompts.ts        # AI command prompts
  ├── brainstormIdeasPrompts.ts  # Brainstorming
  ├── emotionDetectionPrompt.ts  # Emotion detection
  ├── gradingPrompt.ts           # Grading
  ├── imageToTextPrompt.ts       # Image to text
  ├── interactivePrompt.ts       # Interactive reports
  ├── interactiveUpdatePrompt.ts # Interactive updates
  ├── liveChatPrompt.ts          # Live chat
  ├── nudgePrompts.ts            # Student nudges
  ├── orgInsightsPrompt.ts       # Organization insights
  ├── praiseDetectionPrompt.ts   # Praise detection
  ├── slidesPrompts.ts           # Slide generation
  ├── studentNudging.ts          # Student nudging
  └── shared/
      └── aiGrading/             # AI grading shared module
```

## Key Concepts

### 1. Dynamic AI Provider Configuration
Provider configurations are stored via `AIProviderModel` (ElasticSearch index `colleague_ai_provider`), supporting runtime model switching and parameter adjustments (temperature / max_tokens, etc.) without restarting the service. `AiProviderConfigCache` provides caching and cross-instance Redis invalidation notifications.

### 2. Message Format Adaptation
The Claude Messages API requires strict alternating user/assistant message formatting. `processClaudeMessagesArray` is responsible for merging consecutive same-role messages and ensuring the first message comes from the user.

### 3. Tool Use Lifecycle
Tool calls follow this cycle: model request -> tool execution -> result returned -> model continues generation. Each tool call pushes the tool name and result to the frontend in real time via SSE.

### 4. Credit Token Billing
Each AI call's `inputTokens`, `outputTokens`, and `cachedTokens` are tracked and recorded, then converted to user credit consumption via `CREDIT_TOKEN_VALUE`, enabling usage-based billing.

### 5. Multi-model Selection Strategy
The project manages multiple Claude variants through the `EAIProvider` enum: direct API (`claude`) and AWS Bedrock (`awsBedrockClaude`), supporting flexible switching based on the scenario.

## Pitfalls & Lessons Learned

1. **Version discrepancy management**: `colleague-be` uses `0.56.0` while `colleague-processes` uses `^0.71.2`—different SDK versions across the two services. Pay attention to API compatibility, especially changes in Tool Use-related type definitions.
2. **Tool call limit**: The hard-coded `MAX_TOOL_CALLS = 3` prevents infinite loops. When the limit is exceeded, a prompt is injected telling the model to answer with the existing results, rather than truncating abruptly.
3. **Streaming response interruption handling**: Active sessions are tracked via the `ongoingOperations` Map, supporting mid-conversation cancellation by users. On cancellation, the SSE connection must be properly closed and any already-generated content must be saved.
4. **Reverse-order message history storage**: Message history in the project is stored in reverse chronological order (newest first), requiring a reverse before API calls. This design is pagination-friendly but adds processing complexity during API invocation.

## Further Learning

- [Anthropic Messages API Reference](https://docs.anthropic.com/en/api/messages)
- [Claude Tool Use Guide](https://docs.anthropic.com/en/docs/build-with-claude/tool-use)
- [Claude Prompt Engineering Guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering)
- [Anthropic SDK Node.js Changelog](https://github.com/anthropics/anthropic-sdk-node/blob/main/CHANGELOG.md)

## Related Technologies

- [OpenAI](./openai.md) - Alternative AI provider, GPT-4 series
- [Google Gemini](./google-gemini.md) - Real-time voice chat provider
- [AWS Bedrock](./aws-bedrock.md) - Enterprise solution for calling Claude via Bedrock
- [Claude Agent SDK](./claude-agent-sdk.md) - Autonomous Agent system
- [BullMQ](../backend/bullmq.md) - AI task queue
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - Provider orchestration architecture
