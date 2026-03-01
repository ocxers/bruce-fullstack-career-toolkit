# Claude Agent SDK

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.anthropic.com/ |
| 官方文档 | https://docs.anthropic.com/en/docs/agents |
| GitHub | https://github.com/anthropics/claude-code-sdk-python（参考实现） |
| 项目中的版本 | colleague-be (devDep): `^0.1.42`, colleague-agent: `^0.2.15` |
| 所属层级 | AI 集成 |
| 许可证 | MIT [推断] |

## 是什么？

Claude Agent SDK (`@anthropic-ai/claude-agent-sdk`) 是 Anthropic 提供的自主 Agent 框架，让 Claude 能够像开发者一样在工作区中自主执行复杂任务——读写文件、运行命令、调用工具、多轮迭代直到任务完成。在 Colleague AI 中，它驱动了**自主教育内容生成系统**，用于幻灯片制作、报告生成、课程规划等需要多步骤推理和文件输出的复杂教育任务。

核心特点：
- **自主多轮执行**：Agent 自主决定调用哪些工具、生成什么文件，无需人工逐步引导
- **工作区隔离**：每个任务在独立的文件系统工作区中运行，安全隔离
- **插件系统**：通过 `colleague-plugin` 提供领域特定的技能（Skills）和工具

## 为什么选它？

| 维度 | Claude Agent SDK | LangChain Agent | 自建 Agent 框架 |
|------|-----------------|----------------|----------------|
| 模型深度集成 | 原生 Claude 优化，权限控制精细 | 通用抽象，适配多模型 | 需自行实现 |
| 工具调用 | 内建文件 I/O、Shell、浏览器等 | 需手动接入每个工具 | 全部自建 |
| 工作区管理 | 原生工作区隔离 | 无内建支持 | 全部自建 |
| 流式输出 | AsyncIterable 原生流 | 回调模式 | 自行设计 |
| 维护负担 | Anthropic 官方维护 | 社区驱动 | 完全自维护 |

选型理由：Colleague AI 的核心需求是让 AI 自主完成教育内容创作——从理解需求、搜索资料、编写内容到生成 PPTX/DOCX 文件。Claude Agent SDK 提供的工作区隔离、工具调用、多轮执行正好匹配这一场景，避免了从零构建 Agent 框架的巨大工程量。

## 在项目中怎么用的？

### 使用场景 1：BullMQ 任务队列集成

Agent 作为独立的 `colleague-agent` 微服务运行，通过 BullMQ 消费 `agentJobQueue` 队列中的任务：

```typescript
// colleague-agent/src/index.ts
import { Worker } from 'bullmq'
import { runAgentJob } from './agent/run'

const worker = new Worker<JobQueuePayload>(
  'agentJobQueue',
  async (bullJob) => {
    await runAgentJob(bullJob.data)
  },
  { connection: { host, port }, concurrency: 50 }
)
```

每个任务包含用户输入、会话 ID、文档 ID 等上下文信息。Worker 并发度设为 50，支持高吞吐的任务处理。

### 使用场景 2：Agent Registry 配置化任务路由

项目实现了一套基于 YAML 配置的 Agent 注册表系统，根据任务 payload 自动匹配合适的 Agent 配置：

```typescript
// colleague-agent/src/agent/registry/AgentRegistry.ts
export class AgentRegistry {
  async initialize(): Promise<void> {
    // 1. 加载 toolsets.yaml — 工具集定义
    // 2. 加载 agents/registry.json — Agent 注册表
    // 3. 为每个 Agent 加载 YAML 配置
  }

  matchAgent(job: JobQueuePayload): AgentConfig | null {
    // 按 triggers.payloadMatch 条件匹配
    // 例如：lessonPlanId 存在 → slides agent
    //       docId 存在 → report agent
    //       默认 → chat agent
  }
}
```

每个 Agent 配置包含：
- **triggers** - 任务匹配条件
- **toolset** - 允许使用的工具集（可继承和覆盖）
- **skills** - 必需和可选的技能模块
- **prompt** - 提示词模板文件和变量
- **output** - 输出配置（文件/流式/无）
- **systemPrompt** - 系统提示词策略（full/minimal/custom）

### 使用场景 3：SDK Query 调用与流式处理

核心的 Agent 执行通过 `query()` 函数驱动，返回 `AsyncIterable` 流式消息：

