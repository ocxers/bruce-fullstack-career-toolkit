# AI Provider Multi-Vendor Orchestration

## Overview

Colleague AI implements a flexible multi-AI-vendor orchestration system supporting OpenAI, Claude (Anthropic), Gemini (Google), AWS Bedrock, Azure OpenAI, xAI, and other providers. The system stores provider configurations in Elasticsearch, uses a multi-layer priority resolution logic (global type config > user > role > organization > default), combined with in-memory caching and Redis Pub/Sub cache invalidation, as well as credit-based usage tracking, to achieve per-organization, per-role, and per-user granularity for customized provider assignment and cost control.

## Architecture Design

```mermaid
flowchart TB
    subgraph Request["Request Entry"]
        Chat["AI Chat Request"]
        Agent["Agent Mode"]
        Image["Image Generation"]
        Diagram["Diagram Generation"]
    end

    subgraph Resolver["Provider Resolution Engine"]
        Config["AiProviderConfigCache<br/>(5min TTL)"]
        TypeCheck["Match by Message Type"]
        EnvCheck["Environment Variable Fallback"]
        UserCheck["User-Level Config"]
        RoleCheck["Role-Level Config"]
        OrgCheck["Organization-Level Config"]
        Default["Default Provider"]
    end

    subgraph Providers["AI Providers"]
        OpenAI["OpenAI<br/>GPT-4o / O4-Mini"]
        Claude["Anthropic Claude<br/>Sonnet / Opus"]
        Gemini["Google Gemini"]
        Bedrock["AWS Bedrock<br/>Claude"]
        Azure["Azure OpenAI"]
        XAI["xAI (Grok)"]
    end

    subgraph Tracking["Usage Tracking"]
        Credit["Credit System<br/>daily + monthly"]
        Sub["Subscription Check"]
        Socket["Socket.IO Notification"]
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

## Technology Components

| Technology | Role | Version |
|------------|------|---------|
| @anthropic-ai/sdk | Claude API client | 0.56.0 |
| openai | OpenAI official SDK | ^4.77.0 |
| @google/genai | Google Gemini SDK | ^1.30.0 |
| @aws-sdk/client-bedrock-runtime | Bedrock inference runtime | ^3.958.0 |
| @aws-sdk/client-bedrock | Bedrock management client | ^3.958.0 |
| Elasticsearch | Provider configuration storage | 8.4.0 |
| DataLoader | Batch loading parameter options | ^2.2.3 |

## Implementation Details

### Detail 1: Provider Enumeration and Default Configuration

The system pre-defines multiple AI provider types, each containing a complete configuration including model, API endpoint, temperature, etc.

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

// Default standard provider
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

// Default reasoning provider (Agent mode)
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

### Detail 2: Multi-Layer Priority Resolution Engine

Provider selection follows a strict priority chain: type-specific config > role-level > environment variable > user-level > role general > organization-level > global default.

```typescript
// colleague-be/src/utils/aiProviderResolver.ts
export async function resolveAiProvider(
  type: EMessageType, isAgentNew: boolean, user?: User
): Promise<AiProvider> {
  const aiProviderConfig = await AiProviderConfigCache.getConfig()
  const configKey = isAgentNew ? 'aiReasoningProvider' : 'aiProvider'

  // 1. Role-level type-specific config (e.g., GenerateInteractive)
  if (user?.roleId && type === EMessageType.GenerateInteractive) {
    const { data: [role] } = await RoleModel.getById(user.roleId)
    if (role?.generateInteractiveAiProvider) {
      selectedProviderName = role.generateInteractiveAiProvider
    }
  }
  // 2. Global type config aiProviderConfig[type]
  if (!selectedProviderName) selectedProviderName = aiProviderConfig[type]

  // 3. Environment variable fallback (specific types)
  if (!selectedProviderName) {
    if (type === EMessageType.GenerateDiagram)
      selectedProviderName = process.env.GENERATEDIAGRAM_AIPROVIDER
    if (type === EMessageType.EmotionDetection)
      selectedProviderName = process.env.EMOTION_DETECTION_AIPROVIDER
  }
  // 4. User > Role > Organization priority
  if (!selectedProviderName && user) {
    selectedProviderName = isAgentNew ? user.aiReasoningProvider : user.aiProvider
    if (!selectedProviderName && user.roleId) { /* check role */ }
    if (!selectedProviderName && user.organization) { /* check org */ }
  }
  // 5. Global default
  if (!selectedProviderName) selectedProviderName = aiProviderConfig[configKey]

  // O(1) lookup for complete provider config
  return AiProviderConfigCache.findAIProvider(selectedProviderName)
}
```

### Detail 3: Provider Config Cache with Cross-Instance Invalidation

`AiProviderConfigCache` maintains an in-memory cache with a 5-minute TTL, and achieves synchronized cache invalidation across multiple instances via Redis Pub/Sub.

```typescript
// colleague-be/src/utils/aiProviderResolver.ts
class AiProviderConfigCache {
  private static cache: Map<string, any> = new Map()
  private static aiProvidersMap: Map<string, AiProvider> = new Map()   // O(1) lookup by name
  private static aiProvidersByModel: Map<string, AiProvider> = new Map() // O(1) lookup by model
  private static readonly CACHE_TTL = 5 * 60 * 1000 // 5 minutes

