# Anthropic Claude SDK

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.anthropic.com/ |
| 官方文档 | https://docs.anthropic.com/ |
| GitHub | https://github.com/anthropics/anthropic-sdk-node |
| 项目中的版本 | colleague-be: `0.56.0`, colleague-processes: `^0.71.2` |
| 所属层级 | AI 集成 |
| 许可证 | MIT |

## 是什么？

Anthropic Claude SDK (`@anthropic-ai/sdk`) 是 Anthropic 官方提供的 Node.js 客户端库，用于访问 Claude 系列大语言模型。它是 Colleague AI 平台的**主要 AI 供应商**，承担内容生成、评分、对话聊天、工具调用等核心 AI 功能。

核心特点：
- **Messages API**：支持多轮对话、系统提示词、流式输出
- **Tool Use / Function Calling**：允许模型调用外部工具完成复杂任务
- **多模型支持**：Claude Sonnet、Opus、Haiku 等不同规格模型按需选用

## 为什么选它？

| 维度 | Anthropic Claude | OpenAI GPT | Google Gemini |
|------|-----------------|------------|---------------|
| 教育内容质量 | 长文本输出稳定，指令遵循度高 | 通用性强但教育场景需更多 prompt 工程 | 多模态能力强，文本质量追赶中 |
| Tool Use 成熟度 | 原生支持，JSON Schema 定义清晰 | Function Calling 成熟 | 工具调用相对较新 |
| Token 上下文窗口 | 200K tokens (Sonnet 4) | 128K (GPT-4o) | 1M+ (Gemini 1.5) |
| 流式响应 | SSE 原生支持 | SSE 原生支持 | SSE 支持 |
| 安全性 | Constitutional AI，教育场景友好 | 内容过滤系统 | 安全过滤系统 |

选型理由：Claude 在教育内容生成场景的指令遵循和输出质量表现优异，加上 200K 上下文窗口能处理大量教学材料，Constitutional AI 的安全策略非常契合 K-12 教育平台需求。

## 在项目中怎么用的？

### 使用场景 1：多轮对话与流式响应

Claude 是 Colleague AI 聊天系统的主引擎。`chatV2` 控制器通过 `aiProviderHelper.ts` 判断供应商类型，对 Claude 调用 Messages API 进行流式响应：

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

消息历史通过 `processClaudeMessagesArray` 适配为 Claude 所需的交替 user/assistant 格式。

### 使用场景 2：Tool Use / Function Calling（13 个工具）

项目定义了 13 个可供 Claude 调用的工具，通过 `claudeDefinition` 属性提供 JSON Schema 格式的工具定义：

```
colleague-be/src/tools/
  ├── coreDocs.ts              # 核心文档搜索（ElasticSearch）
  ├── emotionDetectionChecker.ts # 情绪检测
  ├── praiseDetectionChecker.ts  # 表扬检测
  ├── fetchPages.ts            # 网页抓取
  ├── fetchSubtitle.ts         # 字幕提取
  ├── imageSearch.ts           # 图片搜索
  ├── scholarSearch.ts         # 学术搜索
  ├── webSearch.ts             # 网络搜索
  ├── generateImageTool.ts     # 图片生成（基础）
  ├── generateImageProTool.ts  # 图片生成（高级）
  ├── imageEditTool.ts         # 图片编辑
  ├── memoryPersonalization.ts # 记忆个性化
  └── youtubeScraper.ts        # YouTube 抓取
```

工具调用通过 `handleToolUse` 统一分发，最多执行 `MAX_TOOL_CALLS = 3` 次，超限后提示模型用已有结果回答。

### 使用场景 3：系统提示词架构

项目维护了丰富的系统提示词体系，按功能模块拆分：

```
colleague-be/src/prompts/
  ├── aiCommandPrompts.ts        # AI 命令提示词
  ├── brainstormIdeasPrompts.ts  # 头脑风暴
  ├── emotionDetectionPrompt.ts  # 情绪检测
  ├── gradingPrompt.ts           # 评分
  ├── imageToTextPrompt.ts       # 图像转文字
  ├── interactivePrompt.ts       # 交互式报告
  ├── interactiveUpdatePrompt.ts # 交互更新
  ├── liveChatPrompt.ts          # 实时聊天
  ├── nudgePrompts.ts            # 学生提醒
  ├── orgInsightsPrompt.ts       # 组织洞察
  ├── praiseDetectionPrompt.ts   # 表扬检测
  ├── slidesPrompts.ts           # 幻灯片生成
  ├── studentNudging.ts          # 学生推动
  └── shared/
      └── aiGrading/             # AI 评分共享模块
```

## 关键概念

### 1. AI Provider 动态配置
通过 `AIProviderModel`（ElasticSearch 索引 `colleague_ai_provider`）存储供应商配置，支持运行时切换模型、调整 temperature / max_tokens 等参数，无需重启服务。`AiProviderConfigCache` 提供缓存和跨实例 Redis 失效通知。

### 2. 消息格式适配
Claude Messages API 要求严格的 user/assistant 交替消息格式。`processClaudeMessagesArray` 负责合并连续同角色消息、确保首条消息来自 user。

### 3. Tool Use 生命周期
工具调用遵循：模型请求 → 执行工具 → 结果返回 → 模型继续生成的循环。每次工具调用都通过 SSE 实时推送工具名称和结果给前端展示。

### 4. Credit Token 计费
每次 AI 调用的 `inputTokens`、`outputTokens`、`cachedTokens` 被追踪记录，通过 `CREDIT_TOKEN_VALUE` 换算为用户信用额度消耗，实现按量计费。

### 5. 多模型选择策略
项目通过 `EAIProvider` 枚举管理多个 Claude 变体：直连 API (`claude`) 和 AWS Bedrock (`awsBedrockClaude`)，支持按场景灵活切换。

## 踩坑与经验

1. **版本差异管理**：`colleague-be` 使用 `0.56.0`，`colleague-processes` 使用 `^0.71.2`，两个服务的 SDK 版本不同。需注意 API 兼容性，尤其是 Tool Use 相关的类型定义变化。
2. **Tool Call 上限**：硬编码 `MAX_TOOL_CALLS = 3` 防止无限循环。超限后注入提示让模型用现有结果回答，而非直接截断。
3. **流式响应中断处理**：通过 `ongoingOperations` Map 跟踪活跃会话，支持用户中途取消。取消时需正确关闭 SSE 连接并保存已生成内容。
4. **消息历史逆序存储**：项目中消息历史按逆时间序存储（最新在前），调用 API 前需 reverse。这个设计对分页加载友好，但增加了 API 调用时的处理复杂度。

## 延伸学习

- [Anthropic Messages API Reference](https://docs.anthropic.com/en/api/messages)
- [Claude Tool Use Guide](https://docs.anthropic.com/en/docs/build-with-claude/tool-use)
- [Claude Prompt Engineering Guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering)
- [Anthropic SDK Node.js Changelog](https://github.com/anthropics/anthropic-sdk-node/blob/main/CHANGELOG.md)

## 关联技术

- [OpenAI](./openai.md) - 备选 AI 供应商，GPT-4 系列
- [Google Gemini](./google-gemini.md) - 实时语音聊天供应商
- [AWS Bedrock](./aws-bedrock.md) - 通过 Bedrock 调用 Claude 的企业方案
- [Claude Agent SDK](./claude-agent-sdk.md) - 自主 Agent 系统
- [BullMQ](../backend/bullmq.md) - AI 任务队列
- [AI Provider Orchestration](../architecture/ai-provider-orchestration.md) - 供应商编排架构
