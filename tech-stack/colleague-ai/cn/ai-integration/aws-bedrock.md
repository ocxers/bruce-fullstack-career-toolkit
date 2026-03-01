# AWS Bedrock

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://aws.amazon.com/bedrock/ |
| 官方文档 | https://docs.aws.amazon.com/bedrock/ |
| GitHub | https://github.com/aws/aws-sdk-js-v3 |
| 项目中的版本 | `@aws-sdk/client-bedrock`: `^3.958.0`, `@aws-sdk/client-bedrock-runtime`: `^3.958.0` |
| 所属层级 | AI 集成 |
| 许可证 | Apache-2.0 |

## 是什么？

AWS Bedrock 是 Amazon 提供的全托管 AI 模型服务平台，允许通过统一 API 访问来自 Anthropic、Meta、Amazon 等多家供应商的基础模型。在 Colleague AI 中，Bedrock 作为**企业级 Claude 接入通道**，通过 Converse API 调用 Claude 模型，同时获得 AWS 的安全合规、凭证管理和推理配置优化等企业级能力。

核心特点：
- **Converse API**：统一的多模型对话接口，抽象底层模型差异
- **推理配置文件**（Inference Profiles）：按需吞吐量管理，自动匹配最优部署
- **Prompt Caching**：通过 `cachePoint` 缓存系统提示和历史消息，降低延迟和成本

## 为什么选它？

| 维度 | AWS Bedrock | 直连 Anthropic API | Azure OpenAI |
|------|------------|-------------------|--------------|
| Claude 模型访问 | Claude Sonnet / Opus / Haiku | 完整 Claude 系列 | 不提供 Claude |
| 企业合规 | SOC 2, HIPAA, FedRAMP | 标准 API | SOC 2, HIPAA |
| 凭证管理 | IAM / Bearer Token，无需暴露 API Key | 需管理 API Key | Azure AD |
| 成本优化 | 推理配置文件 + Prompt Caching | 标准计费 | PTU 预留 |
| 多模型灵活性 | Claude + Llama + Amazon 模型 | 仅 Claude | 仅 OpenAI 模型 |

选型理由：Colleague AI 运行在 AWS 基础设施上，使用 Bedrock 可以将 Claude 调用纳入统一的 AWS 安全体系和成本管理。Converse API 的统一接口简化了多模型切换，Prompt Caching 在教育场景的长系统提示下显著降低成本。

## 在项目中怎么用的？

### 使用场景 1：流式对话与工具调用

`AwsBedrockClaude` 类封装了 Bedrock Converse Stream API 的完整流式对话流程，包括工具调用循环：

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

    // 工具调用循环：最多 MAX_TOOL_CALLS(3) 次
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
      // 处理流式事件...
    }
  }
}
```

### 使用场景 2：Claude 工具定义转换

项目维护了 Anthropic 格式的工具定义，在 Bedrock 调用时自动转换为 Converse API 格式：

```typescript
// Claude 工具定义 → Bedrock 工具定义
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

所有 13 个工具（webSearch、coreDocs、imageSearch 等）通过此转换后注入 Bedrock 请求。

### 使用场景 3：推理配置文件自动匹配

`BedrockInferenceProfileService` 自动为模型查找最优推理配置文件，解决 Claude Sonnet 4.5 等新模型需要使用推理配置文件才能按需调用的问题：

```typescript
// colleague-be/src/services/BedrockInferenceProfileService.ts
export class BedrockInferenceProfileService {
  private static profileCache = new NodeCache({ stdTTL: 86400 }) // 24h 缓存

  static async getInferenceProfileForModel(
    modelId: string, region: string
  ): Promise<string> {
    // 1. 查缓存
    // 2. 调用 ListInferenceProfilesCommand
    // 3. 通过 extractModelBaseName 模糊匹配模型
    // 4. 返回 inferenceProfileId，缓存 24 小时
    // 5. 匹配不到则降级使用原始 modelId
  }

  // 提取基础模型名：
  // 'anthropic.claude-sonnet-4-5-20250929-v1:0' → 'claude-sonnet-4-5'
  private static extractModelBaseName(modelId: string): string { ... }
}
```

## 关键概念

### 1. Converse API vs Invoke Model

Bedrock 提供两种调用方式：底层的 `InvokeModel` 和高层的 `Converse`。项目选择 Converse API 因为它抽象了不同模型的请求/响应格式差异，使 Claude、Llama 等模型共享同一调用接口。

### 2. Prompt Caching（缓存点）

项目在三个位置插入 `cachePoint`：
- 系统提示末尾
- 工具定义列表末尾
- 倒数第二条消息（缓存历史对话）

```typescript
system: [{ text: systemPrompt }, { cachePoint: { type: 'default' } }]
tools.push({ cachePoint: { type: 'default' } })
prepared[prepared.length - 2].content.push({ cachePoint: { type: 'default' } })
```

这确保了重复的系统提示、工具定义和大部分历史消息只需处理一次。

### 3. SSE 兼容输出

Bedrock 的流式响应格式与 OpenAI 不同。`AwsBedrockClaude` 将 Bedrock 事件转换为 OpenAI 兼容的 SSE 格式输出，使前端无需关心底层供应商差异：

```typescript
function createSSEMessage(id, model, data) {
  return `data: ${JSON.stringify({
    id, object: 'chat.completion.chunk',
    created: Math.floor(Date.now() / 1000),
    model, ...data
  })}\n\n`
}
```

### 4. Bearer Token 认证

项目使用 `AWS_BEARER_TOKEN_BEDROCK` 环境变量进行认证，而非标准的 IAM Access Key。这适用于跨账号访问或通过 API Key 方式使用 Bedrock 的场景。

## 踩坑与经验

1. **消息格式严格性**：Bedrock Converse API 要求第一条消息必须是 `user` 角色。项目通过 `processBedrockMessagesArray` 在消息列表开头插入占位 user 消息 `{ text: '.' }` 来满足要求。
2. **推理配置文件匹配**：新模型（如 Claude Sonnet 4.5）需要推理配置文件才能使用按需吞吐量。`extractModelBaseName` 使用正则提取模型基础名（去除日期和版本号），但匹配逻辑可能在模型命名规则变化时失效。
3. **工具调用不合并消息**：与直连 Claude API 不同，Bedrock 的工具调用消息（tool_use / tool_result）必须保持独立的 user/assistant 对，不能合并连续同角色消息。
4. **Stop Reason 映射**：Bedrock 使用 `tool_use`、`max_tokens`、`stop_sequence` 作为停止原因，需映射为 OpenAI 兼容的 `tool_calls`、`length`、`stop`。
5. **24 小时推理配置缓存**：NodeCache 设置了 86400 秒 TTL，AWS 端的配置变更不会立即生效。需在部署新模型时考虑缓存刷新。

## 延伸学习

- [AWS Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)
- [Bedrock Inference Profiles](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles.html)
- [Bedrock Prompt Caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)
- [AWS SDK v3 for JavaScript](https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/)

## 关联技术

- [Anthropic Claude](./anthropic-claude.md) - Bedrock 上运行的主要模型
- [OpenAI](./openai.md) - 备选供应商（非 Bedrock）
- [Claude Agent SDK](./claude-agent-sdk.md) - Agent 系统也通过 Bedrock 调用 Claude
- [AWS Services](../devops/aws-services.md) - S3、SES 等 AWS 服务
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - 供应商编排架构