  // Dual-index construction: by provider name and model name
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
  AiProviderConfigCache.invalidateCache()          // Invalidate local cache
  await publishCacheInvalidation.aiProviderConfig() // Notify other instances via Redis
  return res.data?.id
}
```

### Detail 4: Provider Client Factory

Dynamically creates the corresponding SDK client instance based on provider type.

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

### Detail 5: Credit-Based Usage Tracking

A three-tier credit system: daily credits (auto-recovery), monthly credits (overflow deduction), and extra credits (admin-allocated).

```typescript
// colleague-be/src/middleware/creditHandler.ts
export const getCreditsUsage = (
  monthlyLimit, dailyLimit, usages, extraCredit
) => {
  // Today's usage
  const todayUsage = usages
    .filter(u => isToday(u.date))
    .reduce((sum, e) => sum + e.totalToken, 0)

  const todayCreditUsed = Math.min(todayUsage, dailyLimit)
  const dailyRemaining = dailyLimit - todayCreditUsed

  // Monthly overflow calculation: daily excess above dailyLimit accumulates to monthly deduction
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

## Key Concepts

1. **Message-Type-Driven Selection**: Different AI features (chat, diagram generation, emotion detection, interactive generation) can be configured to use different providers, enabling function-level provider optimization
2. **Dual-Mode Providers**: Standard mode (`aiProvider`) and reasoning mode (`aiReasoningProvider`) are configured separately; Agent mode uses reasoning providers that support tool calling (e.g., O4-Mini)
3. **O(1) Provider Lookup**: Dual Map indexes (provider name + model name) enable constant-time provider configuration lookup, avoiding array traversal on every request
4. **Three-Tier Credit System**: Daily credits auto-recover each day; excess usage deducts from monthly credits; once monthly credits are exhausted, deductions come from admin-allocated extra credits
5. **SSE Rate-Limited Response**: When users reach their usage limit, the AI chat endpoint returns a `LIMIT_REACHED` error event via SSE, while simultaneously notifying the frontend to update the UI via Socket.IO

## Pitfalls & Lessons Learned

- **API Endpoint Differences**: OpenAI uses `/chat/completions`, Claude uses `/messages`, reasoning models use `/responses`, and Azure OpenAI requires an appended `api-version` query parameter -- these differences are unified in `getBaseAiUrl()`
- **Provider Hot-Switching**: After modifying provider configurations, all instances must be notified to invalidate caches via Redis Pub/Sub; otherwise different instances may use different provider configurations, leading to inconsistent user experiences
- **Annual Subscription Monthly Reset**: Annual subscription users' credits reset on the same day of each month based on the subscription date; edge cases must be handled for month-length differences (e.g., subscription date is the 31st but February only has 28 days)
- **Environment Variable Key Management**: API Keys are referenced indirectly via `apiKeyEnvName` environment variables rather than storing key values directly, keeping sensitive information out of provider configurations

## Further Learning

- [Anthropic Claude SDK](https://github.com/anthropics/anthropic-sdk-node)
- [OpenAI Node.js SDK](https://github.com/openai/openai-node)
- [Google AI SDK (@google/genai)](https://github.com/google/generative-ai-js)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/)
- [AI Provider Routing Patterns](https://www.anthropic.com/research/building-effective-agents)

## Related Technologies

- [Anthropic Claude](../ai-integration/anthropic-claude.md) - Claude SDK integration details
- [OpenAI](../ai-integration/openai.md) - OpenAI SDK integration details
- [Google Gemini](../ai-integration/google-gemini.md) - Gemini SDK integration details
- [AWS Bedrock](../ai-integration/aws-bedrock.md) - Bedrock integration details
