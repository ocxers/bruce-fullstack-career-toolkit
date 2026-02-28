# Tech: AI Provider Orchestration (EN)

## Problem Statement
Hardcoding models leads to uncontrollable costs, SPOFs, and update friction.

## Mental Model
Building an Adapter layer to unify protocols, enabling task-based dynamic routing and fallback. This represents the "leveraging abstractions" Ashby looks for in engineers.

## How I Used It
- **Where**: `colleague-be`.
- **Why**: Achieved engineering leverage by switching optimal models without code changes.

## Pitfalls & Edge Cases
- **Provider API incompatibilities**: Different providers use different streaming formats (OpenAI uses `delta`, Anthropic uses `content_block_delta`). The Adapter layer must normalize serialization.
- **Token counting differences**: Different models use different tokenizers; the same text can vary 20-30% in token count. Cost estimation and rate limiting need per-provider token counters.
- **Tool calling compatibility**: Not all models support function calling / tool use, and formats differ. The Adapter layer needs capability detection and graceful degradation.
- **Long fallback chains**: When primary and secondary providers fail consecutively, cumulative latency from chained fallbacks degrades UX. Set overall timeout and fast-fail strategies.
- **Model behavior drift**: Provider model version updates can change behavior. Need version pinning or A/B testing to detect regressions.

## Trade-offs & Alternatives
| Approach | Pros | Cons | Best For |
|----------|------|------|----------|
| Custom Adapter layer | Full control, lightweight | Maintenance scales with providers | Few providers, high customization |
| LangChain/LiteLLM | Rich ecosystem, ready-to-use | Heavy abstraction, hard to debug | Rapid prototyping, many providers |
| Cloud gateway (AWS Bedrock) | Unified entry, simple ops | Vendor lock-in, potential latency | Teams heavily invested in AWS |
| Direct SDK calls | Simplest, no abstraction overhead | Provider switch requires code changes | Single-provider scenarios |

**Why custom Adapter layer**: We needed precise control over prompt routing, tool availability, and fallback strategies. Third-party frameworks couldn't satisfy product-level fine-grained control requirements.

## Practical Checklist
- [ ] Define unified `ProviderAdapter` interface (chat, stream, tools)
- [ ] Implement independent Adapter per provider, handling API differences
- [ ] Build Router module: select Provider + Model based on task type / user context
- [ ] Implement Fallback chain: auto-switch on primary failure, set total timeout cap
- [ ] Normalize streaming output format across providers
- [ ] Implement per-provider token counting and cost tracking
- [ ] Configure prompt templates supporting per-task system prompts and tool sets
- [ ] Add provider health checks and circuit breaker patterns
- [ ] Log actual Provider/Model used per request for debugging and auditing

## Interview Q&A
- **Q: Why not just use LangChain?**
  - A: LangChain's abstraction layer is too heavy and difficult to debug, especially for streaming error handling. We needed precise control over each provider's prompts, tools, and fallback strategies. A lightweight custom Adapter better serves product-level requirements.
- **Q: How does your Provider Routing work?**
  - A: Configuration-driven rules. The Router selects the optimal Provider + Model combination based on task type (lesson generation vs. auto-grading), user role, organization config, and real-time load. Rules support hot-reload without redeployment.
- **Q: How is the Fallback mechanism implemented?**
  - A: Each task type defines a provider priority chain. When the primary provider returns an error or times out, it auto-switches to the next one. A total timeout cap prevents cumulative fallback latency. Failure patterns are logged and trigger alerts.
- **Q: How do you handle capability differences across models?**
  - A: The Adapter layer maintains a capability matrix (supports tool calling? vision? max tokens?). The Router checks whether the target model supports the task's required capabilities before selection, skipping or degrading gracefully if not.
- **Q: How does this architecture handle adding a new provider?**
  - A: Just implement a new Adapter class and register it with the Router. Business code requires zero changes. This is the core value of Provider-agnostic design—adding new capabilities doesn't require modifying existing code.

## Used In Projects
- [Colleague AI](../../projects/colleagueai/output/project-retrospective.en.md)
