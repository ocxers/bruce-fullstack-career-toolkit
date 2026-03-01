# OpenAI SDK

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://openai.com/ |
| 官方文档 | https://platform.openai.com/docs |
| GitHub | https://github.com/openai/openai-node |
| 项目中的版本 | colleague-be: `^4.77.0`, colleague-processes: `^6.14.0` |
| 所属层级 | AI 集成 |
| 许可证 | Apache-2.0 |

## 是什么？

OpenAI Node.js SDK (`openai`) 是 OpenAI 官方客户端库，用于访问 GPT 系列模型、Reasoning 模型（o4-mini）及其他 OpenAI 服务。在 Colleague AI 中它作为**兼容层和备选供应商**，既承载原生 OpenAI 模型调用，也通过 OpenAI 兼容 API 格式统一接入 Azure OpenAI、xAI Grok 等第三方供应商。

核心特点：
- **Chat Completions API**：标准化的多轮对话接口，SSE 流式响应
- **OpenAI 兼容协议**：成为事实标准，Azure OpenAI / Gemini / Grok 均可通过同一客户端接入
- **Reasoning 模型**：o4-mini 等推理模型用于需要逻辑推理的 Agent 场景

## 为什么选它？

| 维度 | OpenAI SDK | 直接 HTTP 调用 | LangChain 封装 |
|------|-----------|---------------|----------------|
| 类型安全 | TypeScript 原生，完整类型定义 | 无类型保障 | 抽象层增加复杂度 |
| 兼容性 | Azure / Grok / 自定义端点均支持 | 需手动适配各家 API 差异 | 供应商抽象较重 |
| 流式支持 | 原生 SSE stream 支持 | 需手动解析 SSE | 额外抽象层 |
| 维护成本 | 官方维护，更新及时 | 自行维护 | 社区驱动，更新不确定 |

选型理由：OpenAI SDK 的 Chat Completions API 已成为行业事实标准。项目通过配置 `baseURL` 实现一套客户端接入多个兼容供应商（OpenAI / Azure / xAI），避免了为每家供应商维护独立客户端的成本。

## 在项目中怎么用的？

### 使用场景 1：多供应商兼容层

项目通过 `aiProviderHelper.ts` 中的 `getOpenAI()` 工厂函数，根据供应商配置动态创建 OpenAI 客户端实例：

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

  // Azure OpenAI 需要额外的 header 和 query 参数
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

### 使用场景 2：Chat Completions 与 Reasoning 模型

`openai.ts` 中的 `OpenAIProvider` 类封装了完整的对话生成逻辑，支持标准 Chat Completions 和新一代 Reasoning 模型（o4-mini）：

```typescript
// colleague-be/src/models/openai.ts（简化示意）
// Chat Completions v2：gpt-4.1+ 和 gpt-4o-mini 使用新参数格式
const isChatCompletionsV2Model = (model?: string) => {
  if (model?.includes('gpt-4o-mini')) return true
  const parsed = parseOpenAiModelVersion(model)
  return parsed && (parsed.major > 4 || (parsed.major === 4 && parsed.minor >= 1))
}

// v2 模型使用 max_completion_tokens 替代 max_tokens，移除 temperature
const normalizeChatCompletionsV2Payload = (data, model) => {
  if (!isChatCompletionsV2Model(model)) return
  data.max_completion_tokens = data.max_tokens
  delete data.max_tokens
  delete data.temperature
}
```

### 使用场景 3：默认 Reasoning 供应商

项目将 OpenAI o4-mini 配置为默认推理供应商，用于需要逻辑推理的 Agent 新架构场景：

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

## 关键概念

### 1. EAIProvider 枚举

项目通过枚举统一管理所有可选的 AI 供应商类型：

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

其中 `openai`、`azureOpenAI`、`openAi4`、`xai`、`gemini` 均通过 OpenAI SDK 客户端接入。

### 2. 图片生成（通过 Replicate）

项目的图片生成功能不直接使用 OpenAI DALL-E，而是通过 Replicate API 调用 Flux、Imagen、Nano Banana 等模型。`imageModelResolver.ts` 管理模型注册和价格配置，包括 `openai/gpt-image-1.5` 也是通过 Replicate 接入。

### 3. Tool Use 兼容

OpenAI 的 Function Calling 与 Claude 的 Tool Use 在项目中通过统一的工具定义适配。工具定义使用 `claudeDefinition` 格式，在发送给 OpenAI 时转换为 `functions` 格式。

### 4. SSE 流式响应统一

`fetchOpenAISSE` 和 `fetchLLMSSE` 两个辅助函数分别处理 OpenAI 标准格式和通用 LLM 的 SSE 流，确保前端接收到一致的流式数据格式。

## 踩坑与经验

1. **版本跨度大**：`colleague-be` 用 v4.x，`colleague-processes` 用 v6.x。v6 有较大的 API 变更（如 Responses API），需注意两个服务间的兼容性。
2. **Chat Completions v2 兼容**：GPT-4.1+ 和 gpt-4o-mini 使用新的参数命名（`max_completion_tokens` 替代 `max_tokens`），项目通过 `normalizeChatCompletionsV2Payload` 自动适配，但需要持续跟进 OpenAI 的 API 演进。
3. **Azure OpenAI 差异**：Azure 版本需要额外的 `api-version` query 参数和 `api-key` header，且部署名与模型名可能不同，需要在 URL 中正确拼接。
4. **Reasoning 模型限制**：o4-mini 等推理模型不支持 `temperature` 参数和 `system` 角色消息 [推断]，需要在请求前做参数清理。

## 延伸学习

- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [OpenAI Node.js SDK Guide](https://github.com/openai/openai-node)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [OpenAI Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)

## 关联技术

- [Anthropic Claude](./anthropic-claude.md) - 主要 AI 供应商
- [Google Gemini](./google-gemini.md) - 实时语音和图片生成
- [AWS Bedrock](./aws-bedrock.md) - 企业级多模型网关
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - 供应商编排架构
