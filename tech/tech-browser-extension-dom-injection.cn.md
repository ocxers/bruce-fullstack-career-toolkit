# Tech: 浏览器扩展与第三方页面注入 (CN)

## Problem Statement
将 AI 能力嵌入到第三方平台（如 Canvas），要求在不破坏宿主功能的前提下注入 UI 并提取内容。

## Mental Model
通过 Content Script 注入 Shadow DOM 以隔离样式，利用 MutationObserver 监听页面变化。

## How I Used It
- **Where**: `colleague-chat-extension`。
- **Why**: 教师无需离开当前平台即可获得 AI 辅助。

## Pitfalls & Edge Cases
- **SPA 路由变化**: 单页应用通过 History API 切换页面不会触发 Content Script 重新加载。需要监听 `popstate` 和 `pushState` 拦截。
- **Shadow DOM 隔离不完全**: 某些全局样式（如 `font-family` 继承）会穿透 Shadow DOM。需要显式重置根元素样式。
- **CSP 限制**: 目标页面的 Content Security Policy 可能阻止内联脚本或外部资源加载。需要通过 `manifest.json` 的 `content_security_policy` 配置解决。
- **iframe 嵌套**: LMS 页面常用 iframe 嵌套。Content Script 默认不注入 iframe，需要在 manifest 中配置 `all_frames: true`。
- **DOM 竞态**: 页面尚未渲染完成时就尝试注入，导致锚点找不到。需要实现基于 MutationObserver 的"等待+注入"模式。
- **内存泄漏**: MutationObserver 的 callback 引用外部状态时，页面卸载后未 disconnect 会导致内存泄漏。

## Trade-offs & Alternatives
| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|---------|
| Content Script + Shadow DOM | 样式隔离好、生命周期可控 | 实现复杂、调试困难 | 需要在目标页面嵌入复杂 UI |
| iframe 注入 | 完全隔离、独立运行 | 通信成本高、无法访问宿主 DOM | 独立功能模块 |
| Popup 扩展 | 开发简单、无宿主影响 | 无法嵌入页面、交互割裂 | 轻量工具型扩展 |
| Side Panel API | Chrome 原生支持、稳定 | 浏览器兼容性有限 | Chrome 114+ 环境 |

**本项目选择 Content Script + Shadow DOM**: 因为核心需求是让教师"不离开当前页面"就能使用 AI 能力。iframe 会增加通信复杂度，Popup 会打断工作流。

## Practical Checklist
- [ ] 使用 Shadow DOM (`attachShadow({mode: 'open'})`) 隔离注入 UI 的样式
- [ ] 通过 MutationObserver 监听目标容器，实现动态注入
- [ ] 实现 FSM 管理注入生命周期 (Searching → Injecting → Mounted → Validating)
- [ ] 设计多重锚点匹配算法，避免依赖不稳定的 CSS Class
- [ ] 配置 `all_frames: true` 处理 iframe 嵌套场景
- [ ] 监听 `popstate` / `pushState` 处理 SPA 路由变化
- [ ] 实现 disconnect 逻辑防止 MutationObserver 内存泄漏
- [ ] 使用 `runtime.sendMessage` / `runtime.onMessage` 建立 content↔background 通信协议

## Interview Q&A
- **Q: 为什么选择 Shadow DOM 而不是 iframe 来注入 UI？**
  - A: Shadow DOM 可以直接访问宿主页面 DOM（如提取作业内容），而 iframe 需要跨域通信。同时 Shadow DOM 实现了样式隔离，不会影响宿主页面的样式。
- **Q: MutationObserver 的性能开销大吗？如何优化？**
  - A: 性能开销取决于观察范围。我通过限制 `subtree` 的深度和 `attributeFilter` 来缩小监听范围。同时使用 `debounce` 合并高频 mutation 回调，避免不必要的重新注入。
- **Q: 如何处理第三方页面的 DOM 结构变化？**
  - A: 设计了"多重锚点"匹配算法，基于文本特征和邻近节点定位而非硬编码 CSS 选择器。当主锚点失效时，自动回退到次级锚点。同时通过 FSM 管理注入状态，防止重复注入。
- **Q: Content Script 和 Background Script 之间如何通信？**
  - A: 使用 Chrome Runtime Messaging API。定义了一套请求/响应协议，Content Script 发送页面上下文（如当前学生作业内容），Background Script 调用后端 AI 服务并将流式结果通过 Port 长连接推回 Content Script。
- **Q: 你们如何测试浏览器扩展？**
  - A: 分三层：1) 单元测试覆盖注入逻辑和锚点匹配算法；2) 集成测试使用 Puppeteer 模拟真实页面环境；3) 手工回归测试覆盖不同 LMS 平台。E2E 自动化是目前的改进方向。

## Used In Projects
- [Colleague AI](../../projects/colleagueai/output/project-retrospective.cn.md)
