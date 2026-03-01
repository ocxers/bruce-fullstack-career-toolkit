# AWS Bedrock

## Basic Information

| Property | Value |
|----------|-------|
| Official Website | https://aws.amazon.com/bedrock/ |
| Documentation | https://docs.aws.amazon.com/bedrock/ |
| GitHub | https://github.com/aws/aws-sdk-js-v3 |
| Version in Project | `@aws-sdk/client-bedrock`: `^3.958.0`, `@aws-sdk/client-bedrock-runtime`: `^3.958.0` |
| Layer | AI Integration |
| License | Apache-2.0 |

## What Is It?

AWS Bedrock is Amazon's fully managed AI model service platform that allows access to foundation models from multiple providers—including Anthropic, Meta, and Amazon—through a unified API. In Colleague AI, Bedrock serves as the **enterprise-grade Claude access channel**, calling Claude models through the Converse API while gaining enterprise capabilities such as AWS security compliance, credential management, and inference configuration optimization.

Key features:
- **Converse API**: A unified multi-model conversation interface that abstracts away underlying model differences
- **Inference Profiles**: On-demand throughput management with automatic optimal deployment matching
- **Prompt Caching**: Cache system prompts and message history via `cachePoint` to reduce latency and cost

## Why Was It Chosen?

| Dimension | AWS Bedrock | Direct Anthropic API | Azure OpenAI |
|-----------|------------|---------------------|--------------|
| Claude model access | Claude Sonnet / Opus / Haiku | Full Claude lineup | Claude not available |
| Enterprise compliance | SOC 2, HIPAA, FedRAMP | Standard API | SOC 2, HIPAA |
| Credential management | IAM / Bearer Token, no API Key exposure needed | API Key management required | Azure AD |
| Cost optimization | Inference Profiles + Prompt Caching | Standard billing | PTU reserved |
| Multi-model flexibility | Claude + Llama + Amazon models | Claude only | OpenAI models only |

Selection rationale: Colleague AI runs on AWS infrastructure, and using Bedrock brings Claude invocations into a unified AWS security framework and cost management system. The Converse API's unified interface simplifies multi-model switching, and Prompt Caching significantly reduces costs for the long system prompts common in educational scenarios.

## How Is It Used in the Project?

### Use Case 1: Streaming Conversations and Tool Calling

The `AwsBedrockClaude` class encapsulates the complete streaming conversation flow using the Bedrock Converse Stream API, including the tool calling loop:

```typescript
// colleague-be/src/controllers/awsBedrockClaude/awsBedrockClaude.ts
class AwsBedrockClaude {
  private bedrockRuntimeClient: BedrockRuntimeClient

  constructor(region: string) {
    this.bedrockRuntimeClient = new BedrockRuntimeClient({ region })
  }

  streamChatCompletion = async ({ messages, res, aiProvider, ... }) => {
    const modelId = await BedrockInferenceProfileService
      .getInferenceProfileForModel(aiProvider.model, this.region)

    // Tool calling loop: up to MAX_TOOL_CALLS (3) times
    for (let toolCallCount = 0; toolCallCount <= MAX_TOOL_CALLS + 1; toolCallCount++) {
      const command = new ConverseStreamCommand({
        modelId,
        messages: preparedMessages,
        system: [{ text: systemPrompt }, { cachePoint: { type: 'default' } }],
        inferenceConfig: {
          maxTokens: aiProvider.max_tokens,
          temperature: aiProvider.temperature,
        },
        ...(toolConfig && { toolConfig: currentToolConfig })
      })

      const response = await this.bedrockRuntimeClient.send(command)
      // Process streaming events...
    }
  }
}
```

### Use Case 2: Claude Tool Definition Conversion

The project maintains tool definitions in Anthropic format, which are automatically converted to Converse API format during Bedrock calls:

```typescript
// Claude tool definition → Bedrock tool definition
function convertClaudeToolToBedrock(claudeTool: AnthropicTool): Tool {
  return {
    toolSpec: {
      name: claudeTool.name,
      description: claudeTool.description,
      inputSchema: {
        json: claudeTool.input_schema as DocumentType
      }
    }
  }
}
```

All 13 tools (webSearch, coreDocs, imageSearch, etc.) are injected into Bedrock requests after this conversion.

