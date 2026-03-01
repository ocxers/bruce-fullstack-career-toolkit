# 数据流与认证架构

## 基本信息

| 属性     | 值   |
| -------- | ---- |
| 所属层级 | 架构 |

## 概述

本文档描述 KYC 合规平台的完整数据流架构，
涵盖应用启动流程、认证机制、状态分层设计及权限控制体系。

---

## 应用启动流程

从入口文件到首屏渲染，应用经过以下初始化阶段：

```
index.tsx
  --> invalidateConfigurationCacheOnVersionChange()
  |     检查应用版本，版本变更时清除旧缓存
  --> MSW worker.start()  (仅当 VITE_ENABLE_MOCK 启用)
  |     启动 Mock Service Worker 拦截网络请求
  --> ReactDOM.createRoot()
        --> HelmetProvider        [管理 document head]
          --> ReduxProvider       [注入 Redux Store]
            --> BrowserRouter     [路由容器]
              --> ThemeWrapper    [主题与样式上下文]
                --> App.tsx
                      --> useBootstrap()     [获取 settings, menu, signalR token]
                      --> useBroadcast()     [跨标签页通信]
                      --> useLocalization()  [语言设置]
                      --> useCleanCache()    [缓存清理]
                      --> 等待 isPlatformReady === true
                      --> 渲染路由树
```

**设计考量**：

1. 缓存版本检查先于任何数据加载，防止使用过期数据
2. MSW 初始化先于网络请求，确保 Mock 拦截生效
3. `useBootstrap()` 阻塞渲染，`isPlatformReady` 为 `false` 时不渲染路由
4. 跨标签页通信在启动阶段即建立，确保不遗漏早期推送事件

---

## 认证流程

### Token 管理

```
用户登录 --> 后端返回 JWT --> 存储到 cookies --> 后续请求携带 Bearer Token
Token 过期 --> 401 响应 --> 拦截器捕获 --> 清除本地状态 --> 重定向登录页 (/)
```

### 路由保护

```typescript
<AuthRoute>
  <CaseListPage />
</AuthRoute>

function AuthRoute({ children }) {
  const isAuthenticated = checkCookieToken();
  if (!isAuthenticated) return <Navigate to="/" replace />;
  return children;
}
```

### HTTP 状态码处理

| 状态码 | 处理策略                           |
| ------ | ---------------------------------- |
| 401    | 会话过期，重定向到登录页           |
| 403    | 权限不足，重定向到案件列表或错误页 |
| 404    | 资源不存在，展示 Not Found 页面    |

---

## 状态分层

应用状态按数据来源和生命周期分为四个层次：

### 服务器状态 (RTK Query)

```
RTK Query Cache <-- API 响应缓存 / Cache 标签失效 / localStorage 预热
```

适用数据：案件列表、用户信息、配置数据、审计日志等。

### 客户端状态 (Redux Slices)

```
Redux Slices <-- 用户交互 / SignalR 事件 / BroadcastChannel 消息
```

适用数据：当前选中案件、表单草稿、通知队列等。

### UI 状态 (uiState Slice)

```
uiState Slice <-- Drawer 开关 / Tab 选择 / Modal 可见性 / Pagination 设置
```

适用数据：侧边栏展开、对话框显隐、表格分页参数等。

### 持久化状态 (localStorage)

```
localStorage <-- 过滤器 / 用户偏好 / 语言设置 / 分页配置 / 平台配置缓存
```

**数据流向**：localStorage 在启动时向 RTK Query 和 Redux Slices 注入初始状态，运行时由各层按需写入。

---

## 权限控制

### Hook 体系

平台通过两个核心 Hook 实现前端权限控制：

```typescript
// 全局权限检查
function usePermissions() {
  const user = useSelector(selectCurrentUser);
  const featureFlags = useSelector(selectFeatureFlags);
  return {
    canViewCases: hasRole(user, 'CaseViewer'),
    canEditCases: hasRole(user, 'CaseEditor'),
    canManageUsers: hasRole(user, 'Admin'),
    isFeatureEnabled: (flag: string) => featureFlags[flag] === true
  };
}

// 案件级权限检查
function useCasePermissions(caseId: string) {
  const { data: caseData } = useGetCaseQuery(caseId);
  const permissions = usePermissions();
  return {
    canAssign: permissions.canEditCases && caseData?.status === 'Open',
    canClose: permissions.canEditCases && caseData?.status !== 'Closed',
    canExport: permissions.canViewCases && caseData?.hasReport
  };
}
```

### 菜单过滤

```
后端返回完整菜单树 --> Redux middleware 按角色过滤 --> 写入 menuSlice --> 侧边栏渲染
```

未授权菜单项不渲染到 DOM（非 CSS 隐藏），防止通过开发工具绕过前端权限控制。

---

## 关联技术

- [-> Redux Toolkit](../frontend/redux-toolkit.md) -- 状态管理核心
- [-> API 层架构](api-layer.md) -- 服务器状态获取与缓存
- [-> 实时通信](realtime-communication.md) -- SignalR 事件驱动状态更新
