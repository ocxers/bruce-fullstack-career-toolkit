# Redux Toolkit

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [redux-toolkit.js.org](https://redux-toolkit.js.org) |
| 官方文档 | [redux-toolkit.js.org/introduction](https://redux-toolkit.js.org/introduction/getting-started) |
| GitHub | [reduxjs/toolkit](https://github.com/reduxjs/toolkit) |
| 项目中的版本 | ^1.9.5 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Redux Toolkit (RTK) 是 Redux 官方推荐的工具集，旨在简化 Redux 的使用方式。本项目同时使用 Redux Slices 管理客户端状态和 RTK Query 管理服务端状态，形成了完整的前端数据层架构。其核心特性包括：

- **createSlice**：将 action 与 reducer 合并定义，大幅减少样板代码
- **RTK Query**：内置的数据获取与缓存方案，替代手动管理 API 请求状态
- **configureStore**：预配置 Redux DevTools、中间件与序列化检查，开箱即用

## 为什么选它？

- **官方标准方案**：RTK 是 Redux 团队推荐的唯一写法，社区生态、文档质量和长期维护有保障
- **RTK Query 替代手动缓存**：KYC 平台涉及大量 API 调用（案件列表、AML 筛查、用户管理等），RTK Query 的标签化缓存失效机制大幅简化了数据同步逻辑
- **TypeScript 支持完善**：`createSlice` 和 `createApi` 均能从初始状态和 endpoint 定义中自动推断类型，减少手动类型声明
- **与备选方案对比**：Zustand 更轻量但缺乏内置的服务端缓存方案；MobX 的响应式模型与 React 函数式范式存在理念差异；React Query 专注服务端状态但无法统一管理客户端状态。RTK 在统一性和功能覆盖面上最适合 KYC 这类中大型企业应用

## 在项目中怎么用的？

### 使用场景 1：Store 架构

项目 Store 包含 14 个 Slices 和 1 个 RTK Query API，覆盖从全局应用状态到各业务域的完整数据管理：

```typescript
const store = configureStore({
  reducer: {
    vcdApi: baseApi.reducer,            // RTK Query -- 所有 API 请求
    app: appSlice.reducer,              // 应用全局状态（配置、菜单、用户信息）
    case: caseSlice.reducer,            // 案件创建流程
    aml: amlSlice.reducer,              // AML 审查状态
    addNewSteps: addNewStepsSlice,      // 添加步骤向导
    caseList: caseListSlice,            // 案件列表筛选与分页
    entityCaseDetail: entityCaseDetail, // 企业案件详情
    individualCaseDetail: individual,   // 个人案件详情
    ongoingMonitoring: ongoingMonitoring, // 持续监控
    uiState: uiStateSlice,             // UI 状态（侧边栏、弹窗）
    pageDetailHeader: pageDetailHeader, // 页面详情头部
    uploadPortalSetup: uploadPortalSetup, // 上传门户配置
    journey: journeySlice,             // 用户旅程
    configuration: configurationSlice, // 系统配置
    emailSms: emailSmsSlice            // 邮件/短信模板
  },
  middleware: (getDefaultMiddleware) => [
    ...getDefaultMiddleware(),
    baseApi.middleware,   // RTK Query 缓存与轮询
    responseHandler,      // 全局加载计数 + SignalR 刷新检测
    errorHandler          // 全局错误拦截与页面跳转
  ]
})
```

### 使用场景 2：RTK Query 数据获取

RTK Query 的 `baseQuery` 经过深度定制，适配了 KYC 平台的认证和部署需求：

- 从 localStorage 动态读取 API 基地址，支持多环境部署
- 从 Cookie 中获取 Bearer Token，挂载到请求头
- 使用 `qs.stringify` 对数组参数做 `repeat` 格式序列化
- 通过 `VITE_ENABLE_MOCK` 环境变量切换 MSW Mock 模式
- 缓存标签体系：`CaseCommonInfo`、`AmlCase`、`Journey`、`UsersList` 等
- 配置类接口缓存时间设为 1800 秒（30 分钟），减少低频变更数据的重复请求

```typescript
const baseQuery = fetchBaseQuery({
  baseUrl: () => storage.getItem('apiUrl'),
  prepareHeaders: (headers) => {
    const token = Cookies.get('token')
    headers.set('authorization', `Bearer ${token}`)
    return headers
  },
  paramsSerializer: (params) =>
    qs.stringify(params, { arrayFormat: 'repeat' })
})
```

### 使用场景 3：自定义中间件

项目实现了两个关键的自定义中间件，处理横切关注点：

1. **responseHandler**：拦截所有 RTK Query 请求，维护全局加载计数器（支持并发请求的精确 loading 状态）；检测 SignalR 推送的刷新信号并触发缓存重建；支持从 localStorage 预热缓存以加速页面恢复；对异步操作设置 5 分钟超时保护
2. **errorHandler**：统一处理 HTTP 错误码 -- `401 AuthError` 重定向至登录页，`403 ForbiddenError` 跳转至案件列表页，`404 NotFoundError` 导航至错误页面

### 使用场景 4：App Slice 示例

App Slice 管理应用级全局状态，是其他 Slice 的基础依赖：

```typescript
interface AppState {
  apiUrl?: string               // API 基地址
  signalRUrl?: string           // SignalR 连接地址
  sidebarWidth: number          // 侧边栏宽度
  sidebarCollapsed: boolean     // 侧边栏折叠状态
  isAppReady?: boolean          // 应用初始化完成标志
  menu?: IMenuPayload           // 菜单配置（基于权限动态生成）
  isPlatformReady: boolean      // 平台就绪（权限 + 配置加载完毕）
  isConfigurationReady: boolean // 系统配置加载完毕
  signalrToken?: string         // SignalR 认证令牌
  globalLoading: IGlobalLoading // 全局加载状态（计数器模式）
  customerLogo: ICustomerLogoPayload // 客户品牌 Logo
  isTranslationOn: boolean      // 翻译功能开关
  profile?: IUserProfile        // 当前用户信息
}
```

## 关键概念

### 概念 1：createSlice 切片模式

每个业务域对应一个独立的 Slice，包含初始状态定义、同步 reducers 和处理异步 thunk 的 `extraReducers`。这种模式确保了状态逻辑的高内聚：案件创建的状态变更只在 `caseSlice` 中发生，AML 审查状态只在 `amlSlice` 中管理。

### 概念 2：RTK Query 缓存标签

基于标签（Tag）的缓存失效机制是项目数据层的核心设计。查询端点声明 `providesTags`，变更端点声明 `invalidatesTags`。当某个 mutation 完成后，RTK Query 自动重新获取持有相同标签的所有查询。例如，创建新案件后，`CaseList` 标签失效，案件列表自动刷新。

### 概念 3：中间件链

请求处理遵循 `responseHandler -> errorHandler -> baseApi.middleware` 的管道顺序。responseHandler 负责加载状态与实时通信的横切关注点，errorHandler 统一拦截错误并执行页面跳转，baseApi.middleware 处理 RTK Query 的内部缓存逻辑。三者协同构成了完整的请求生命周期管理。

### 概念 4：Async Thunks 与多步骤流程

`createAsyncThunk` 用于编排复杂的多步骤异步流程。以案件创建为例，流程经历 `INITIAL -> GET_ENTITIES -> VALIDATE -> CONFIRMATION -> CREATE` 五个阶段，每个阶段的状态变更通过 `extraReducers` 响应 thunk 的 `pending`、`fulfilled`、`rejected` 三种状态。

## 踩坑与经验

- **缓存预热避免重复请求**：RTK Query 配合 localStorage 做缓存预热，页面刷新时先从本地恢复上次的查询结果，再在后台静默请求最新数据，用户几乎无感知等待
- **全局 Loading 的计数器模式**：多个并发请求同时存在时，单纯的布尔值无法正确反映加载状态。项目采用计数器方案（请求开始 +1，完成 -1），只有计数归零时才隐藏全局 Loading，自定义中间件需特别注意对 ignored action 的过滤，防止 UI 闪烁
- **缓存标签设计需克制**：过于细粒度的标签会导致一次 mutation 触发大量不必要的重新查询（over-fetching）。项目通过将相关数据归入同一标签组（如案件基本信息和案件详情共享 `CaseCommonInfo` 标签）来平衡实时性与性能

## 延伸学习

- [RTK Query 概览](https://redux-toolkit.js.org/rtk-query/overview)
- [Redux Style Guide](https://redux.js.org/style-guide/)
- [RTK Query 缓存行为](https://redux-toolkit.js.org/rtk-query/usage/cache-behavior)
- [createAsyncThunk 文档](https://redux-toolkit.js.org/api/createAsyncThunk)

## 关联技术

- [React](react.md) -- UI 框架
- [API 层架构](../architecture/api-layer.md) -- 接口层设计
- [SignalR 实时通信](../architecture/realtime-communication.md) -- WebSocket 实时推送
- [TypeScript](../devops/typescript.md) -- 类型系统
