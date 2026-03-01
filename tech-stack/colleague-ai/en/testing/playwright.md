# Playwright

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://playwright.dev/ |
| Documentation | https://playwright.dev/docs/intro |
| GitHub | https://github.com/microsoft/playwright |
| Version in Project | colleague-agent: `playwright` ^1.58.2; colleague-fe: `playwright` ^1.57.0 (devDependency), `@vitest/browser-playwright` ^4.0.17 |
| Layer | Testing / AI Agent Infrastructure |
| License | Apache-2.0 |

## What Is It?

Playwright is an end-to-end testing and browser automation framework developed by Microsoft, supporting the Chromium, Firefox, and WebKit browser engines. Core features:

- **Cross-browser Support**: A single API drives three major browser engines, including Apple's WebKit
- **Auto-waiting**: Intelligently waits for elements to become interactive before executing actions, reducing flaky tests
- **Multi-context Isolation**: Each test runs in an isolated browser context, completely isolated from one another

## Why Was It Chosen?

In Colleague AI, Playwright serves a dual role: as frontend testing infrastructure (the browser provider for Vitest browser mode) and as a runtime dependency for the Agent module (browser automation capabilities).

| Feature | Playwright | Cypress | Selenium |
|------|------------|---------|----------|
| Browser Support | Chromium + Firefox + WebKit | Chromium + Firefox | All |
| Execution Speed | Very fast (CDP protocol) | Fast | Slower |
| Auto-waiting | Built-in | Built-in | Manual |
| Multi-tab/Multi-window | Native support | Limited | Supported |
| Headless Mode | Native support | Native support | Requires configuration |
| Node.js Library Mode | Native support | Not supported | Requires WebDriver |
| Vitest Integration | @vitest/browser-playwright | None | None |
| Project Suitability | Dual-purpose: testing + Agent | Testing only | Testing only |

## How Is It Used in the Project?

### Use Case 1: Vitest Browser Testing Engine

Playwright serves as the underlying driver for Vitest browser mode, executing React component tests in real browsers:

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

In this role, Playwright is responsible for:
- Launching and managing browser instances (Chromium, Firefox, WebKit)
- Providing a real DOM environment for React component rendering
- Handling user interaction simulation (clicking, typing, scrolling, etc.)
- Collecting CSS computed styles for style assertions

Each test file renders components in a Playwright-managed browser page via the `render` function from `vitest-browser-react`:

```typescript
// Tests run in real browsers
import { render } from 'vitest-browser-react'
const screen = await render(<ActionButton>Click Me</ActionButton>)
await screen.getByRole('button').click()
// Can assert real computed styles
expect(screen.getByRole('button').element())
  .toHaveStyle({ backgroundColor: 'rgb(205, 222, 255)' })
```

### Use Case 2: Agent Runtime Browser Automation

In the colleague-agent module, Playwright serves as a production dependency (^1.58.2) providing browser automation capabilities. The Agent module is built with Claude Agent SDK, and Playwright provides Web interaction tools for the Agent.

The browser automation infrastructure support is evident from the Agent's Dockerfile:

```dockerfile
# colleague-agent/Dockerfile
FROM node:22-slim
RUN apt-get install -y --no-install-recommends \
    # Puppeteer / Chromium dependencies
    wget gnupg libnss3 libatk-bridge2.0-0 \
    libxkbcommon0 libxcomposite1 libxrandr2 \
    libgbm1 libasound2 libpangocairo-1.0-0 \
    libatk1.0-0 libcups2 libdrm2 ...
# Install Chrome browser
RUN npx puppeteer browsers install chrome
```

The Agent module installs both Playwright (^1.58.2) and Puppeteer (^23.0.0) browser automation libraries. Playwright can provide MCP (Model Context Protocol) tools for Claude Agent SDK, enabling the AI Agent to [Inferred]:
- Browse web pages and extract information
- Take web page screenshots for visual analysis
- Interact with web applications (fill forms, click buttons, etc.)
- Scrape and parse web content

The Agent's core runtime architecture is based on the Claude Agent SDK's `query` function:

```typescript
// colleague-agent/src/agent/run.ts
import { query, SDKUserMessage, HookInput, HookJSONOutput } from '@anthropic-ai/claude-agent-sdk'
```

Claude Agent SDK supports registering toolsets, and Playwright can serve as one of those toolsets, providing browser operation capabilities for the AI Agent [Inferred].

### Use Case 3: Cross-browser Compatibility Validation

Through Vitest's `instances` configuration, the project runs all tests simultaneously across three browser engines:

```
Test run → Playwright launches
  ├── Chromium instance → Runs all *.test.tsx
  ├── Firefox instance  → Runs all *.test.tsx
  └── WebKit instance   → Runs all *.test.tsx
```

This ensures behavioral consistency of the Colleague AI frontend across Chrome, Firefox, and Safari.

## Key Concepts

1. **Browser Provider**: `@vitest/browser-playwright` wraps Playwright as a Vitest browser provider, managing browser lifecycle
2. **Browser Context**: Each test runs in an isolated browser context, ensuring tests do not interfere with each other
3. **Headless Mode**: In headless mode, the browser does not display a GUI, suitable for CI/CD environments and saving resources
4. **Auto-waiting Mechanism**: Playwright automatically waits for elements to be visible and actionable before executing actions, reducing test flakiness
5. **Dual Dependency Versions**: Playwright ^1.57.0 in FE is used for testing (devDependency), while ^1.58.2 in Agent is used at runtime (dependency)

## Pitfalls & Lessons Learned

- **System Dependency Installation**: The Agent's Dockerfile installs numerous Chromium runtime dependencies (libnss3, libgbm1, etc.); missing any single one will prevent the browser from launching
- **Playwright vs Puppeteer Coexistence**: The Agent module depends on both Playwright and Puppeteer with overlapping functionality. Puppeteer is primarily used for Chrome screenshots (`npx puppeteer browsers install chrome`), while Playwright may be used for more complex web interaction scenarios
- **Browser Binary Management**: Playwright needs to download browser binaries; network availability should be ensured during Docker builds, or a cache layer should be used
- **Async API in Vitest Browser Mode**: In browser mode, all DOM interactions are asynchronous (require `await`), which differs from the synchronous API in jsdom environments
- **Test Performance**: Running tests in parallel across three browsers can strain CI resources; consider running only Chromium locally and all three in CI

## Further Learning

- [Playwright Documentation](https://playwright.dev/docs/intro) - Official getting started guide
- [Vitest Browser Mode](https://vitest.dev/guide/browser/) - Vitest browser mode integration
- [Playwright for Web Scraping](https://playwright.dev/docs/library) - Node.js library mode usage
- [Browser Testing Best Practices](https://playwright.dev/docs/best-practices) - Testing best practices

## Related Technologies

- [Vitest](./vitest.md) - Playwright serves as the engine for Vitest browser mode
- [Claude Agent SDK](../ai-integration/claude-agent-sdk.md) - Playwright provides browser tools for AI in the Agent
