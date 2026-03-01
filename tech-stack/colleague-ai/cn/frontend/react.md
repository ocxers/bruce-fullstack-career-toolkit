# React

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://react.dev |
| 官方文档 | https://react.dev/reference/react |
| GitHub | https://github.com/facebook/react |
| 项目中的版本 | ^18.3.1 (react), ^18.3.1 (react-dom) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

React 是 Meta 开发的声明式 UI 库，用于构建组件化的用户界面。核心特点：
- **虚拟 DOM**：通过 diff 算法最小化真实 DOM 操作，提升渲染性能
- **组件化架构**：UI 拆分为可复用的独立组件，每个组件管理自身状态和渲染逻辑
- **Hooks 范式**：React 18 全面拥抱函数式组件 + Hooks，替代 class 组件的生命周期模式

## 为什么选它？

Colleague AI 主应用选择 React 的核心原因：

1. **生态成熟度**：MUI、Plate Editor、Remotion 等关键依赖均为 React-first
2. **TypeScript 集成**：React 18 + TS 的类型推断极为成熟，40+ 页面组件均使用 `.tsx`
3. **团队技能覆盖**：React 在教育科技领域招聘池最大
4. **并发特性**：React 18 的 StrictMode 和 Concurrent Features 为未来升级 React 19 做准备

| 特性 | React | Vue | Angular |
|------|-------|-----|---------|
| 学习曲线 | 中等 | 较低 | 较陡 |
| 生态规模 | 最大 | 大 | 中 |
| TypeScript 支持 | 原生 | 原生 | 内建 |
| 组件库选择 | MUI / Ant Design / Radix | Element Plus / Naive UI | Angular Material |
| 本项目使用场景 | 主应用 (40+ 页面) | 幻灯片编辑器 (pptist) | 未使用 |

> 注意：本项目同时使用了 React 和 Vue —— React 负责主应用，Vue 3 负责嵌入式幻灯片编辑器 (colleague-pptist)，通过 Qiankun 微前端集成。

## 在项目中怎么用的？

### 使用场景 1：应用入口与 Provider 嵌套

应用采用经典的 Provider 模式，在 `App.tsx` 中层层嵌套全局上下文：

```tsx
// App.tsx — 应用入口
const App = () => {
  return (
    <React.StrictMode>
      <ColleagueProvider>
        <ColleagueRouter>
          <Root />
        </ColleagueRouter>
      </ColleagueProvider>
    </React.StrictMode>
  )
}
```

`ColleagueProvider` 包裹了 8 层 Provider，从外到内依次为：
- `ThemeWrapper` — MUI 主题
- `Provider store={store}` — Redux 全局状态
- `ApolloProvider` — GraphQL 客户端
- `SnackbarProvider` — 通知系统
- `SocketContextProvider` — WebSocket 连接
- `GenerationBannerProvider` — AI 生成进度
- `MsalProvider` / `GoogleAuthProvider` — SSO 认证
- `LiveAPIProvider` — 实时 API (Google Gemini Live)

### 使用场景 2：40+ 页面组件按功能域组织

```
src/pages/
├── AIChat/            # AI 对话与课程生成
├── AiGradingTool/     # AI 评分工具
├── Assistant/         # AI 助手
├── Auth/              # 认证登录
├── Classroom/         # 课堂管理
├── CoreDocs/          # 文档管理
├── Diagram/           # 图表编辑
├── GenerateSlides/    # 幻灯片生成
├── Interactive/       # 互动活动
├── LessonPlan/        # 教案编辑
├── LiveChat/          # 实时聊天
├── Podcast/           # 播客生成
├── Slides/            # 幻灯片展示
├── ... (40+ 功能模块)
```

### 使用场景 3：路由配置 (React Router 6)

```tsx
// ColleagueRouter.tsx
const ColleagueRouter = ({ children }) => {
  return (
    <Router>
      <DebugProvider>
        <CreditCheckProvider>{children}</CreditCheckProvider>
      </DebugProvider>
    </Router>
  )
}
```

路由层额外注入了 `DebugProvider`（调试模式）和 `CreditCheckProvider`（积分检查）。

## 关键概念

1. **函数式组件 + Hooks**：项目中 100% 使用函数式组件，主要 Hooks 包括 `useState`、`useCallback`、`useMemo`、`useRef`、`useEffect`
2. **自定义 Hooks 体系**：`src/hooks/` 下按领域组织了 26 个 hook 目录（agent、editor、classroom、liveChat 等），封装业务逻辑复用
3. **Context API**：5 个全局 Context（CreditCheck、Debug、GenerationBanner、GoogleAuth、Socket）+ LiveChat 子 Context
4. **React.StrictMode**：开发环境启用严格模式，提前检测不安全的生命周期和副作用
5. **受控组件模式**：表单输入（Formik + Yup 验证）和编辑器内容均采用受控组件，数据流向单一可预测

## 踩坑与经验

1. **Provider 地狱**：8 层嵌套 Provider 是 React 大型应用的常见问题。当前项目通过 `ColleagueProvider` 组件聚合，但后续可考虑 Provider 合并工具（如 `react-combine-providers`）
2. **StrictMode 双渲染**：开发环境中 `React.StrictMode` 会导致组件挂载两次，对接第三方库（如 Plate Editor）时需注意副作用幂等
3. **React 18 + Slate/Plate 兼容**：`slate-react` ^0.98.3 在 React 18 Concurrent Mode 下有已知的选区抖动问题，通过锁定版本规避
4. **大量 RTK Query 中间件**：store 配置中有 6 个 API middleware，需关闭 `serializableCheck` 和 `immutableCheck` 以避免性能问题

## 延伸学习

- [React 18 并发特性详解](https://react.dev/blog/2022/03/29/react-v18)
- [React Hooks 设计模式](https://react.dev/learn/reusing-logic-with-custom-hooks)
- [React TypeScript Cheatsheet](https://react-typescript-cheatsheet.netlify.app/)
- [React Router 6 文档](https://reactrouter.com/)

## 关联技术
- [Vite](./vite.md) — 构建工具与开发服务器
- [Material UI](./material-ui.md) — 组件库与主题系统
- [状态管理](./state-management.md) — Redux Toolkit + Zustand
- [样式方案](./styling.md) — Tailwind CSS + Emotion
- [Plate Editor](./plate-editor.md) — 富文本编辑器
- [Framer Motion](./framer-motion.md) — 动画库
- [Vue](./vue.md) — 幻灯片编辑器子应用
- [GraphQL](../backend/graphql.md) — Apollo Client 数据层
