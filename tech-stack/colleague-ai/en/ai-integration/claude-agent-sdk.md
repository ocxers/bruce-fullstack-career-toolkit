# Claude Agent SDK

## Basic Information

| Property | Value |
|----------|-------|
| Official Website | https://www.anthropic.com/ |
| Documentation | https://docs.anthropic.com/en/docs/agents |
| GitHub | https://github.com/anthropics/claude-code-sdk-python (reference implementation) |
| Version in Project | colleague-be (devDep): `^0.1.42`, colleague-agent: `^0.2.15` |
| Layer | AI Integration |
| License | MIT [Inferred] |

## What Is It?

The Claude Agent SDK (`@anthropic-ai/claude-agent-sdk`) is an autonomous Agent framework provided by Anthropic that enables Claude to independently execute complex tasks within a workspace—much like a developer—reading and writing files, running commands, calling tools, and iterating across multiple turns until the task is complete. In Colleague AI, it powers the **autonomous educational content generation system**, handling slides creation, report generation, lesson planning, and other complex educational tasks that require multi-step reasoning and file output.

Key features:
- **Autonomous multi-turn execution**: The Agent autonomously decides which tools to call and what files to generate, without requiring step-by-step human guidance
- **Workspace isolation**: Each task runs in an independent filesystem workspace with secure isolation
- **Plugin system**: Domain-specific Skills and tools are provided through `colleague-plugin`

## Why Was It Chosen?

| Dimension | Claude Agent SDK | LangChain Agent | Custom Agent Framework |
|-----------|-----------------|----------------|------------------------|
| Model deep integration | Native Claude optimization, fine-grained permission control | Generic abstraction, adapts to multiple models | Must implement from scratch |
| Tool calling | Built-in file I/O, Shell, browser, etc. | Must manually integrate each tool | All custom-built |
| Workspace management | Native workspace isolation | No built-in support | All custom-built |
| Streaming output | AsyncIterable native stream | Callback pattern | Design from scratch |
| Maintenance burden | Officially maintained by Anthropic | Community-driven | Entirely self-maintained |

Selection rationale: Colleague AI's core requirement is letting AI autonomously complete educational content creation—from understanding requirements, searching for materials, writing content, to generating PPTX/DOCX files. The Claude Agent SDK's workspace isolation, tool calling, and multi-turn execution are a perfect match for this scenario, avoiding the massive engineering effort of building an Agent framework from scratch.

## How Is It Used in the Project?

### Use Case 1: BullMQ Task Queue Integration

The Agent runs as an independent `colleague-agent` microservice, consuming tasks from the `agentJobQueue` queue via BullMQ:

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

Each task contains user input, conversation ID, document ID, and other contextual information. Worker concurrency is set to 50, supporting high-throughput task processing.

### Use Case 2: Configuration-driven Agent Registry Task Routing

The project implements a YAML configuration-based Agent registry system that automatically matches the appropriate Agent configuration based on the task payload:

```typescript
// colleague-agent/src/agent/registry/AgentRegistry.ts
export class AgentRegistry {
  async initialize(): Promise<void> {
    // 1. Load toolsets.yaml — toolset definitions
    // 2. Load agents/registry.json — Agent registry
    // 3. Load YAML configuration for each Agent
  }

  matchAgent(job: JobQueuePayload): AgentConfig | null {
    // Match by triggers.payloadMatch conditions
    // e.g.: lessonPlanId exists → slides agent
    //       docId exists → report agent
    //       default → chat agent
  }
}
```

Each Agent configuration includes:
- **triggers** - Task matching conditions
- **toolset** - Allowed tool sets (with inheritance and overrides)
- **skills** - Required and optional skill modules
- **prompt** - Prompt template files and variables
- **output** - Output configuration (file/stream/none)
- **systemPrompt** - System prompt strategy (full/minimal/custom)

### Use Case 3: SDK Query Invocation and Stream Processing

The core Agent execution is driven by the `query()` function, which returns an `AsyncIterable` stream of messages:

