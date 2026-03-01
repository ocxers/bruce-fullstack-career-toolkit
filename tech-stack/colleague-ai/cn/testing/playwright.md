# Playwright

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://playwright.dev/ |
| 官方文档 | https://playwright.dev/docs/intro |
| GitHub | https://github.com/microsoft/playwright |
| 项目中的版本 | colleague-agent: `playwright` ^1.58.2；colleague-fe: `playwright` ^1.57.0（devDependency），`@vitest/browser-playwright` ^4.0.17 |
| 所属层级 | 测试 / AI Agent 基础设施 |
| 许可证 | Apache-2.0 |

## 是什么？

Playwright 是 Microsoft 开发的端到端测试和浏览器自动化框架，支持 Chromium、Firefox 和 WebKit 三大浏览器引擎。核心特点：

- **跨浏览器支持**：单一 API 驱动三大浏览器引擎，包括 Apple 的 WebKit
- **自动等待**：智能等待元素可交互后再执行操作，减少 flaky test
- **多上下文隔离**：每个测试在独立的浏览器上下文中运行，彼此完全隔离

## 为什么选它？

Colleague AI 中 Playwright 承担双重角色：既是前端测试基础设施（Vitest 浏览器模式的提供者），又是 Agent 模块的运行时依赖（浏览器自动化能力）。

| 特性 | Playwright | Cypress | Selenium |
|------|------------|---------|----------|
| 浏览器支持 | Chromium + Firefox + WebKit | Chromium + Firefox | 全部 |
| 执行速度 | 极快（CDP 协议） | 快 | 较慢 |
| 自动等待 | 内置 | 内置 | 需手动 |
| 多标签/多窗口 | 原生支持 | 有限 | 支持 |
| 无头模式 | 原生支持 | 原生支持 | 需配置 |
| Node.js 库模式 | 原生支持 | 不支持 | 需 WebDriver |
| Vitest 集成 | @vitest/browser-playwright | 无 | 无 |
| 项目适用性 | 测试 + Agent 双用途 | 仅测试 | 仅测试 |

## 在项目中怎么用的？

### 使用场景 1：Vitest 浏览器测试引擎

Playwright 作为 Vitest 浏览器模式的底层驱动，在真实浏览器中执行 React 组件测试：

```typescript
// colleague-fe/vitest.config.mts
import { playwright } from '@vitest/browser-playwright'

export default defineConfig({
  test: {
    browser: {
      enabled: true,
      headless: true,
      provider: playwright(),
      instances: [
        { browser: 'chromium' },
        { browser: 'firefox' },
        { browser: 'webkit' }
      ]
    }
  }
})
```

在这个角色中，Playwright 负责：
- 启动和管理浏览器实例（Chromium、Firefox、WebKit）
- 提供真实的 DOM 环境供 React 组件渲染
- 处理用户交互模拟（点击、输入、滚动等）
- 收集 CSS computed style 用于样式断言

每个测试文件通过 `vitest-browser-react` 的 `render` 函数在 Playwright 管理的浏览器页面中渲染组件：

```typescript
// 测试在真实浏览器中运行
import { render } from 'vitest-browser-react'
const screen = await render(<ActionButton>Click Me</ActionButton>)
await screen.getByRole('button').click()
// 可以断言真实的 computed style
expect(screen.getByRole('button').element())
  .toHaveStyle({ backgroundColor: 'rgb(205, 222, 255)' })
```

### 使用场景 2：Agent 运行时浏览器自动化

在 colleague-agent 模块中，Playwright 作为生产依赖（^1.58.2）提供浏览器自动化能力。Agent 模块使用 Claude Agent SDK 构建 AI Agent，Playwright 为 Agent 提供 Web 交互工具。

从 Agent 的 Dockerfile 可以看出浏览器自动化的基础设施支持：

