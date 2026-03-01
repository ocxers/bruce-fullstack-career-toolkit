# Vitest

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://vitest.dev/ |
| 官方文档 | https://vitest.dev/guide/ |
| GitHub | https://github.com/vitest-dev/vitest |
| 项目中的版本 | `vitest` ^4.0.17, `@vitest/browser-playwright` ^4.0.17, `@vitest/coverage-istanbul` ^4.0.17, `@vitest/ui` ^4.0.17, `vitest-browser-react` ^2.0.2 |
| 所属层级 | 测试 |
| 许可证 | MIT |

## 是什么？

Vitest 是一个由 Vite 驱动的下一代单元测试框架，提供与 Vite 开发体验一致的极速测试执行。核心特点：

- **Vite 原生集成**：复用 Vite 的配置和插件系统，零额外配置
- **兼容 Jest API**：API 与 Jest 高度兼容，迁移成本极低
- **浏览器模式**：通过 `@vitest/browser-playwright` 在真实浏览器中运行组件测试

## 为什么选它？

Colleague AI 前端使用 Vite 作为构建工具，Vitest 是其天然搭配。项目利用浏览器模式测试 React 组件在真实 DOM 环境中的行为。

| 特性 | Vitest | Jest | Mocha |
|------|--------|------|-------|
| Vite 集成 | 原生支持 | 需适配 | 需适配 |
| 速度 | 极快（ESM + HMR） | 中等 | 中等 |
| 浏览器测试 | @vitest/browser | jsdom 模拟 | 需 Karma |
| TypeScript | 原生支持 | 需 ts-jest | 需配置 |
| UI 面板 | @vitest/ui | 无 | 无 |
| 覆盖率 | Istanbul / v8 | 内置 | 需 nyc |
| 项目适用性 | Vite 项目，真实浏览器测试 | CRA 项目 | 较老项目 |

## 在项目中怎么用的？

### 使用场景 1：Vitest 配置与浏览器模式

项目的 Vitest 配置定义在独立的 `vitest.config.mts` 中，启用了真实浏览器测试和 Istanbul 覆盖率：

```typescript
// colleague-fe/vitest.config.mts
import { resolve } from 'path'
import react from '@vitejs/plugin-react'
import envCompatible from 'vite-plugin-env-compatible'
import handlebars from 'vite-plugin-handlebars'
import Markdown, { Mode } from 'vite-plugin-markdown'
import svgrPlugin from 'vite-plugin-svgr'
import viteTsconfigPaths from 'vite-tsconfig-paths'
import { defineConfig } from 'vitest/config'
import { playwright } from '@vitest/browser-playwright'

export default defineConfig({
  plugins: [
    react(),
    Markdown({ mode: [Mode.HTML, Mode.TOC, Mode.MARKDOWN] }),
    viteTsconfigPaths(),
    svgrPlugin(),
    handlebars({ partialDirectory: resolve(__dirname, 'src/partials') }),
    envCompatible({ prefix: 'REACT_APP_', mountedPath: 'process.env', ignoreProcessEnv: true })
  ],
  test: {
    coverage: {
      provider: 'istanbul',       // 使用 Istanbul 作为覆盖率引擎
      enabled: true,
      include: ['src/**/*.{ts,tsx}']
    },
    browser: {
      enabled: true,              // 启用浏览器模式
      headless: true,             // 无头模式运行
      provider: playwright(),     // 使用 Playwright 作为浏览器提供者
      instances: [
        { browser: 'chromium' },  // 跨浏览器测试
        { browser: 'firefox' },
        { browser: 'webkit' }
      ]
    }
  }
})
```

关键配置要点：
- **浏览器模式**替代了传统的 jsdom，组件在 Chromium、Firefox、WebKit 三个真实浏览器中运行测试
- **Istanbul 覆盖率**覆盖所有 `src/**/*.{ts,tsx}` 文件
- **Vite 插件复用**：测试配置包含了与开发配置相同的 Vite 插件，确保测试环境与开发环境一致

### 使用场景 2：React 组件测试

项目使用 `vitest-browser-react` 在真实浏览器中渲染和测试 React 组件：