### Use Case 3: Automatic Inference Profile Matching

`BedrockInferenceProfileService` automatically finds the optimal inference profile for a model, solving the issue where newer models like Claude Sonnet 4.5 require inference profiles for on-demand invocation:

```typescript
// colleague-be/src/services/BedrockInferenceProfileService.ts
export class BedrockInferenceProfileService {
  private static profileCache = new NodeCache({ stdTTL: 86400 }) // 24h cache

  static async getInferenceProfileForModel(
    modelId: string, region: string
  ): Promise<string> {
    // 1. Check cache
    // 2. Call ListInferenceProfilesCommand
    // 3. Fuzzy-match model via extractModelBaseName
    // 4. Return inferenceProfileId, cache for 24 hours
    // 5. Fall back to original modelId if no match found
  }

  // Extract base model name:
  // 'anthropic.claude-sonnet-4-5-20250929-v1:0' → 'claude-sonnet-4-5'
  private static extractModelBaseName(modelId: string): string { ... }
}
```

## Key Concepts

### 1. Converse API vs Invoke Model

Bedrock provides two invocation methods: the low-level `InvokeModel` and the high-level `Converse`. The project chose the Converse API because it abstracts away request/response format differences between models, allowing Claude, Llama, and other models to share a single calling interface.

### 2. Prompt Caching (Cache Points)

The project inserts `cachePoint` at three locations:
- End of the system prompt
- End of the tool definition list
- Second-to-last message (caching conversation history)

```typescript
system: [{ text: systemPrompt }, { cachePoint: { type: 'default' } }]
tools.push({ cachePoint: { type: 'default' } })
prepared[prepared.length - 2].content.push({ cachePoint: { type: 'default' } })
```

This ensures that repetitive system prompts, tool definitions, and most of the message history only need to be processed once.

### 3. SSE-compatible Output

Bedrock's streaming response format differs from OpenAI's. `AwsBedrockClaude` converts Bedrock events into an OpenAI-compatible SSE format, so the frontend doesn't need to worry about the underlying provider differences:

```typescript
function createSSEMessage(id, model, data) {
  return `data: ${JSON.stringify({
    id, object: 'chat.completion.chunk',
    created: Math.floor(Date.now() / 1000),
    model, ...data
  })}\n\n`
}
```

### 4. Bearer Token Authentication

The project uses the `AWS_BEARER_TOKEN_BEDROCK` environment variable for authentication instead of standard IAM Access Keys. This is suitable for cross-account access or scenarios where Bedrock is used via an API Key approach.

## Pitfalls & Lessons Learned

1. **Strict message format requirements**: The Bedrock Converse API requires the first message to be in the `user` role. The project satisfies this requirement by inserting a placeholder user message `{ text: '.' }` at the beginning of the message list via `processBedrockMessagesArray`.
2. **Inference profile matching**: Newer models (e.g., Claude Sonnet 4.5) require inference profiles to use on-demand throughput. `extractModelBaseName` uses regex to extract the base model name (stripping dates and version numbers), but the matching logic may break when model naming conventions change.
3. **No message merging for tool calls**: Unlike the direct Claude API, Bedrock's tool call messages (tool_use / tool_result) must maintain independent user/assistant pairs and cannot merge consecutive same-role messages.
4. **Stop reason mapping**: Bedrock uses `tool_use`, `max_tokens`, and `stop_sequence` as stop reasons, which need to be mapped to OpenAI-compatible `tool_calls`, `length`, and `stop`.
5. **24-hour inference profile cache**: NodeCache is set with an 86400-second TTL, meaning configuration changes on the AWS side won't take effect immediately. Cache refresh should be considered when deploying new models.

## Further Learning

- [AWS Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)
- [Bedrock Inference Profiles](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles.html)
- [Bedrock Prompt Caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)
- [AWS SDK v3 for JavaScript](https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/)

## Related Technologies

- [Anthropic Claude](./anthropic-claude.md) - Primary model running on Bedrock
- [OpenAI](./openai.md) - Alternative provider (not via Bedrock)
- [Claude Agent SDK](./claude-agent-sdk.md) - Agent system also calls Claude through Bedrock
- [AWS Services](../devops/aws-services.md) - S3, SES, and other AWS services
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - Provider orchestration architecture
