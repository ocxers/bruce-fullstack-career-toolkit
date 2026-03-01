# AI Provider 多供应商编排

## 概述

Colleague AI 实现了一套灵活的多 AI 供应商编排系统，支持 OpenAI、Claude (Anthropic)、Gemini (Google)、AWS Bedrock、Azure OpenAI、xAI 等多个供应商。系统通过 Elasticsearch 存储供应商配置，多层优先级解析逻辑（全局类型配置 > 用户 > 角色 > 组织 > 默认），结合内存缓存和 Redis Pub/Sub 的缓存失效机制，以及 credit-based 用量追踪，实现了按组织、角色、用户粒度的供应商定制化分配和成本控制。

## 架构设计

```mermaid
flowchart TB
    subgraph Request["请求入口"]
        Chat["AI Chat 请求"]
        Agent["Agent 模式"]
        Image["图片生成"]
        Diagram["图表生成"]
    end

    subgraph Resolver["Provider 解析引擎"]
        Config["AiProviderConfigCache<br/>(5min TTL)"]
        TypeCheck["按消息类型匹配"]
        EnvCheck["环境变量回退"]
        UserCheck["用户级配置"]
        RoleCheck["角色级配置"]
        OrgCheck["组织级配置"]
        Default["默认供应商"]
    end

    subgraph Providers["AI 供应商"]
        OpenAI["OpenAI<br/>GPT-4o / O4-Mini"]
        Claude["Anthropic Claude<br/>Sonnet / Opus"]
        Gemini["Google Gemini"]
        Bedrock["AWS Bedrock<br/>Claude"]
        Azure["Azure OpenAI"]
        XAI["xAI (Grok)"]
    end

    subgraph Tracking["用量追踪"]
        Credit["Credit 系统<br/>daily + monthly"]
        Sub["订阅检查"]
        Socket["Socket.IO 通知"]
    end

    Chat --> Resolver
    Agent --> Resolver
    Image --> Resolver
    Diagram --> Resolver

    Config --> TypeCheck
    TypeCheck --> EnvCheck
    EnvCheck --> UserCheck
    UserCheck --> RoleCheck
    RoleCheck --> OrgCheck
    OrgCheck --> Default

    Resolver --> Providers
    Providers --> Tracking
    Credit --> Sub
    Sub -->|LIMIT_REACHED| Socket
```

## 技术组成

| 技术 | 角色 | 版本 |
|------|------|------|
| @anthropic-ai/sdk | Claude API 客户端 | 0.56.0 |
| openai | OpenAI 官方 SDK | ^4.77.0 |
| @google/genai | Google Gemini SDK | ^1.30.0 |
| @aws-sdk/client-bedrock-runtime | Bedrock 推理运行时 | ^3.958.0 |
| @aws-sdk/client-bedrock | Bedrock 管理客户端 | ^3.958.0 |
| Elasticsearch | 供应商配置存储 | 8.4.0 |
| DataLoader | 批量加载参数选项 | ^2.2.3 |

## 实现细节

### 细节 1：供应商枚举与默认配置

系统预置了多种 AI 供应商类型，每个供应商包含模型、API 端点、温度等完整配置。

```typescript
// colleague-be/src/utils/aiProviderHelper.ts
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

// 默认标准供应商
export const defaultAiProvider = {
  provider: 'openai',
  model: 'gpt-3.5-turbo-16k',
  baseUrl: 'https://api.openai.com/v1',
  apiKeyEnvName: 'OPENAI_API_KEY',
  temperature: 0.5,
  top_p: 1,
  frequency_penalty: 1,
  presence_penalty: 1
}

// 默认推理供应商 (Agent 模式)
export const defaultAiReasoningProvider = {
  provider: 'openAiO4Mini',
  model: 'o4-mini',
  baseUrl: 'https://api.openai.com/v1',
  apiKeyEnvName: 'OPENAI_API_KEY',
  temperature: 0.3,
  max_tokens: 4096,
  supportsToolCall: true
}
```

### 细节 2：多层优先级解析引擎

供应商选择遵循严格的优先级链：类型特定配置 > 角色级 > 环境变量 > 用户级 > 角色通用 > 组织级 > 全局默认。

