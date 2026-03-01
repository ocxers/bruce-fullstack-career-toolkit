# 实时通信架构

## 基本信息

| 属性     | 值                            |
| -------- | ----------------------------- |
| 核心库   | @microsoft/signalr ^6.0.4    |
| 辅助库   | broadcast-channel ^4.11.0     |
| 所属层级 | 架构                          |

## 概述

KYC 合规平台通过 SignalR 实现与 .NET 后端的实时 WebSocket 通信。
当案件状态变更、审计日志新增、报告生成完成等事件发生时，
后端通过 SignalR Hub 推送通知，前端据此刷新数据或更新 UI。
结合 BroadcastChannel API，所有浏览器标签页均可接收实时事件。

---

## SignalR 连接流程

### 建立连接

```typescript
const connection = new HubConnectionBuilder()
  .withUrl(`${signalRUrl}/kyc-hub?access_token=${token}`, {
    withCredentials: false,
    accessTokenFactory: () => token
  })
  .withAutomaticReconnect()
  .build();
```

**关键配置**：

| 配置项                   | 说明                                               |
| ------------------------ | -------------------------------------------------- |
| `access_token`           | 通过查询参数传递认证令牌（WebSocket 不支持自定义头）|
| `withCredentials`        | 设为 `false`，避免跨域 cookie 问题                 |
| `accessTokenFactory`     | 令牌工厂函数，重连时自动获取最新 token              |
| `withAutomaticReconnect` | 启用自动重连，断线后按递增间隔尝试恢复              |

### 连接生命周期

```
应用启动 --> useBootstrap() 获取 token --> 建立连接 --> 注册监听 --> 接收推送
连接断开 --> 自动重连 --> 成功: 恢复监听 / 失败: 降级轮询或提示刷新
```

---

## 事件类型

平台定义了以下 SignalR 事件，覆盖核心业务场景：

| 事件名称                                    | 说明           | 触发场景               |
| ------------------------------------------- | -------------- | ---------------------- |
| `REFRESH_TABLE`                             | 刷新数据表格   | 数据批量更新后         |
| `WORKFLOW_CHANGED`                          | 工作流状态更新 | 案件状态流转           |
| `AUDIT_TRAIL_ADDED`                         | 审计日志新增   | 用户操作被记录         |
| `CASE_GROUP_UPDATED`                        | 案件组更新     | 案件分组变更           |
| `CASE_SEARCH`                               | 搜索完成       | 异步搜索任务完成       |
| `REPORT_STATUS_UPDATED`                     | 报告状态变更   | 报告生成/审批完成      |
| `DOCUMENT_REQUEST_STATUS_UPDATED`           | 文档请求状态   | 客户文档提交/审核      |
| `CUSTOM_REPORT_DOCUMENT_STATUS_UPDATED`     | 自定义报告状态 | 自定义报告生成完成     |
| `REFRESH_LIVE_CASES`                        | 刷新 Live 案件 | 活跃案件列表变更       |
| `TEST_REGISTRY_PROFILE_CONNECTIVITY`        | 连接测试       | 注册表连通性检查       |
| `PROFILE_CHECK`                             | 配置文件检查   | 配置文件验证完成       |

---

## 跨标签页同步

### 问题与方案

浏览器中仅一个标签页维持 WebSocket 长连接。用户在多标签页操作时，
未持有连接的标签页无法收到实时推送。通过 BroadcastChannel API 解决：

```typescript
// 持有 WebSocket 连接的标签页：接收并广播
connection.on('REFRESH_TABLE', (payload) => {
  dispatch(apiSlice.util.invalidateTags(['CaseCommonInfo']));
  broadcastChannel.postMessage({ type: 'REFRESH_TABLE', payload });
});

// 其他标签页：监听广播
broadcastChannel.onmessage = (event) => {
  const { type, payload } = event.data;
  handleSignalREvent(type, payload);
};
```

**要点**：所有标签页共享同一频道名称；事件格式与 SignalR 推送一致，复用处理逻辑；标签页关闭时自动清理订阅。

---

## Custom Hooks

### useSignalRRefresh()

订阅 SignalR 刷新事件，自动触发 RTK Query 缓存失效：

```typescript
function useSignalRRefresh() {
  useEffect(() => {
    const handler = (eventType: string) => {
      dispatch(apiSlice.util.invalidateTags(mapEventToTags(eventType)));
    };
    signalRConnection.on('REFRESH_TABLE', handler);
    return () => signalRConnection.off('REFRESH_TABLE', handler);
  }, []);
}
```

### useBroadcast()

封装跨标签页消息的发送与接收：

```typescript
function useBroadcast(channelName: string) {
  const send = (message: BroadcastMessage) => {
    channel.postMessage(message);
  };
  const subscribe = (callback: (msg: BroadcastMessage) => void) => {
    channel.onmessage = (event) => callback(event.data);
  };
  return { send, subscribe };
}
```

---

## 关联技术

- [-> Redux Toolkit](../frontend/redux-toolkit.md) -- SignalR 事件驱动缓存失效
- [-> API 层架构](api-layer.md) -- RTK Query 标签体系与缓存刷新