```typescript
// colleague-fe/src/components/ActionButton/ActionButton.test.tsx
import { render } from 'vitest-browser-react'
import { describe, it, expect, vi } from 'vitest'
import ActionButton from './ActionButton'

describe('ActionButton', () => {
  describe('Smoke Test', () => {
    it('should render without crashing', async () => {
      const { container } = await render(<ActionButton>Click me</ActionButton>)
      expect(container, 'ActionButton container should exist after render').not.toBeNull()
    })
  })

  describe('onClick prop', () => {
    it('should call onClick handler when clicked', async () => {
      const handleClick = vi.fn()
      const screen = await render(<ActionButton onClick={handleClick}>Click Me</ActionButton>)
      await screen.getByRole('button').click()
      expect(handleClick).toHaveBeenCalledTimes(1)
    })
  })

  describe('color prop', () => {
    it('should render with primary color by default', async () => {
      const screen = await render(<ActionButton>Primary</ActionButton>)
      expect(screen.getByRole('button').element())
        .toHaveStyle({ backgroundColor: 'rgb(205, 222, 255)' })
    })
  })

  describe('disabled prop', () => {
    it('should not call onClick when disabled', async () => {
      const handleClick = vi.fn()
      const screen = await render(
        <ActionButton disabled onClick={handleClick}>Disabled</ActionButton>
      )
      await screen.getByRole('button').click({ force: true })
      expect(handleClick).not.toHaveBeenCalled()
    })
  })
})
```

注意测试使用了 `vitest-browser-react` 的 `render` 而非 `@testing-library/react`——这是浏览器模式的专用渲染函数，返回的 `screen` 对象支持异步交互。

### 使用场景 3：测试覆盖的功能模块

项目中已有的测试文件覆盖了多个功能领域：

```
src/
├── components/
│   ├── ActionButton/ActionButton.test.tsx       # UI 组件测试
│   └── StyledMarkdown/StyledMarkdown.test.tsx   # Markdown 渲染
├── newEditor/colleague/create-modals/
│   ├── AiGenerate.test.tsx                      # AI 内容生成
│   ├── AiGeneratePodcast.test.tsx               # AI 播客生成
│   ├── AiGenerateDiagramNew.test.tsx            # AI 图表生成
│   └── AiGenerateInteractive.test.tsx           # AI 互动内容
├── pages/
│   ├── AIChat/components/
│   │   ├── RubricContext.test.tsx                # 评分量规上下文
│   │   ├── LessonPlanContext.test.tsx            # 教案上下文
│   │   ├── LessonPlanChat.test.tsx              # 教案对话
│   │   └── SendQuestionV2/SendQuestionV2.test.tsx
│   └── Classroom/ClassroomDetailV3/
│       └── ClassroomDetailV3.test.tsx            # 课堂详情页
└── tests/
    └── getLinkAttributes.test.ts                 # 工具函数测试
```

运行测试的命令：
```bash
# package.json 中的 test 脚本
yarn test  # 等价于 vitest --ui，启动 Vitest UI 面板
```

## 关键概念

1. **浏览器模式（Browser Mode）**：测试在真实浏览器中执行，而非 jsdom 模拟环境——CSS 样式、DOM API、浏览器事件完全真实
2. **vitest-browser-react**：Vitest 浏览器模式的 React 渲染适配器，提供类似 Testing Library 的 API
3. **Istanbul 覆盖率**：通过代码插桩（instrumentation）收集覆盖率数据，支持行覆盖、分支覆盖、函数覆盖
4. **跨浏览器测试**：配置 Chromium + Firefox + WebKit 三引擎同时测试，确保跨浏览器兼容性
5. **Vitest UI**：`@vitest/ui` 提供 Web 界面查看测试结果、覆盖率报告和文件浏览

## 踩坑与经验

- **浏览器模式的异步性**：所有交互（render、click、getByRole）都是异步的，需要 `await`——这与传统的 `@testing-library/react` 不同
- **样式断言的精确性**：浏览器模式下可以精确断言 computed style（如 `rgb(205, 222, 255)`），这在 jsdom 中不可能实现
- **独立的 vitest.config.mts**：测试配置与开发配置（vite.config.mts）分开维护，避免测试特定配置污染开发构建
- **click({ force: true })**：测试 disabled 按钮时需要 `force: true` 绕过浏览器的默认阻止行为
- **插件一致性**：vitest.config.mts 中需要复制 vite.config.mts 的所有插件配置，否则测试环境中某些功能（如路径别名、SVG 导入）可能失效

## 延伸学习

- [Vitest Browser Mode](https://vitest.dev/guide/browser/) - 浏览器模式官方指南
- [vitest-browser-react](https://github.com/nicolo-ribaudo/vitest-browser-react) - React 浏览器测试适配器
- [Vitest Coverage](https://vitest.dev/guide/coverage.html) - 覆盖率配置指南
- [Testing Library](https://testing-library.com/) - 组件测试最佳实践理念

## 关联技术

- [React](../frontend/react.md) - 被测试的 React 组件
- [Vite](../frontend/vite.md) - Vitest 的底层构建引擎
- [Playwright](./playwright.md) - 作为 Vitest 浏览器模式的提供者
