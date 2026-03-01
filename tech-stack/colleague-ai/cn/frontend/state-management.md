# 状态管理

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://redux-toolkit.js.org / https://zustand.docs.pmnd.rs |
| 官方文档 | https://redux-toolkit.js.org/introduction/getting-started |
| GitHub | https://github.com/reduxjs/redux-toolkit / https://github.com/pmndrs/zustand |
| 项目中的版本 | ^1.9.5 (@reduxjs/toolkit), ^8.1.2 (react-redux), ^5.0.8 (zustand) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

项目采用 **Redux Toolkit (RTK)** 作为主要全局状态管理方案，并引入了 **Zustand** 作为补充。

- **Redux Toolkit**：Redux 官方推荐的工具集，简化了 Redux 的 boilerplate 代码。包含 `createSlice`、`configureStore`、RTK Query 等核心 API
- **Zustand**：轻量级状态管理库，基于发布订阅模式，无需 Provider 包裹，API 极简

## 为什么选它？

项目面临的状态管理挑战：40+ 页面、36+ 个状态切片、6 个 RTK Query API、多种对话模式。

1. **Redux Toolkit 管理全局状态**：用户认证、课程计划、编辑器、课堂、各种 AI 对话等跨页面共享状态
2. **RTK Query 管理服务端状态**：GraphQL + REST API 的数据获取、缓存、失效策略
3. **Zustand 在依赖库中使用**：目前 Zustand ^5.0.8 已添加到依赖中 [推断]，可能用于新功能模块的局部状态

| 特性 | Redux Toolkit | Zustand | MobX | Recoil |
|------|--------------|---------|------|--------|
| 学习曲线 | 中等 | 低 | 中等 | 中等 |
| Boilerplate | 低 (createSlice) | 极低 | 低 | 低 |
| DevTools | 内建 | 中间件 | 有限 | 实验性 |
| 中间件生态 | 丰富 | 灵活 | N/A | N/A |
| 服务端状态 | RTK Query | 需配合 | N/A | N/A |
| Bundle Size | ~11KB | ~1KB | ~16KB | ~20KB |
| 本项目角色 | 主方案 (36 slices) | 补充方案 | 未使用 | 未使用 |

## 在项目中怎么用的？

### 使用场景 1：Redux Store 全局架构

项目在 `store.ts` 中配置了一个大型 Redux store：

```typescript
// store.ts — 36+ 个 reducer + 6 个 API middleware
export const store = configureStore({
  reducer: {
    // 核心业务
    app: appSlice.reducer,
    user: userSlice.reducer,
    editor: editorSlice.reducer,
    plan: planSlice.reducer,
    lessonPlan: lessonPlanSlice.reducer,

    // AI 功能
    chat: chatSlice.reducer,
    assistant: assistantSlice.reducer,
    aiGrading: aiGradingSlice.reducer,
    aiGenerateImage: aiGenerateImage.reducer,
    aiGeneratePodcast: aiGeneratePodcast.reducer,
    aiGenerateDiagram: aiGenerateDiagram.reducer,
    aiGenerateInteractive: aiGenerateInteractive.reducer,

    // 对话系统 (7 种对话类型)
    lessonPlanConversation: lessonPlanConversationSlice.reducer,
    agentNew: agentNewConversationSlice.reducer,
    assignmentConversation: assignmentConversationSlice.reducer,
    generateRubricConversation: generateRubricConversationSlice.reducer,
    discussionConversation: discussionConversationSlice.reducer,
    aiTutorConversation: aiTutorConversationSlice.reducer,
    aiGradingConversation: aiGradingConversationSlice.reducer,
    // ... 更多

    // RTK Query API
    [graphqlRoute.reducerPath]: graphqlRoute.reducer,
    [apiRoute.reducerPath]: apiRoute.reducer,
    [agentsGraphqlRoute.reducerPath]: agentsGraphqlRoute.reducer,
    [insightBaseRoute.reducerPath]: insightBaseRoute.reducer,
    [usageCheckRoute.reducerPath]: usageCheckRoute.reducer,
    [publicGraphqlRoute.reducerPath]: publicGraphqlRoute.reducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      immutableCheck: false,       // 关闭以提升性能
      serializableCheck: false     // 关闭以兼容非序列化数据
    })
      .concat(responseHandler)
      .concat(errorHandler)
      .concat(graphqlRoute.middleware)
      // ... 6 个 API middleware
})
```