```dockerfile
# colleague-agent/Dockerfile
FROM node:22-slim
RUN apt-get install -y --no-install-recommends \
    # Puppeteer / Chromium 依赖
    wget gnupg libnss3 libatk-bridge2.0-0 \
    libxkbcommon0 libxcomposite1 libxrandr2 \
    libgbm1 libasound2 libpangocairo-1.0-0 \
    libatk1.0-0 libcups2 libdrm2 ...
# 安装 Chrome 浏览器
RUN npx puppeteer browsers install chrome
```

Agent 模块同时安装了 Playwright（^1.58.2）和 Puppeteer（^23.0.0）两个浏览器自动化库。Playwright 可以为 Claude Agent SDK 提供 MCP（Model Context Protocol）工具，使 AI Agent 能够 [推断]：
- 浏览网页并提取信息
- 截取网页截图用于视觉分析
- 与 Web 应用交互（填写表单、点击按钮等）
- 抓取和解析网页内容

Agent 的核心运行时架构基于 Claude Agent SDK 的 `query` 函数：

```typescript
// colleague-agent/src/agent/run.ts
import { query, SDKUserMessage, HookInput, HookJSONOutput } from '@anthropic-ai/claude-agent-sdk'
```

Claude Agent SDK 支持注册工具集（toolsets），Playwright 可以作为其中一个工具集，为 AI Agent 提供浏览器操作能力 [推断]。

### 使用场景 3：跨浏览器兼容性验证

通过 Vitest 的 `instances` 配置，项目在三个浏览器引擎上同时运行所有测试：

```
测试运行 → Playwright 启动
  ├── Chromium 实例 → 运行所有 *.test.tsx
  ├── Firefox 实例  → 运行所有 *.test.tsx
  └── WebKit 实例   → 运行所有 *.test.tsx
```

这确保了 Colleague AI 前端在 Chrome、Firefox 和 Safari 上的行为一致性。

## 关键概念

1. **Browser Provider**：`@vitest/browser-playwright` 将 Playwright 封装为 Vitest 的浏览器提供者，负责浏览器生命周期管理
2. **Browser Context**：每个测试在隔离的浏览器上下文中运行，保证测试之间互不干扰
3. **Headless Mode**：无头模式下浏览器不显示 GUI，适合 CI/CD 环境，节省资源
4. **自动等待机制**：Playwright 自动等待元素可见、可操作后再执行动作，减少测试不稳定性
5. **双依赖版本**：FE 中 Playwright ^1.57.0 用于测试（devDependency），Agent 中 ^1.58.2 用于运行时（dependency）

## 踩坑与经验

- **系统依赖安装**：Agent 的 Dockerfile 中安装了大量 Chromium 运行时依赖（libnss3、libgbm1 等），缺少任何一个都会导致浏览器无法启动
- **Playwright vs Puppeteer 共存**：Agent 模块同时依赖 Playwright 和 Puppeteer，两者功能重叠。Puppeteer 主要用于 Chrome 截图（`npx puppeteer browsers install chrome`），Playwright 可能用于更复杂的 Web 交互场景
- **浏览器二进制管理**：Playwright 需要下载浏览器二进制文件，在 Docker 构建时应确保网络可用或使用缓存层
- **Vitest 浏览器模式的异步 API**：在浏览器模式下，所有 DOM 交互都是异步的（需要 `await`），这与 jsdom 环境下的同步 API 不同
- **测试性能**：三浏览器并行测试可能对 CI 资源造成压力，可以考虑在本地只运行 Chromium，CI 中运行全部三种

## 延伸学习

- [Playwright Documentation](https://playwright.dev/docs/intro) - 官方入门指南
- [Vitest Browser Mode](https://vitest.dev/guide/browser/) - Vitest 浏览器模式集成
- [Playwright for Web Scraping](https://playwright.dev/docs/library) - Node.js 库模式使用
- [Browser Testing Best Practices](https://playwright.dev/docs/best-practices) - 测试最佳实践

## 关联技术

- [Vitest](./vitest.md) - Playwright 作为 Vitest 浏览器模式的引擎
- [Claude Agent SDK](../ai-integration/claude-agent-sdk.md) - Agent 中 Playwright 为 AI 提供浏览器工具
