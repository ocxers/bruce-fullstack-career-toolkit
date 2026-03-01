# React Router

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [reactrouter.com](https://reactrouter.com) |
| 官方文档 | [reactrouter.com/docs](https://reactrouter.com/en/main) |
| GitHub | [remix-run/react-router](https://github.com/remix-run/react-router) |
| 项目中的版本 | ^6.29.0 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

React Router v6 是 React 生态中事实标准的客户端路由库，为单页应用（SPA）提供声明式的路由管理能力。在本 KYC 合规平台中，React Router 负责将 URL 映射到对应的页面组件，并在不刷新浏览器的情况下实现页面间导航。其核心特性包括：

- **声明式路由**：以 JSX 或配置对象的形式定义路由规则，直观且易于维护
- **嵌套路由**：v6 原生支持路由嵌套与 `<Outlet>` 布局组合，适合多层级页面结构
- **动态路由参数**：通过 `:param` 语法实现 URL 参数化，适配案件详情等动态页面

## 为什么选它？

- **行业标准**：React Router 是 React 应用路由的首选方案，社区采用率极高，文档和生态完善
- **v6 版本升级**：相比 v5，v6 引入了相对路径、嵌套路由简化语法和更好的 TypeScript 支持，减少了大量样板代码
- **与 React 组件模型深度集成**：路由即组件，可以充分利用 React 的生命周期、Hooks 和 Context 机制
- **渐进式迁移支持**：项目从 AngularJS 迁移而来，React Router 支持自定义路由配置结构，便于保留旧系统的路径映射关系

## 在项目中怎么用的？

### 使用场景 1：路由配置接口

项目定义了自定义路由接口 `CustomRouteProps`，在标准 `PathRouteProps` 基础上扩展了认证元数据和遗留系统兼容字段：

```typescript
interface CustomRouteProps extends PathRouteProps {
  component: ComponentType
  exact?: boolean
  path: string
  ngPath?: string  // 遗留 AngularJS 路径映射
  meta?: { noAuth?: boolean }
  subPaths?: CustomRouteProps[]
}
```

关键扩展字段说明：

| 字段 | 类型 | 用途 |
|------|------|------|
| `component` | `ComponentType` | 路由对应的页面组件 |
| `ngPath` | `string` | AngularJS 遗留路径，用于迁移期间的路径映射 |
| `meta.noAuth` | `boolean` | 标记该路由是否无需认证即可访问 |
| `subPaths` | `CustomRouteProps[]` | 子路由配置，支持多层嵌套 |

### 使用场景 2：核心路由表

项目包含 15+ 条路由规则，按业务域划分如下：

| 路由 | 页面 | 认证 |
|------|------|------|
| `/Case/Search` | 案件搜索 | ✓ |
| `/aml/:caseCommonId` | AML 审查 | ✓ |
| `/caselist/:type` | 案件列表 | ✓ |
| `/ongoing-monitoring/:type?` | 持续监控 | ✓ |
| `/entity/:caseFullId` | 实体案件详情 | ✓ |
| `/individual/:caseFullId` | 个人案件详情 | ✓ |
| `/casechart/:caseFullId` | 组织结构图 | ✓ |
| `/casechart/offline` | 离线图表 | ✗ |
| `/journeys` | 旅程管理 | ✓ |
| `/users` | 用户管理 | ✓ |
| `/integrations` | 集成配置 | ✓ |
| `/email-sms` | 邮件/短信模板 | ✓ |
| `/departments` | 部门管理 | ✓ |
| `/admin/roles` | 角色管理 | ✓ |
| `*` | 404 页面 | ✗ |

路由设计遵循 RESTful 风格：实体类型（`entity` / `individual`）作为路径前缀，案件标识（`:caseFullId`）作为动态参数，使 URL 具备良好的可读性和可预测性。

### 使用场景 3：认证路由守卫

在 `App.tsx` 中，路由渲染逻辑根据 `meta.noAuth` 字段决定是否包裹认证守卫：

```tsx
// App.tsx
routes.map((r) => {
  if (r?.meta?.noAuth) {
    return <Route path={r.path} element={<r.component />} />
  } else {
    return (
      <Route
        path={r.path}
        element={<AuthRoute><r.component /></AuthRoute>}
      />
    )
  }
})
```

`AuthRoute` 组件在渲染子组件前检查用户认证状态。若用户未登录或 Token 已过期，则自动重定向至登录页。这种模式将认证逻辑与业务组件完全解耦，新增页面只需在路由配置中声明 `meta.noAuth` 即可控制访问权限。

## 关键概念

### 概念 1：声明式路由

路由规则以配置对象的形式集中定义在 `routes.ts` 中，再通过 `<Routes>` + `<Route>` 组件渲染。这种方式将路由表作为"单一事实来源"，便于全局审查和维护。

### 概念 2：动态路由参数

`:caseFullId`、`:caseCommonId`、`:type` 等动态片段使同一组件能够处理不同案件或列表类型。页面组件通过 `useParams()` Hook 获取参数值，再据此发起数据请求。

### 概念 3：路由守卫模式 (AuthRoute)

项目采用高阶组件模式实现路由守卫：`AuthRoute` 包裹受保护路由，在组件挂载时校验认证状态。这是 React Router v6 中替代 v5 `<Route render>` 回调的推荐做法。

### 概念 4：AngularJS 兼容层

路由配置中的 `ngPath` 字段记录了对应的 AngularJS 旧路径。在从 AngularJS 向 React 的渐进式迁移过程中，该字段用于维护新旧路径的映射关系，确保书签和外部链接在迁移期间不会失效。

## 踩坑与经验

- **v5 到 v6 的迁移成本**：`<Switch>` 替换为 `<Routes>`，`<Redirect>` 替换为 `<Navigate>`，`useHistory()` 替换为 `useNavigate()`。迁移时需逐一排查，尤其注意嵌套路由的路径解析逻辑变化
- **嵌套路由与 Outlet 的配合**：v6 的嵌套路由需要父组件显式渲染 `<Outlet>` 作为子路由的占位符，遗漏此步骤会导致子页面无法显示
- **可选参数的语法变化**：v6 不再支持 v5 的 `path="/route/:param?"` 可选参数语法，需要通过定义多条路由或使用 `*` 通配符来实现等效效果
- **ngPath 兼容层的维护**：随着 AngularJS 迁移完成，`ngPath` 字段应逐步清理，避免增加长期维护负担

## 延伸学习

- [React Router v6 官方教程](https://reactrouter.com/en/main/start/tutorial)
- [从 v5 迁移到 v6 指南](https://reactrouter.com/en/main/upgrading/v5)
- [useNavigate / useParams API 参考](https://reactrouter.com/en/main/hooks/use-navigate)

## 关联技术

- [React](react.md) -- 核心 UI 框架
- [认证与数据流](../architecture/data-flow.md) -- AuthRoute 的认证机制详解
- [Redux Toolkit](redux-toolkit.md) -- 全局状态管理（含认证状态）
- [TypeScript](../devops/typescript.md) -- 路由配置的类型约束