### 使用场景 2：Redux Slice 按功能域拆分

`src/state/` 目录下的 36 个 slice 按功能域组织：

```
src/state/
├── app/                          # 全局应用状态 (loading, version)
├── user/                         # 用户信息 & 认证
├── editor/                       # 富文本编辑器状态
├── lessonPlan/                   # 教案 CRUD
├── classroom/                    # 课堂管理
├── chat/                         # AI 聊天
├── assistant/                    # AI 助手
├── aiGrading/                    # AI 评分
├── aiGradingTabs/                # AI 评分标签页
├── aiGenerateImage/              # AI 图片生成
├── aiGeneratePodcast/            # AI 播客生成
├── aiGenerateDiagram/            # AI 图表生成
├── aiGenerateInteractive/        # AI 互动活动生成
├── slides/                       # 幻灯片状态
├── speak/                        # 语音功能
├── liveChat/                     # 实时聊天
├── simulate/                     # 模拟课堂
│   ├── lessonPlanSimulateSlice
│   ├── generateLessonSimulateSlice
│   └── generatePodcastSlice
├── *Conversation/ (7 个)         # 各类 AI 对话状态
├── wizard/                       # 向导流程
├── draggableSplitContainer/      # 分屏容器布局
├── previewPanel/                 # 预览面板
├── teamsContext/                  # Microsoft Teams 集成
└── interactiveState/             # 互动活动运行时
```

### 使用场景 3：Context API 补充

除 Redux 外，项目使用 5 个 React Context 管理局部关注点：

```
src/contexts/
├── CreditCheckContext.tsx        # 用量/积分检查
├── DebugContext.tsx               # 调试模式开关
├── GenerationBannerContext.tsx    # AI 生成进度条
├── GoogleAuthContext.tsx          # Google 登录
├── SocketContext.tsx              # WebSocket 连接
└── liveChat/                     # 实时聊天上下文
    └── LiveAPIContext.tsx         # Gemini Live API
```

## 关键概念

1. **Redux Slice 模式**：每个功能域一个 `slice.ts` 文件，包含 actions 和 reducers，通过 `createSlice` 自动生成 action creators
2. **RTK Query**：6 个 API route (graphqlRoute, apiRoute, agentsGraphqlRoute, insightBaseRoute, usageCheckRoute, publicGraphqlRoute) 管理服务端数据的获取和缓存
3. **自定义 Hooks 封装**：`src/hooks/common/useDispatch.ts` 和 `useSelector.ts` 封装类型安全的 Redux Hooks
4. **对话状态模式**：7 种 AI 对话类型（lessonPlan、assignment、rubric、discussion、aiTutor、studentGrowth、aiGrading）共享相似的 slice 结构
5. **store2 本地持久化**：使用 `store2` 库（非 Zustand）实现 `useStoredState` Hook，将部分状态持久化到 localStorage

## 踩坑与经验

1. **Store 体积膨胀**：36+ slices + 6 API middleware 导致 store 配置文件冗长。建议后续按功能域拆分为多个 store 配置文件，或使用 `combineSlices` API
2. **关闭 serializableCheck**：出于性能考虑关闭了 RTK 的序列化检查，这意味着非序列化值（如 Date、Map）可能意外进入 store，需团队自律
3. **对话 Slice 重复**：7 个 `*Conversation` slice 结构相似，存在大量重复代码。可考虑创建通用的 `createConversationSlice` 工厂函数
4. **RTK Query vs Apollo Client**：项目同时使用 RTK Query 和 Apollo Client 进行 GraphQL 请求，职责划分为：Apollo 处理 subscription 和复杂缓存，RTK Query 处理简单的 query/mutation

## 延伸学习

- [Redux Toolkit 官方教程](https://redux-toolkit.js.org/tutorials/overview)
- [RTK Query 高级用法](https://redux-toolkit.js.org/rtk-query/overview)
- [Zustand 入门指南](https://zustand.docs.pmnd.rs/getting-started/introduction)
- [React 状态管理方案对比 (2024)](https://react.dev/learn/managing-state)

## 关联技术
- [React](./react.md) — 框架基础，Hooks 和 Context API
