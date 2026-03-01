# OpenAI SDK

## Basic Information

| Property | Value |
|----------|-------|
| Official Website | https://openai.com/ |
| Documentation | https://platform.openai.com/docs |
| GitHub | https://github.com/openai/openai-node |
| Version in Project | colleague-be: `^4.77.0`, colleague-processes: `^6.14.0` |
| Layer | AI Integration |
| License | Apache-2.0 |

## What Is It?

The OpenAI Node.js SDK (`openai`) is OpenAI's official client library for accessing the GPT model family, Reasoning models (o4-mini), and other OpenAI services. In Colleague AI, it serves as a **compatibility layer and alternative provider**—both handling native OpenAI model calls and providing unified access to third-party providers such as Azure OpenAI and xAI Grok through the OpenAI-compatible API format.

Key features:
- **Chat Completions API**: Standardized multi-turn conversation interface with SSE streaming responses
- **OpenAI-compatible protocol**: Has become the de facto standard—Azure OpenAI / Gemini / Grok can all be accessed through the same client
- **Reasoning models**: o4-mini and other reasoning models are used for Agent scenarios requiring logical reasoning

## Why Was It Chosen?

| Dimension | OpenAI SDK | Direct HTTP Calls | LangChain Wrapper |
|-----------|-----------|-------------------|-------------------|
| Type safety | TypeScript native, complete type definitions | No type guarantees | Abstraction layer adds complexity |
| Compatibility | Azure / Grok / custom endpoints all supported | Must manually adapt to each provider's API differences | Heavy provider abstractions |
| Streaming support | Native SSE stream support | Must manually parse SSE | Additional abstraction layer |
| Maintenance cost | Officially maintained, timely updates | Self-maintained | Community-driven, uncertain updates |

Selection rationale: The OpenAI SDK's Chat Completions API has become the industry de facto standard. The project achieves multi-provider access through a single client by configuring `baseURL` (OpenAI / Azure / xAI), avoiding the cost of maintaining separate clients for each provider.

## How Is It Used in the Project?

### Use Case 1: Multi-provider Compatibility Layer

The project dynamically creates OpenAI client instances based on provider configuration through the `getOpenAI()` factory function in `aiProviderHelper.ts`:

```typescript
// colleague-be/src/utils/aiProviderHelper.ts
export const getOpenAI = (myAiProvider?: AiProvider) => {
  const providerOption = getActivatedAiProvider(myAiProvider)
  const apiKey = providerOption.apiKeyEnvName
    ? process.env[providerOption.apiKeyEnvName] : undefined

  let requestOption: Record<string, unknown> = {
    apiKey,
    baseURL: providerOption?.baseUrl
  }

  // Azure OpenAI requires additional headers and query parameters
  if (isAzureOpenAi(myAiProvider)) {
    requestOption = {
      apiKey,
      baseURL: providerOption?.baseUrl,
      defaultQuery: { 'api-version': providerOption.apiVersion },
      defaultHeaders: { 'api-key': apiKey }
    }
  }

  return new OpenAI(requestOption)
}
```

### Use Case 2: Chat Completions and Reasoning Models

The `OpenAIProvider` class in `openai.ts` encapsulates the complete conversation generation logic, supporting both standard Chat Completions and next-generation Reasoning models (o4-mini):

```typescript
// colleague-be/src/models/openai.ts (simplified)
// Chat Completions v2: gpt-4.1+ and gpt-4o-mini use new parameter format
const isChatCompletionsV2Model = (model?: string) => {
  if (model?.includes('gpt-4o-mini')) return true
  const parsed = parseOpenAiModelVersion(model)
  return parsed && (parsed.major > 4 || (parsed.major === 4 && parsed.minor >= 1))
}

// v2 models use max_completion_tokens instead of max_tokens, and remove temperature
const normalizeChatCompletionsV2Payload = (data, model) => {
  if (!isChatCompletionsV2Model(model)) return
  data.max_completion_tokens = data.max_tokens
  delete data.max_tokens
  delete data.temperature
}
```

### Use Case 3: Default Reasoning Provider

The project configures OpenAI o4-mini as the default reasoning provider for Agent scenarios requiring logical reasoning in the new architecture:

```typescript
// colleague-be/src/utils/aiProviderHelper.ts
export const defaultAiReasoningProvider = {
  provider: 'openAiO4Mini',
  label: 'Open AI O4 Mini',
  baseUrl: 'https://api.openai.com/v1',
  model: 'o4-mini',
  apiKeyEnvName: 'OPENAI_API_KEY',
  temperature: 0.3,
  max_tokens: 4096,
  supportsToolCall: true
}
```

## Key Concepts

### 1. EAIProvider Enum

The project manages all available AI provider types through an enum:

```typescript
export enum EAIProvider {
  openai = 'openai',
  azureOpenAI = 'azureOpenAi',
  colleagueLLM = 'colleagueLlm',
  claude = 'claude',
  openAi4 = 'openAi4',
  awsBedrockClaude = 'awsBedrockClaude',
  gemini = 'gemini',
  xai = 'xai'
}
```

Among these, `openai`, `azureOpenAI`, `openAi4`, `xai`, and `gemini` are all accessed through the OpenAI SDK client.

### 2. Image Generation (via Replicate)

The project's image generation feature does not directly use OpenAI DALL-E. Instead, it calls models such as Flux, Imagen, and Nano Banana through the Replicate API. `imageModelResolver.ts` manages model registration and pricing configuration, including `openai/gpt-image-1.5` which is also accessed via Replicate.

### 3. Tool Use Compatibility

OpenAI's Function Calling and Claude's Tool Use are adapted through unified tool definitions in the project. Tool definitions use the `claudeDefinition` format and are converted to the `functions` format when sent to OpenAI.

### 4. Unified SSE Streaming Responses

The `fetchOpenAISSE` and `fetchLLMSSE` helper functions handle SSE streams for the OpenAI standard format and generic LLMs respectively, ensuring the frontend receives a consistent streaming data format.

## Pitfalls & Lessons Learned

1. **Large version gap**: `colleague-be` uses v4.x while `colleague-processes` uses v6.x. v6 has significant API changes (such as the Responses API); watch for compatibility issues between the two services.
2. **Chat Completions v2 compatibility**: GPT-4.1+ and gpt-4o-mini use new parameter naming (`max_completion_tokens` replaces `max_tokens`). The project auto-adapts via `normalizeChatCompletionsV2Payload`, but you need to continuously track OpenAI's API evolution.
3. **Azure OpenAI differences**: The Azure version requires an additional `api-version` query parameter and `api-key` header, and deployment names may differ from model names—requiring correct URL concatenation.
4. **Reasoning model limitations**: Reasoning models like o4-mini do not support the `temperature` parameter or `system` role messages [Inferred], requiring parameter cleanup before sending requests.

## Further Learning

- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [OpenAI Node.js SDK Guide](https://github.com/openai/openai-node)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [OpenAI Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)

## Related Technologies

- [Anthropic Claude](./anthropic-claude.md) - Primary AI provider
- [Google Gemini](./google-gemini.md) - Real-time voice and image generation
- [AWS Bedrock](./aws-bedrock.md) - Enterprise-grade multi-model gateway
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - Provider orchestration architecture