```typescript
// colleague-be/src/utils/aiProviderResolver.ts
export async function resolveAiProvider(
  type: EMessageType, isAgentNew: boolean, user?: User
): Promise<AiProvider> {
  const aiProviderConfig = await AiProviderConfigCache.getConfig()
  const configKey = isAgentNew ? 'aiReasoningProvider' : 'aiProvider'

  // 1. 角色级类型特定配置（如 GenerateInteractive）
  if (user?.roleId && type === EMessageType.GenerateInteractive) {
    const { data: [role] } = await RoleModel.getById(user.roleId)
    if (role?.generateInteractiveAiProvider) {
      selectedProviderName = role.generateInteractiveAiProvider
    }
  }
  // 2. 全局类型配置 aiProviderConfig[type]
  if (!selectedProviderName) selectedProviderName = aiProviderConfig[type]

  // 3. 环境变量回退（特定类型）
  if (!selectedProviderName) {
    if (type === EMessageType.GenerateDiagram)
      selectedProviderName = process.env.GENERATEDIAGRAM_AIPROVIDER
    if (type === EMessageType.EmotionDetection)
      selectedProviderName = process.env.EMOTION_DETECTION_AIPROVIDER
  }
  // 4. 用户 > 角色 > 组织 优先级
  if (!selectedProviderName && user) {
    selectedProviderName = isAgentNew ? user.aiReasoningProvider : user.aiProvider
    if (!selectedProviderName && user.roleId) { /* 查角色 */ }
    if (!selectedProviderName && user.organization) { /* 查组织 */ }
  }
  // 5. 全局默认
  if (!selectedProviderName) selectedProviderName = aiProviderConfig[configKey]

  // O(1) 查找完整供应商配置
  return AiProviderConfigCache.findAIProvider(selectedProviderName)
}
```

### 细节 3：供应商配置缓存与跨实例失效

`AiProviderConfigCache` 维护 5 分钟 TTL 的内存缓存，通过 Redis Pub/Sub 实现多实例间的缓存同步失效。

```typescript
// colleague-be/src/utils/aiProviderResolver.ts
class AiProviderConfigCache {
  private static cache: Map<string, any> = new Map()
  private static aiProvidersMap: Map<string, AiProvider> = new Map()   // O(1) 按名称查找
  private static aiProvidersByModel: Map<string, AiProvider> = new Map() // O(1) 按模型查找
  private static readonly CACHE_TTL = 5 * 60 * 1000 // 5 minutes

  // 双索引构建：按 provider 名称和 model 名称
  private static buildAIProviderMaps(providers: AiProvider[]): void {
    this.aiProvidersMap.clear()
    this.aiProvidersByModel.clear()
    providers.forEach((provider) => {
      if (provider.provider) this.aiProvidersMap.set(provider.provider, provider)
      if (provider.model) this.aiProvidersByModel.set(provider.model, provider)
    })
  }

  static invalidateCache(): void {
    this.cache.clear()
    this.aiProvidersMap.clear()
    this.aiProvidersByModel.clear()
    this.lastUpdate = 0
  }
}

// colleague-be/src/models/AIProviderModel.ts
static update = async (req, item) => {
  const res = await ESHelpers.update(req, AIProviderModel.indexName, item)
  AiProviderConfigCache.invalidateCache()          // 本地缓存失效
  await publishCacheInvalidation.aiProviderConfig() // Redis 通知其他实例
  return res.data?.id
}
```

### 细节 4：供应商客户端工厂

根据供应商类型动态创建对应的 SDK 客户端实例。

```typescript
// colleague-be/src/utils/aiProviderHelper.ts
export const getOpenAI = (myAiProvider?: AiProvider) => {
  const providerOption = getActivatedAiProvider(myAiProvider)
  const apiKey = process.env[providerOption.apiKeyEnvName]

  if (isAzureOpenAi(myAiProvider)) {
    return new OpenAI({
      apiKey,
      baseURL: providerOption.baseUrl,
      defaultQuery: { 'api-version': providerOption.apiVersion },
      defaultHeaders: { 'api-key': apiKey }
    })
  }
  return new OpenAI({ apiKey, baseURL: providerOption.baseUrl })
}

export const getClaudeAI = (myAiProvider?: AiProvider) => {
  const providerOption = getActivatedAiProvider(myAiProvider)
  return new Anthropic({
    apiKey: process.env[providerOption.apiKeyEnvName]
  })
}
```

