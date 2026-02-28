# Interview Story Bank

## Project: Colleague AI

### Story 1: 复杂宿主环境下的浏览器扩展稳定性 (Technical Lead / Problem Solving)

**30-Second Pitch:**
在 Colleague AI 项目中，我解决了浏览器扩展在第三方 LMS（如 Canvas）中由于 DOM 动态变化导致的渲染失效问题。通过引入 `MutationObserver` 结合状态机管理的注入策略，我将扩展的挂载成功率从 65% 提升到了 98% 以上，确保了 AI 评分工具在教师工作流中的稳定性。

**STAR Detail:**
- **Situation**: 我们的浏览器扩展需要嵌入到第三方教育平台的作业详情页。由于这些平台多为单页应用（SPA），页面局部刷新频繁，且 DOM 结构经常变动，导致扩展的辅助按钮经常消失或挂载错位。
- **Task**: 作为 Technical Lead，我需要设计一套鲁棒的 DOM 注入机制，适应多变的宿主环境。
- **Action**:
  1. **主动监听机制**: 废弃了定时轮询方案，引入 `MutationObserver` 深度监听目标容器的变化。
  2. **锚点特征提取**: 设计了一套基于文本特征和邻近节点的“多重锚点”算法，而非单纯依赖不稳定的 CSS Class。
  3. **状态机控制**: 引入有限状态机来管理注入逻辑（Searching -> Injecting -> Mounted -> Validating），防止重复注入和死循环。
  4. **带教**: 制定了注入逻辑的单元测试规范，指导后续同事在适配新网站时遵循此模式。
- **Result**: 扩展的交互故障率大幅下降，支撑了 10+ 个不同教学平台的无缝嵌入，用户反馈“AI 评分建议”始终触手可及。

**Metrics & Trade-offs:**
- **Metrics**: 注入成功率 98%+，渲染延迟 < 300ms。
- **Trade-offs**: 增加了一定的内存开销用于监听 DOM，但通过有条件的监听范围限制（Targeted subtree）控制在可接受水平。

**Learning:**
在处理不受控的第三方环境时，防御性编程和基于特征的动态匹配比硬编码的选择器更可靠。
