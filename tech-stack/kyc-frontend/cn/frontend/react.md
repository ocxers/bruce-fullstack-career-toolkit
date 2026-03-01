# React

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [react.dev](https://react.dev) |
| 官方文档 | [react.dev/reference](https://react.dev/reference/react) |
| GitHub | [facebook/react](https://github.com/facebook/react) |
| 项目中的版本 | ^18.2.0 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

React 是由 Meta 维护的声明式 UI 框架，也是本项目的核心前端技术。项目使用 React 18.2 版本，全面采用函数式组件与 Hooks 架构。其关键特性包括：

- **声明式渲染**：通过 JSX 描述 UI 状态，React 自动处理 DOM 更新
- **组件化模型**：将复杂界面拆分为可复用、可组合的独立组件
- **Concurrent Mode**：React 18 引入的并发渲染能力，提升大型应用的响应速度

## 为什么选它？

- **行业标准**：React 是企业级 SPA 开发的主流选择，社区生态成熟，人才储备充足
- **丰富的生态系统**：与 MUI、Redux Toolkit、React Router 等库深度集成，覆盖 KYC 平台的全部前端需求
- **TypeScript 支持完善**：类型定义完整，适合合规类系统对代码可靠性的高要求
- **与 Vue/Angular 对比**：Vue 更适合中小项目快速迭代；Angular 全家桶虽然完整但学习曲线陡峭。React 在灵活性与生态广度之间取得了最佳平衡，尤其适合需要大量自定义组件的 KYC 业务场景

## 在项目中怎么用的？

### 使用场景 1：应用启动与路由架构

应用基于 React 18 的 `createRoot` API 启动，支持 Concurrent Mode。`App.tsx` 作为根组件承担以下职责：

- 调用 `useBootstrap()` 完成应用初始化（权限加载、配置拉取）
- 调用 `useBroadcast()` 实现跨标签页状态同步
- 调用 `useLocalization()` 初始化多语言环境
- 通过 `<AuthRoute>` 高阶组件包裹受保护路由
- 路由定义集中在 `routes.ts`，使用 `CustomRouteProps` 接口约束路由配置

```tsx
// App.tsx
const App = () => {
  useBootstrap()
  useBroadcast()
  useLocalization()
  useCleanCache()
  const { isPlatformReady } = useApp()

  if (!isPlatformReady) return <Loading />

  return (
    <Routes>
      {routes.map((r) => (
        r?.meta?.noAuth
          ? <Route path={r.path} element={<r.component />} />
          : <Route path={r.path} element={<AuthRoute><r.component /></AuthRoute>} />
      ))}
    </Routes>
  )
}
```

### 使用场景 2：组件化架构

项目在 `src/components/` 下维护了 70 余个共享组件，按职责可分为以下几类：

| 类别 | 典型组件 | 说明 |
|------|---------|------|
| 布局组件 | `Layout`, `Header`, `NavSide`, `Footer` | 页面整体骨架 |
| 表单组件 | `StyledDatePicker`, `StyledSelect`, `CountryAutocomplete` | 统一风格的表单控件 |
| 数据展示 | `AdvancedTableSearchArea`, `KycTablePagination` | 列表查询与分页 |
| 弹窗组件 | `AddNoteDialog`, `TranslationPopup` | 业务弹窗交互 |
| 业务组件 | `Dashboard`, `Aml`, `CaseLink`, `CaseTypeIndicator` | KYC 核心业务模块 |

### 使用场景 3：自定义 Hooks 体系

项目在 `src/hooks/` 下封装了 30 余个自定义 Hooks，将复杂业务逻辑与 UI 解耦：

- **应用级 Hooks**：`useApp`、`useBootstrap`、`usePermissions`、`useMenu` -- 管理全局状态与权限
- **案件级 Hooks**：`useEntityCaseDetail`、`useIndividualCaseDetail`、`useCasePermissions` -- 封装 KYC 案件的查询与权限逻辑
- **工具级 Hooks**：`useSignalRRefresh`、`useBroadcast`、`useTranslation` -- 提供实时通信、跨标签页同步、国际化等基础能力

## 关键概念

### 概念 1：函数式组件 + Hooks

项目全部采用函数式组件，杜绝 Class 组件。大量使用 `useState`、`useEffect`、`useMemo`、`useCallback` 等内置 Hooks。自定义 Hooks 将复杂的业务逻辑（如案件详情加载、权限校验、实时数据刷新）封装为可复用的逻辑单元，使页面组件保持简洁。

### 概念 2：Lazy Loading 与代码分割

页面级组件通过 `React.lazy()` + `Suspense` 实现路由级别的代码分割，减少首屏加载体积。KYC 平台包含大量功能模块（Dashboard、Case Management、AML Screening 等），按需加载对性能至关重要。

### 概念 3：高阶组件 (HOC)

项目使用 `withLayout` HOC 为页面组件统一注入布局外壳（Header + Sidebar）。`AuthRoute` 则作为路由守卫，在渲染前校验用户认证状态，未认证时重定向至登录页。

### 概念 4：性能优化

- `React.memo` 对纯展示组件做浅比较缓存，避免不必要的重渲染
- `react-window` 对大数据量列表做虚拟滚动，仅渲染可视区域内的行
- `React.Suspense` 配合 Lazy Loading 提供优雅的加载占位体验

## 踩坑与经验

- **Concurrent Mode 与状态管理的兼容性**：React 18 的并发特性可能导致 RTK Query 缓存与组件状态出现时序问题，需要确保副作用在 `useEffect` 中正确清理
- **大组件树的性能瓶颈**：KYC 案件详情页嵌套层级深、数据量大，必须引入 `react-window` 做虚拟滚动，否则列表渲染会导致明显卡顿
- **跨标签页状态同步**：通过 `BroadcastChannel` API 实现多标签页间的登出/权限变更通知，需要注意事件去重和错误边界处理，避免消息风暴

## 延伸学习

- [React 官方文档](https://react.dev)
- [React 18 新特性](https://react.dev/blog/2022/03/29/react-v18)
- [React Hooks 指南](https://react.dev/reference/react/hooks)

## 关联技术

- [MUI](mui.md) -- UI 组件库
- [React Router](react-router.md) -- 客户端路由
- [Redux Toolkit](redux-toolkit.md) -- 全局状态管理
- [TypeScript](../devops/typescript.md) -- 类型系统