### 细节 5：Credit-Based 用量追踪

三层额度体系：每日额度（自动恢复）、月度额度（溢出扣除）、额外额度（管理员分配）。

```typescript
// colleague-be/src/middleware/creditHandler.ts
export const getCreditsUsage = (
  monthlyLimit, dailyLimit, usages, extraCredit
) => {
  // 今日用量
  const todayUsage = usages
    .filter(u => isToday(u.date))
    .reduce((sum, e) => sum + e.totalToken, 0)

  const todayCreditUsed = Math.min(todayUsage, dailyLimit)
  const dailyRemaining = dailyLimit - todayCreditUsed

  // 月度溢出计算：每天超出 dailyLimit 的部分累加到月度扣除
  const { totalMonthlyDeduction, totalExtraDeduction } =
    calculateDailyOverflows(usages, dailyLimit, monthlyLimit, extraCredit)

  return {
    dailyRemaining,
    monthlyRemaining: monthlyLimit - totalMonthlyDeduction,
    totalRemaining: dailyRemaining + monthlyRemaining + extraCreditRemaining,
    totalUsed: todayCreditUsed + totalMonthlyDeduction + totalExtraDeduction
  }
}
```

## 关键概念

1. **消息类型驱动选择**：不同的 AI 功能（聊天、图表生成、情感检测、互动生成）可以配置使用不同的供应商，实现功能级别的供应商优化
2. **双模式供应商**：标准模式 (`aiProvider`) 和推理模式 (`aiReasoningProvider`) 分别配置，Agent 模式使用支持 tool calling 的推理供应商（如 O4-Mini）
3. **O(1) 供应商查找**：通过双 Map 索引（provider 名称 + model 名称）实现常量时间的供应商配置查找，避免在每次请求时遍历数组
4. **三层额度体系**：每日额度按天自动恢复，超出部分从月度额度扣除，月度额度耗尽后从管理员分配的额外额度扣除
5. **SSE 限流响应**：当用户达到用量上限时，AI 聊天接口通过 SSE 返回 `LIMIT_REACHED` 错误事件，同时通过 Socket.IO 通知前端更新 UI

## 踩坑与经验

- **API 端点差异处理**：OpenAI 使用 `/chat/completions`，Claude 使用 `/messages`，推理模型使用 `/responses`，Azure OpenAI 需要附加 `api-version` 查询参数，这些差异在 `getBaseAiUrl()` 中统一处理
- **供应商热切换**：修改供应商配置后需通过 Redis Pub/Sub 通知所有实例失效缓存，否则不同实例可能使用不同的供应商配置，导致用户体验不一致
- **年度订阅月度重置**：年度订阅用户的额度按订阅日期的每月同一天重置，需处理大月/小月的日期差异（如订阅日为 31 号但 2 月只有 28 天）
- **环境变量密钥管理**：API Key 通过 `apiKeyEnvName` 间接引用环境变量，而非直接存储密钥值，供应商配置中不包含敏感信息

## 延伸学习

- [Anthropic Claude SDK](https://github.com/anthropics/anthropic-sdk-node)
- [OpenAI Node.js SDK](https://github.com/openai/openai-node)
- [Google AI SDK (@google/genai)](https://github.com/google/generative-ai-js)
- [AWS Bedrock 文档](https://docs.aws.amazon.com/bedrock/latest/userguide/)
- [AI Provider 路由模式](https://www.anthropic.com/research/building-effective-agents)

## 关联技术

- [Anthropic Claude](../ai-integration/anthropic-claude.md) - Claude SDK 集成细节
- [OpenAI](../ai-integration/openai.md) - OpenAI SDK 集成细节
- [Google Gemini](../ai-integration/google-gemini.md) - Gemini SDK 集成细节
- [AWS Bedrock](../ai-integration/aws-bedrock.md) - Bedrock 集成细节
