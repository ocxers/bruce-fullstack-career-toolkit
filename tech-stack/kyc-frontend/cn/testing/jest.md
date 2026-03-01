# Jest

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [jestjs.io](https://jestjs.io) |
| 官方文档 | [jestjs.io/docs](https://jestjs.io/docs/getting-started) |
| GitHub | [jestjs/jest](https://github.com/jestjs/jest) |
| 项目中的版本 | ^27.4.3 |
| 所属层级 | 测试 |
| 许可证 | MIT |

## 是什么？

Jest 是由 Meta 维护的 JavaScript 测试框架，也是本项目单元测试和组件测试的核心工具。项目使用 Jest 27.4 版本，与 React Testing Library 深度集成，构成了完整的前端测试基础设施。其关键特性包括：

- **零配置启动**：内置断言库、Mock 系统和代码覆盖率收集，无需额外安装辅助工具
- **快照测试**：支持对组件渲染输出做快照对比，快速发现 UI 意外变更
- **并行执行**：测试文件默认在独立的 Worker 中并行运行，充分利用多核 CPU 提升执行速度

## 为什么选它？

- **CRA 默认集成**：项目最初基于 Create React App 创建，Jest 是 CRA 的内置测试框架，团队无需额外选型即可直接使用
- **与 React Testing Library 完美配合**：Testing Library 提倡以用户行为视角编写测试，Jest 作为测试运行器和断言库提供底层支撑，二者组合是 React 社区的主流测试方案
- **强大的 Mock 能力**：KYC 平台涉及大量 API 调用、权限校验和第三方服务集成，Jest 的 `jest.mock()` 和 `jest.spyOn()` 能精确隔离被测模块的外部依赖
- **与备选方案对比**：Vitest 更适配 Vite 构建的新项目但在迁移时期稳定性风险较高；Mocha + Chai 需要手动组装断言库和 Mock 工具，配置成本更高。Jest 在功能完整性和团队熟悉度之间取得了最佳平衡

## 在项目中怎么用的？

### 使用场景 1：测试环境配置

项目在 `package.json` 的 `jest` 字段中集中管理测试配置，核心设定如下：

```json
{
  "jest": {
    "testEnvironment": "jsdom",
    "roots": ["<rootDir>/src"],
    "setupFilesAfterSetup": [
      "react-app-polyfill/jsdom",
      "<rootDir>/src/setupTests.ts"
    ],
    "resetMocks": true
  }
}
```

- **testEnvironment: jsdom** -- 使用 jsdom 模拟浏览器 DOM 环境，使组件测试无需真实浏览器即可执行
- **roots: src/** -- 将测试文件搜索范围限制在源码目录，避免扫描 `node_modules` 等无关目录
- **setupFilesAfterSetup** -- 在每个测试文件执行前加载 polyfill 和全局配置（如 `@testing-library/jest-dom` 的自定义匹配器）
- **resetMocks: true** -- 每个测试用例执行前自动重置所有 Mock 状态，防止测试间的状态污染

### 使用场景 2：模块解析与转换

KYC 项目使用了路径别名、CSS Modules 和静态资源导入，需要在 Jest 中做对应映射：

```json
{
  "moduleNameMapper": {
    "^src/(.*)$": "<rootDir>/src/$1",
    "\\.(css|less|scss)$": "identity-obj-proxy"
  },
  "transform": {
    "^.+\\.(js|jsx|ts|tsx)$": "babel-jest",
    "^.+\\.css$": "<rootDir>/config/jest/cssTransform.js",
    "^(?!.*\\.(js|jsx|ts|tsx|css|json)$)": "<rootDir>/config/jest/fileTransform.js"
  }
}
```

- **moduleNameMapper** -- `src/*` 路径别名映射到实际目录；CSS Modules 通过 `identity-obj-proxy` 返回类名字符串，避免样式解析报错
- **transform** -- JS/TS 文件使用 Babel 转译；CSS 文件和其他静态资源（图片、SVG 等）使用自定义 Transform 返回占位值

### 使用场景 3：配套测试工具链

项目围绕 Jest 搭建了完整的测试工具链：

| 依赖 | 版本 | 职责 |
|------|------|------|
| `@testing-library/react` | ^14.0.0 | 组件渲染与查询，以用户视角操作 DOM |
| `@testing-library/jest-dom` | ^5.16.3 | 扩展 Jest 匹配器（`toBeInTheDocument`、`toHaveClass` 等） |
| `@testing-library/user-event` | ^13.5.0 | 模拟用户交互（点击、输入、键盘事件），比 `fireEvent` 更贴近真实行为 |
| `jest-watch-typeahead` | 0.6.5 | 在 Watch 模式下支持按文件名或测试名称模糊搜索，提升开发体验 |

## 关键概念

### 概念 1：jsdom 测试环境

jsdom 是 Node.js 中的浏览器 DOM 模拟实现。Jest 默认在 Node.js 环境中运行，无法直接操作 `document`、`window` 等浏览器 API。通过 `testEnvironment: "jsdom"` 配置，Jest 在每个测试文件中注入完整的 DOM 模拟，使得 React 组件能够正常渲染和交互测试。

### 概念 2：resetMocks 自动重置

启用 `resetMocks: true` 后，Jest 在每个测试用例（`it` / `test`）执行前自动调用 `jest.resetAllMocks()`。这确保了测试之间的完全隔离 -- 上一个用例中对某个模块的 Mock 不会泄漏到下一个用例，避免了因执行顺序导致的幽灵失败（flaky test）。

### 概念 3：Testing Library 的查询哲学

React Testing Library 不鼓励测试组件的内部实现细节（如 state、props），而是提倡通过用户能感知的方式查询元素：`getByRole`、`getByText`、`getByLabelText`。这种方式使测试更接近用户的真实使用场景，也让测试在组件重构后依然有效。

### 概念 4：user-event 与 fireEvent 的区别

`@testing-library/user-event` 模拟的是完整的用户交互流程，而非单个 DOM 事件。例如 `userEvent.type(input, 'hello')` 会依次触发 `focus`、`keydown`、`keypress`、`input`、`keyup` 等事件序列，与真实用户输入行为一致。这对 KYC 表单中的输入验证、自动补全等场景尤为重要。

## 踩坑与经验

- **identity-obj-proxy 处理 CSS Modules**：直接在 Jest 中导入 `.module.css` 文件会报语法错误。通过 `identity-obj-proxy`，所有 CSS Module 的类名查询都返回属性名本身（如 `styles.container` 返回 `"container"`），既不影响测试逻辑，又避免了解析错误
- **Babel Transform 与 TypeScript**：项目使用 `babel-jest` 而非 `ts-jest` 做 TypeScript 转译。Babel 只做语法转换不做类型检查，执行速度更快，但意味着类型错误不会在测试阶段被捕获，需要依赖独立的 `tsc --noEmit` 检查
- **jest-watch-typeahead 版本锁定**：该插件与 Jest 27 的兼容版本为 0.6.5，升级到更高版本会导致 Watch 模式崩溃。如果后续升级 Jest 到 29+，需同步更新此插件版本

## 延伸学习

- [Jest 官方文档](https://jestjs.io/docs/getting-started) -- 配置参考与 API 速查
- [Testing Library 文档](https://testing-library.com/docs/react-testing-library/intro) -- 组件测试最佳实践
- [Kent C. Dodds: Common Mistakes with React Testing Library](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library) -- 测试反模式与改进建议

## 关联技术

- [Cypress](cypress.md) -- E2E 端到端测试
- [MSW](msw.md) -- API Mock 层，Jest 测试中拦截网络请求
- [React](../frontend/react.md) -- 被测试的 UI 框架
- [TypeScript](../devops/typescript.md) -- 类型系统（Babel 转译，不做类型检查）
