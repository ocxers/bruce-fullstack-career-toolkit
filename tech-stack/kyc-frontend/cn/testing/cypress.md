# Cypress

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [cypress.io](https://www.cypress.io) |
| 官方文档 | [docs.cypress.io](https://docs.cypress.io) |
| GitHub | [cypress-io/cypress](https://github.com/cypress-io/cypress) |
| 项目中的版本 | ^10.1.0 |
| 所属层级 | 测试 |
| 许可证 | MIT |

## 是什么？

Cypress 是一款专为现代 Web 应用设计的端到端（E2E）测试框架，也是本项目验证完整用户流程的核心工具。项目使用 Cypress 10.1 版本，覆盖 KYC 平台的关键业务路径。其核心特性包括：

- **浏览器内执行**：测试代码直接在浏览器中运行，与被测应用共享同一事件循环，天然具备对 DOM、网络请求和 Cookie 的完全控制能力
- **时间旅行调试**：每一步操作都生成快照，可在测试运行器中回溯任意步骤的 DOM 状态
- **自动等待**：内置智能等待机制，自动重试 DOM 查询直到元素可用，无需手动编写 `sleep` 或 `waitFor`

## 为什么选它？

- **开发体验领先**：Cypress 的交互式测试运行器提供实时预览、时间旅行和自动截图，调试 E2E 测试的效率远高于传统工具
- **KYC 流程天然适配**：KYC 平台的核心价值在于多步骤的合规审查流程（案件创建 -> AML 筛查 -> 文档审核 -> 最终决策），这类跨页面、跨状态的业务流程只有 E2E 测试才能完整验证
- **网络层控制**：`cy.intercept()` 可以拦截和模拟任意 HTTP 请求，使 E2E 测试脱离后端依赖，在 CI 环境中稳定运行
- **与备选方案对比**：Playwright 在多浏览器支持和并行执行方面更强，但 Cypress 的调试体验和 Testing Library 集成更成熟；Selenium 生态最广但运行速度慢、API 陈旧。对于以 Chrome 为主要目标浏览器的内部合规系统，Cypress 在易用性和可靠性之间取得了最佳平衡

## 在项目中怎么用的？

### 使用场景 1：启动与运行

通过 npm script 启动 Cypress 交互式运行器：

```json
{
  "scripts": {
    "cypress": "cypress open"
  }
}
```

执行 `npm run cypress` 后，Cypress 打开图形化界面，开发者可选择要运行的测试文件，实时观察浏览器中的操作过程。CI 环境中则使用 `cypress run` 以 headless 模式执行。

### 使用场景 2：Testing Library 集成

项目通过 `@testing-library/cypress`（^8.0.3）将 Testing Library 的查询语法引入 Cypress，统一了单元测试和 E2E 测试的元素查询风格：

```javascript
// 使用 Testing Library 的 findByRole 查询
cy.findByRole('button', { name: /submit/i }).click()
cy.findByLabelText('Case Name').type('ACME Corporation')
cy.findByText('Case created successfully').should('be.visible')
```

这种一致性降低了团队在不同测试层级之间切换的认知负担 -- 无论是 Jest 中的组件测试还是 Cypress 中的 E2E 测试，都使用相同的以用户视角为导向的查询方式。

### 使用场景 3：真实事件模拟

`cypress-real-events`（^1.10.0）插件提供了浏览器原生事件的支持，补充了 Cypress 默认事件系统的不足：

```javascript
// 使用 realHover 触发真实的 CSS :hover 效果
cy.findByTestId('case-row').realHover()
cy.findByText('Quick Actions').should('be.visible')

// 使用 realPress 模拟键盘快捷键
cy.findByRole('textbox').realPress(['Control', 'a'])
```

KYC 平台中存在大量依赖 CSS `:hover` 状态的交互元素（如案件列表的快捷操作栏、工具提示），标准的 `cy.trigger('mouseover')` 无法触发真实的 CSS 伪类效果，`cypress-real-events` 解决了这一局限。

### 使用场景 4：E2E 测试覆盖范围

项目的 E2E 测试覆盖了以下核心业务流程：

| 测试场景 | 覆盖内容 |
|---------|---------|
| 案件搜索 | 关键词搜索、高级筛选、分页导航、排序 |
| 案件创建 | 个人/企业案件创建向导、表单验证、提交确认 |
| AML 审查 | AML 筛查结果查看、匹配确认/排除、审查意见提交 |
| 文档管理 | 文档上传、分类、预览、过期提醒 |

### 使用场景 5：生产构建的测试属性清理

测试代码使用 `data-testid` 和 `data-testvalue` 属性定位元素，但这些属性不应出现在生产构建中。项目通过 `babel-plugin-react-remove-properties` 在构建阶段自动移除：

```javascript
// babel.config.js（生产环境）
plugins: [
  ['react-remove-properties', {
    properties: ['data-testid', 'data-testvalue']
  }]
]
```

这一实践确保了测试友好性和生产代码的整洁性兼得 -- 开发和测试阶段自由使用 `data-testid` 定位元素，生产环境中这些属性被自动剥离，不会增加 DOM 体积或泄漏内部测试信息。

## 关键概念

### 概念 1：自动等待与重试

Cypress 的每条命令都内置了自动等待机制。`cy.findByText('Loading...').should('not.exist')` 会持续检查 DOM 直到 Loading 文本消失或超时。这种机制消除了 E2E 测试中最常见的不稳定因素 -- 异步操作的时序问题。

### 概念 2：命令链式调用

Cypress 命令采用链式调用模式，每个命令将结果传递给下一个命令。这不是 Promise 链，而是 Cypress 自有的命令队列机制，按顺序依次执行，并在每一步自动处理等待和重试逻辑。

### 概念 3：网络拦截

`cy.intercept()` 可以拦截任意 HTTP 请求并返回自定义响应，使 E2E 测试完全脱离后端服务。也可以用于监听请求（`cy.wait('@aliasName')`），验证前端是否正确发送了预期的 API 调用。

## 踩坑与经验

- **data-testid 的使用策略**：优先使用 `findByRole`、`findByText` 等语义化查询，只在元素没有可用的语义属性时才降级使用 `data-testid`。过度依赖 `data-testid` 会使测试与 DOM 结构强耦合，削弱重构信心
- **cypress-real-events 的浏览器限制**：该插件依赖 Chrome DevTools Protocol，仅在 Chromium 内核浏览器中有效。如果需要跨浏览器 E2E 测试，hover 相关的测试用例需要做条件跳过或替代方案
- **Cypress 10 的配置迁移**：从 Cypress 9 升级到 10 后，配置文件从 `cypress.json` 迁移到 `cypress.config.ts`，测试文件目录从 `cypress/integration/` 改为 `cypress/e2e/`，需要注意 CI 脚本的路径同步更新

## 延伸学习

- [Cypress 官方文档](https://docs.cypress.io) -- 核心概念与 API 参考
- [Cypress 最佳实践](https://docs.cypress.io/guides/references/best-practices) -- 官方推荐的测试编写规范
- [Testing Library Cypress 集成](https://testing-library.com/docs/cypress-testing-library/intro/) -- 在 Cypress 中使用 Testing Library 查询

## 关联技术

- [Jest](jest.md) -- 单元测试与组件测试
- [MSW](msw.md) -- API Mock 层，Cypress 中也可配合使用
- [React](../frontend/react.md) -- 被测试的 UI 框架