```typescript
// colleague-agent/src/agent/run.ts
import { query } from '@anthropic-ai/claude-agent-sdk'

const stream = await queryWithRetry({
  prompt,
  options: {
    cwd: workspaceDir,
    model: selectedModel,            // 支持视觉模型动态切换
    maxTurns: config.claudeMaxTurns, // 最大交互轮数
    allowedTools,                     // 按 Agent 配置过滤工具
    systemPrompt,
    plugins: [{ type: 'local', path: config.colleaguePluginRoot }],
    permissionMode: 'bypassPermissions', // 无人值守模式
    canUseTool,                       // 用户交互回调（提问）
    hooks: { PreToolUse: [{ hooks: [preToolUseSkillLoaderHook] }] },
    ...(job.sessionId && { resume: job.sessionId })
  }
})

// 处理流式消息
for await (const message of stream) {
  if (message.type === 'assistant') { /* 文本/工具调用 */ }
  if (message.type === 'tool_result') { /* 工具执行结果 */ }
  if (message.type === 'result') {
    // 任务完成 — 记录 cost、duration、session_id
    break
  }
  // 通过 Redis Pub/Sub 实时推送到前端
  publishMessage(job.id, JSON.stringify({ format: 'claude-agent', message }))
}
```

### 使用场景 4：Skill 懒加载系统

Agent 支持按需加载可选技能模块，避免预加载所有技能到工作区：

```typescript
// PreToolUse hook 中检测工具调用引用的技能
const referencedSkills = extractReferencedSkills(toolName, toolInput)
const skillsToLoad = referencedSkills.filter(s => optionalSkillSet.has(s))

if (skillsToLoad.length > 0) {
  const loadResult = await SkillMaterializer.ensureSkillsLoaded(
    workspaceDir, skillsToLoad
  )
}
```

## 关键概念

### 1. 工作区（Workspace）

每个 Agent 任务在独立的文件系统目录中运行。`ensureWorkspaceIsReady` 负责：
- 创建工作区目录
- 复制所需的 Skills 文件（必需技能预加载，可选技能懒加载）
- 写入 `systemPrompt.txt` 和 `renderedPrompt.md` 供调试

Agent 在工作区中读写文件、执行命令，输出文件（如 `output/presentation.pptx`）被 output handler 收集并上传。

### 2. 多模型选择

Agent 根据输入内容自动选择模型：

```typescript
const needsVisionModel = hasImages || historyHasImages
const selectedModel = needsVisionModel
  ? config.claudeVisionModel  // 视觉模型
  : config.claudeModel         // 标准模型
```

通过 `CLAUDE_CODE_USE_BEDROCK=1` 环境变量，Agent 实际通过 AWS Bedrock 而非直连 API 调用 Claude。

### 3. 重试与容错

`queryWithRetry` 实现了指数退避重试（最多 3 次，初始 1 秒，最大 30 秒）。对于 SDK 进程退出后的 "exited with code 1" 错误，如果已收到 `result` 消息则视为成功，避免误报失败。

### 4. 用户交互（AskUserQuestion）

通过 `canUseTool` 回调，Agent 可以在执行中向用户提问并等待回答。支持预设答案（`presetAnswers`）用于恢复因超时中断的任务。

### 5. Output Handlers

任务完成后，output handler 负责收集和上传产物：
- `recordOutput` — 通用文件输出（HTML 报告等）
- `recordSlidesOutput` — PPTX 幻灯片输出
- 自动检测新增/修改的输出文件并上报

## 踩坑与经验

1. **进程退出误报**：Claude Agent SDK 的子进程在正常完成后可能以 code 1 退出。项目通过 `receivedResult` 标志区分真正的失败和正常退出后的进程清理错误，避免将成功任务标记为失败。
2. **版本差异**：`colleague-be` 中作为 devDependency 使用 `^0.1.42`（仅用于类型定义），`colleague-agent` 中作为 production dependency 使用 `^0.2.15`（实际运行 Agent）。两个版本的 API 可能有差异。
3. **Skill 加载竞态**：PreToolUse hook 和 canUseTool 回调都可能触发 Skill 懒加载，需通过 `loadedSkillSet` 集合防止重复加载。
4. **Workspace 日志系统**：每个任务都有完整的工作区日志（`workspaceLogger`），记录 prompt 解析、工具调用、Skill 加载、错误等关键事件，是生产环境调试的核心手段。
5. **并发控制**：BullMQ Worker 设置 `concurrency: 50`，但每个 Agent 任务会启动独立的 Claude 子进程。需要根据服务器资源（内存、CPU）调整并发度，避免 OOM。

## 延伸学习

- [Anthropic Agents Documentation](https://docs.anthropic.com/en/docs/agents)
- [Claude Code SDK Overview](https://docs.anthropic.com/en/docs/claude-code/sdk)
- [BullMQ Documentation](https://docs.bullmq.io/)
- [Playwright for Web Scraping](https://playwright.dev/)

## 关联技术

- [Anthropic Claude](./anthropic-claude.md) - Agent 底层使用的 AI 模型
- [AWS Bedrock](./aws-bedrock.md) - Agent 通过 Bedrock 调用 Claude
- [BullMQ](../backend/bullmq.md) - Agent 任务队列
- [OpenAI](./openai.md) - Reasoning 模型备选