```typescript
// colleague-agent/src/agent/run.ts
import { query } from '@anthropic-ai/claude-agent-sdk'

const stream = await queryWithRetry({
  prompt,
  options: {
    cwd: workspaceDir,
    model: selectedModel,            // Supports dynamic vision model switching
    maxTurns: config.claudeMaxTurns, // Maximum interaction turns
    allowedTools,                     // Tools filtered by Agent configuration
    systemPrompt,
    plugins: [{ type: 'local', path: config.colleaguePluginRoot }],
    permissionMode: 'bypassPermissions', // Unattended mode
    canUseTool,                       // User interaction callback (questions)
    hooks: { PreToolUse: [{ hooks: [preToolUseSkillLoaderHook] }] },
    ...(job.sessionId && { resume: job.sessionId })
  }
})

// Process streaming messages
for await (const message of stream) {
  if (message.type === 'assistant') { /* text/tool calls */ }
  if (message.type === 'tool_result') { /* tool execution results */ }
  if (message.type === 'result') {
    // Task complete — record cost, duration, session_id
    break
  }
  // Push to frontend in real time via Redis Pub/Sub
  publishMessage(job.id, JSON.stringify({ format: 'claude-agent', message }))
}
```

### Use Case 4: Lazy Skill Loading System

The Agent supports on-demand loading of optional skill modules, avoiding preloading all skills into the workspace:

```typescript
// PreToolUse hook detects skills referenced by tool calls
const referencedSkills = extractReferencedSkills(toolName, toolInput)
const skillsToLoad = referencedSkills.filter(s => optionalSkillSet.has(s))

if (skillsToLoad.length > 0) {
  const loadResult = await SkillMaterializer.ensureSkillsLoaded(
    workspaceDir, skillsToLoad
  )
}
```

## Key Concepts

### 1. Workspace

Each Agent task runs in an independent filesystem directory. `ensureWorkspaceIsReady` is responsible for:
- Creating the workspace directory
- Copying required Skills files (required skills preloaded, optional skills lazy-loaded)
- Writing `systemPrompt.txt` and `renderedPrompt.md` for debugging

The Agent reads and writes files, executes commands within the workspace, and output files (e.g., `output/presentation.pptx`) are collected by the output handler and uploaded.

### 2. Multi-model Selection

The Agent automatically selects models based on input content:

```typescript
const needsVisionModel = hasImages || historyHasImages
const selectedModel = needsVisionModel
  ? config.claudeVisionModel  // Vision model
  : config.claudeModel         // Standard model
```

Through the `CLAUDE_CODE_USE_BEDROCK=1` environment variable, the Agent actually calls Claude via AWS Bedrock rather than the direct API.

### 3. Retry and Fault Tolerance

`queryWithRetry` implements exponential backoff retry (up to 3 attempts, initial 1 second, maximum 30 seconds). For "exited with code 1" errors after the SDK process exits, if a `result` message has already been received, it is treated as successful to avoid false failure reports.

### 4. User Interaction (AskUserQuestion)

Through the `canUseTool` callback, the Agent can ask users questions and wait for answers during execution. Preset answers (`presetAnswers`) are supported for resuming tasks interrupted by timeouts.

### 5. Output Handlers

After task completion, output handlers are responsible for collecting and uploading artifacts:
- `recordOutput` — General file output (HTML reports, etc.)
- `recordSlidesOutput` — PPTX slide output
- Automatically detects newly created/modified output files and reports them

## Pitfalls & Lessons Learned

1. **False failure from process exit**: The Claude Agent SDK's subprocess may exit with code 1 after normal completion. The project distinguishes between genuine failures and post-completion process cleanup errors using the `receivedResult` flag, preventing successful tasks from being marked as failed.
2. **Version differences**: In `colleague-be` it's used as a devDependency at `^0.1.42` (only for type definitions), while in `colleague-agent` it's a production dependency at `^0.2.15` (actually running the Agent). The two versions may have API differences.
3. **Skill loading race condition**: Both the PreToolUse hook and the canUseTool callback can trigger lazy skill loading, requiring a `loadedSkillSet` set to prevent duplicate loading.
4. **Workspace logging system**: Each task has a complete workspace log (`workspaceLogger`) that records prompt parsing, tool calls, skill loading, errors, and other key events—this is the core debugging tool in production environments.
5. **Concurrency control**: The BullMQ Worker is set to `concurrency: 50`, but each Agent task launches an independent Claude subprocess. Concurrency should be adjusted based on server resources (memory, CPU) to avoid OOM.

## Further Learning

- [Anthropic Agents Documentation](https://docs.anthropic.com/en/docs/agents)
- [Claude Code SDK Overview](https://docs.anthropic.com/en/docs/claude-code/sdk)
- [BullMQ Documentation](https://docs.bullmq.io/)
- [Playwright for Web Scraping](https://playwright.dev/)

## Related Technologies

- [Anthropic Claude](./anthropic-claude.md) - The underlying AI model used by the Agent
- [AWS Bedrock](./aws-bedrock.md) - Agent calls Claude through Bedrock
- [BullMQ](../backend/bullmq.md) - Agent task queue
- [OpenAI](./openai.md) - Alternative reasoning model
