# Tech: 多模型 AI 编排模式 (CN)

## Problem Statement
硬编码特定模型会导致成本不可控、单点故障及更新困难。

## Mental Model
构建 Adapter 层统一不同厂商协议，实现基于任务的动态路由和降级逻辑。这体现了 Ashby 要求的“通过抽象产生杠杆（Leverage）”的能力。

## How I Used It
- **Where**: `colleague-be`。
- **Why**: 实现工程杠杆，在不改代码的情况下切换最优模型。

## Pitfalls & Edge Cases
- **Provider API 不兼容**: 不同 Provider 的流式输出格式差异大（OpenAI 用 `delta`，Anthropic 用 `content_block_delta`），需要在 Adapter 层做统一序列化。
- **Token 计算差异**: 不同模型的 tokenizer 不同，相同文本的 token 数量差异可达 20-30%。成本估算和限流需要 per-provider 的 token counter。
- **Tool Calling 兼容性**: 并非所有模型都支持 function calling / tool use，且格式不同。Adapter 层需要做能力检测和 graceful degradation。
- **Fallback 链条过长**: 当主 Provider 和备选 Provider 连续失败时，长 fallback 链会导致响应延迟累积。需设置总超时和快速失败策略。
- **模型行为漂移**: Provider 更新模型版本后行为可能变化。需要版本锁定或 A/B 测试机制来检测回归。

## Trade-offs & Alternatives
| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|---------|
| 自建 Adapter 层 | 完全可控、轻量 | 维护成本随 Provider 增加 | 少量 Provider、定制需求高 |
| LangChain/LiteLLM | 生态丰富、开箱即用 | 抽象重、调试困难 | 快速原型、多 Provider |
| 云端 Gateway (AWS Bedrock) | 统一入口、运维简单 | 锁定云厂商、延迟可能增加 | 已重度依赖 AWS 的团队 |
| 直接 SDK 调用 | 最简单、无抽象开销 | 切换 Provider 需改业务代码 | 单 Provider 场景 |

**本项目选择自建 Adapter 层**: 因为需要精确控制 prompt routing、tool availability 和 fallback 策略，第三方框架难以满足产品级的细粒度控制需求。

## Practical Checklist
- [ ] 定义统一的 `ProviderAdapter` 接口 (chat, stream, tools)
- [ ] 每个 Provider 实现独立 Adapter，处理 API 差异
- [ ] 实现 Router 模块：根据任务类型/用户上下文选择 Provider + Model
- [ ] 实现 Fallback 链：主 Provider 失败时自动切换，设置总超时上限
- [ ] 统一流式输出格式，屏蔽 Provider 差异
- [ ] 实现 per-provider token 计数和成本追踪
- [ ] 配置化 prompt 模板，支持 per-task 的 system prompt 和 tool set
- [ ] 添加 Provider 健康检查和熔断机制
- [ ] 日志中标记实际使用的 Provider/Model，便于调试和审计

## Interview Q&A
- **Q: 为什么不直接用 LangChain？**
  - A: LangChain 的抽象层太重，调试困难，且在流式场景下的错误处理不够灵活。我们需要精确控制每个 Provider 的 prompt、tool 和 fallback 策略，自建轻量 Adapter 更适合产品级需求。
- **Q: 你的 Provider Routing 是怎么做的？**
  - A: 基于配置化规则。Router 根据任务类型（教案生成 vs 自动评分）、用户角色、组织配置和实时负载选择最优 Provider + Model 组合。规则支持热更新，无需重新部署。
- **Q: Fallback 机制是如何实现的？**
  - A: 每个任务类型定义一个 Provider 优先级链。当主 Provider 返回错误或超时时，自动切换到下一个。同时设置总超时上限，防止链式 fallback 导致的延迟累积。失败模式会被记录并触发告警。
- **Q: 如何处理不同模型的能力差异？**
  - A: Adapter 层维护一个能力矩阵（支持 tool calling? 支持 vision? 最大 token 数?）。Router 在选择模型前会检查该任务所需的能力是否被目标模型支持，不支持则跳过或降级。
- **Q: 这个架构如何应对新增 Provider？**
  - A: 只需要实现一个新的 Adapter 类并注册到 Router 即可。业务代码完全不需要改动。这正是 Provider-agnostic 设计的价值所在——增加新能力不需要修改现有代码。

## Used In Projects
- [Colleague AI](../../projects/colleagueai/output/project-retrospective.cn.md)
