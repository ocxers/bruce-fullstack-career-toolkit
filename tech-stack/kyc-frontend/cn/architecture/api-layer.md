# API 层架构

## 基本信息

| 属性     | 值                        |
| -------- | ------------------------- |
| 核心库   | Axios ^0.26.1 + RTK Query |
| 所属层级 | 架构                      |

## 概述

API 层采用双轨制设计，兼顾声明式数据获取与命令式请求控制两种场景。
RTK Query 作为主要数据获取方案，负责绝大多数 CRUD 操作；
Axios 实例作为辅助方案，服务于 async thunks 及非 RTK 流程。

---

## RTK Query 配置

### baseQuery 基础查询

RTK Query 的 `baseQuery` 封装了以下核心逻辑：

- **动态 Base URL**：从 localStorage 读取环境配置，支持运行时切换后端地址
- **Bearer Token 注入**：从 cookies 中提取认证令牌，自动附加到请求头
- **查询参数序列化**：使用 QS 库，`arrayFormat: 'repeat'` 格式处理数组参数
- **Mock 支持**：通过 `VITE_ENABLE_MOCK` 环境变量启用 MSW 拦截，开发阶段无需依赖后端

### 响应校验规则

| HTTP 方法          | 响应体要求                                |
| ------------------ | ----------------------------------------- |
| GET                | 必须包含 `body`，否则视为异常响应         |
| POST / PUT / PATCH | 允许空响应体（HTTP 204 / 205 状态码）     |

### Cache 标签体系

RTK Query 通过标签机制实现精准缓存失效：

```
CaseCommonInfo   -- 案件通用信息
AmlCase          -- 反洗钱案件数据
Journey          -- 客户旅程
UsersList        -- 用户列表
ConfigData       -- 平台配置（缓存时长 1800s / 30 分钟）
```

当 mutation 完成后，通过 `invalidatesTags` 声明需刷新的标签，RTK Query 自动重新请求对应 query。

---

## Axios 拦截器

### 请求拦截器

```typescript
axiosInstance.interceptors.request.use((config) => {
  const token = getCookieToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  if (config.headers['X-No-Auth']) {
    delete config.headers.Authorization;
    delete config.headers['X-No-Auth'];
  }
  return config;
});
```

**职责**：注入 Bearer Token、按需移除认证头（公开接口）、标记请求方法供响应拦截器使用。

### 响应拦截器

```typescript
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      throw new AuthError('Session expired');
    }
    if (error.response?.status === 400) {
      return Promise.reject(error.response.data?.message);
    }
    return Promise.reject(error);
  }
);
```

**职责**：401 抛出 `AuthError` 触发全局认证失败处理；400 提取后端错误消息供 UI 展示。

---

## 错误处理流水线

从 API 响应到用户界面，错误经过多层处理：

```
API Response
  --> RTK Query middleware
       --> responseHandler
       |     |-- 控制全局 loading 状态
       |     |-- 触发 SignalR 刷新（如需要）
       |     |-- 执行缓存预热逻辑
       --> errorHandler
             |-- 401 --> 重定向到登录页 (/)
             |-- 403 --> 重定向到案件列表或错误页
             |-- 404 --> 展示 Not Found 页面
             |-- 其他 --> 全局错误提示 (Toast)
```

每一层只处理自身关心的错误类型，未处理的错误向上冒泡至全局处理器。

---

## 缓存预热机制

应用启动时，从 localStorage 加载上次持久化的配置数据，注入为 RTK Query 初始缓存状态：

```typescript
const preloadedState = {
  [apiSlice.reducerPath]: {
    ...apiSlice.reducer(undefined, { type: 'INIT' }),
    queries: restoreQueriesFromLocalStorage()
  }
};

const store = configureStore({ preloadedState });
```

**适用场景**：平台配置、枚举字典、用户权限等低频变更数据。
**失效策略**：版本变更时调用 `invalidateConfigurationCacheOnVersionChange()` 清除旧缓存。

---

## 关联技术

- [-> Redux Toolkit](../frontend/redux-toolkit.md) -- 状态管理与 RTK Query 集成
- [-> 实时通信](realtime-communication.md) -- SignalR 事件触发缓存刷新
- [-> 数据流](data-flow.md) -- 完整的数据流转路径
