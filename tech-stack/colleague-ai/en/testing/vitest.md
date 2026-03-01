# Vitest

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://vitest.dev/ |
| Documentation | https://vitest.dev/guide/ |
| GitHub | https://github.com/vitest-dev/vitest |
| Version in Project | `vitest` ^4.0.17, `@vitest/browser-playwright` ^4.0.17, `@vitest/coverage-istanbul` ^4.0.17, `@vitest/ui` ^4.0.17, `vitest-browser-react` ^2.0.2 |
| Layer | Testing |
| License | MIT |

## What Is It?

Vitest is a next-generation unit testing framework powered by Vite, delivering blazing-fast test execution consistent with the Vite development experience. Core features:

- **Native Vite Integration**: Reuses Vite's configuration and plugin system with zero extra configuration
- **Jest API Compatible**: Highly compatible with Jest APIs, making migration costs minimal
- **Browser Mode**: Run component tests in real browsers via `@vitest/browser-playwright`

## Why Was It Chosen?

Colleague AI's frontend uses Vite as its build tool, making Vitest the natural companion. The project leverages browser mode to test React component behavior in real DOM environments.

| Feature | Vitest | Jest | Mocha |
|------|--------|------|-------|
| Vite Integration | Native support | Requires adaptation | Requires adaptation |
| Speed | Very fast (ESM + HMR) | Moderate | Moderate |
| Browser Testing | @vitest/browser | jsdom simulation | Requires Karma |
| TypeScript | Native support | Requires ts-jest | Requires configuration |
| UI Panel | @vitest/ui | None | None |
| Coverage | Istanbul / v8 | Built-in | Requires nyc |
| Project Suitability | Vite projects, real browser testing | CRA projects | Older projects |

## How Is It Used in the Project?

### Use Case 1: Vitest Configuration and Browser Mode

The project's Vitest configuration is defined in a standalone `vitest.config.mts`, with real browser testing and Istanbul coverage enabled:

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
      provider: 'istanbul',       // Using Istanbul as the coverage engine
      enabled: true,
      include: ['src/**/*.{ts,tsx}']
    },
    browser: {
      enabled: true,              // Enable browser mode
      headless: true,             // Run in headless mode
      provider: playwright(),     // Use Playwright as the browser provider
      instances: [
        { browser: 'chromium' },  // Cross-browser testing
        { browser: 'firefox' },
        { browser: 'webkit' }
      ]
    }
  }
})
```

Key configuration points:
- **Browser mode** replaces traditional jsdom; components are tested in three real browsers: Chromium, Firefox, and WebKit
- **Istanbul coverage** covers all `src/**/*.{ts,tsx}` files
- **Vite plugin reuse**: The test configuration includes the same Vite plugins as the development configuration, ensuring the test environment matches the development environment

### Use Case 2: React Component Testing

The project uses `vitest-browser-react` to render and test React components in real browsers:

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

Note that the tests use `render` from `vitest-browser-react` rather than `@testing-library/react` -- this is the dedicated rendering function for browser mode, where the returned `screen` object supports asynchronous interactions.

### Use Case 3: Test Coverage Across Feature Modules

The project's existing test files cover multiple functional areas:

```
src/
├── components/
│   ├── ActionButton/ActionButton.test.tsx       # UI component tests
│   └── StyledMarkdown/StyledMarkdown.test.tsx   # Markdown rendering
├── newEditor/colleague/create-modals/
│   ├── AiGenerate.test.tsx                      # AI content generation
│   ├── AiGeneratePodcast.test.tsx               # AI podcast generation
│   ├── AiGenerateDiagramNew.test.tsx            # AI diagram generation
│   └── AiGenerateInteractive.test.tsx           # AI interactive content
├── pages/
│   ├── AIChat/components/
│   │   ├── RubricContext.test.tsx                # Rubric context
│   │   ├── LessonPlanContext.test.tsx            # Lesson plan context
│   │   ├── LessonPlanChat.test.tsx              # Lesson plan chat
│   │   └── SendQuestionV2/SendQuestionV2.test.tsx
│   └── Classroom/ClassroomDetailV3/
│       └── ClassroomDetailV3.test.tsx            # Classroom detail page
└── tests/
    └── getLinkAttributes.test.ts                 # Utility function tests
```

Commands to run tests:
```bash
# test script in package.json
yarn test  # equivalent to vitest --ui, launches the Vitest UI panel
```

## Key Concepts

1. **Browser Mode**: Tests execute in real browsers rather than a jsdom simulation environment -- CSS styles, DOM APIs, and browser events are fully authentic
2. **vitest-browser-react**: The React rendering adapter for Vitest browser mode, providing an API similar to Testing Library
3. **Istanbul Coverage**: Collects coverage data through code instrumentation, supporting line coverage, branch coverage, and function coverage
4. **Cross-browser Testing**: Configured with Chromium + Firefox + WebKit three-engine simultaneous testing to ensure cross-browser compatibility
5. **Vitest UI**: `@vitest/ui` provides a web interface for viewing test results, coverage reports, and file browsing

## Pitfalls & Lessons Learned

- **Async Nature of Browser Mode**: All interactions (render, click, getByRole) are asynchronous and require `await` -- this differs from traditional `@testing-library/react`
- **Style Assertion Precision**: Browser mode enables precise computed style assertions (e.g., `rgb(205, 222, 255)`), which is impossible in jsdom
- **Separate vitest.config.mts**: The test configuration is maintained separately from the development configuration (vite.config.mts) to prevent test-specific settings from polluting the development build
- **click({ force: true })**: Testing disabled buttons requires `force: true` to bypass the browser's default prevention behavior
- **Plugin Consistency**: vitest.config.mts must replicate all plugin configurations from vite.config.mts, otherwise certain features (like path aliases, SVG imports) may not work in the test environment

## Further Learning

- [Vitest Browser Mode](https://vitest.dev/guide/browser/) - Official browser mode guide
- [vitest-browser-react](https://github.com/nicolo-ribaudo/vitest-browser-react) - React browser testing adapter
- [Vitest Coverage](https://vitest.dev/guide/coverage.html) - Coverage configuration guide
- [Testing Library](https://testing-library.com/) - Component testing best practices philosophy

## Related Technologies

- [React](../frontend/react.md) - The React components being tested
- [Vite](../frontend/vite.md) - Vitest's underlying build engine
- [Playwright](./playwright.md) - Serves as the browser provider for Vitest browser mode
