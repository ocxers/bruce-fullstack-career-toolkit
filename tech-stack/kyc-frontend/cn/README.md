# KYC VCD Frontend — 技术栈深度解析

## 项目简介

KYC VCD Frontend 是一个企业级 Know Your Customer（了解你的客户）合规审查平台的前端应用。基于 React 18 + TypeScript 构建，提供案件管理、AML（反洗钱）审查、持续监控、组织架构图、文档处理等核心功能，支持多语言（7 种语言）、多品牌主题定制和实时 WebSocket 通信。

## 架构概览

```mermaid
graph TB
    subgraph Client["浏览器端"]
        UI["React 18 + MUI 6"]
        Router["React Router 6"]
        State["Redux Toolkit + RTK Query"]
        I18n["i18next (7 种语言)"]
        WS["SignalR WebSocket"]
        BC["BroadcastChannel (跨标签页)"]
    end

    subgraph Build["构建工具链"]
        Vite["Vite 7"]
        TS["TypeScript 5"]
        ESLint["ESLint + Prettier"]
        Husky["Husky + lint-staged"]
    end

    subgraph Testing["测试体系"]
        Jest["Jest + RTL"]
        Cypress["Cypress E2E"]
        MSW["MSW Mock"]
    end

    UI --> Router
    UI --> State
    UI --> I18n
    State -->|RTK Query| API["REST API"]
    WS -->|实时事件| State
    BC -->|跨标签页同步| WS
    Vite --> UI
    TS --> UI
```

## 技术索引

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| React | 前端框架 | ^18.2.0 | 组件化 UI 库，项目核心框架 | [→ 详情](frontend/react.md) |
| TypeScript | 前端语言 | ^5.8.4 | 强类型 JavaScript 超集 | [→ 详情](devops/typescript.md) |
| MUI (Material-UI) | UI 组件库 | ^6.4.3 | Google Material Design 组件库 | [→ 详情](frontend/mui.md) |
| React Router | 路由 | ^6.29.0 | 客户端路由管理 | [→ 详情](frontend/react-router.md) |
| Redux Toolkit | 状态管理 | ^1.9.5 | 全局状态管理 + RTK Query | [→ 详情](frontend/redux-toolkit.md) |
| Tailwind CSS | 样式 | ^3.3.3 | 原子化 CSS 工具类框架 | [→ 详情](frontend/tailwindcss.md) |
| Emotion | CSS-in-JS | ^11.14.0 | MUI 底层样式引擎 | [→ 详情](frontend/emotion.md) |
| Vite | 构建工具 | ^7.1.12 | 下一代前端构建工具 | [→ 详情](devops/vite.md) |
| i18next | 国际化 | ^21.6.14 | 多语言翻译框架 | [→ 详情](frontend/i18next.md) |
| Formik + Yup | 表单 | ^2.4.3 / ^0.32.11 | 表单状态管理 + Schema 验证 | [→ 详情](frontend/formik-yup.md) |
| ECharts | 数据可视化 | ^5.4.3 | 企业级图表库 | [→ 详情](frontend/echarts.md) |
| D3 | 数据可视化 | ^7.8.5 | 数据驱动的文档操作库 | [→ 详情](frontend/d3.md) |
| SignalR | 实时通信 | ^6.0.4 | .NET 生态 WebSocket 框架 | [→ 详情](architecture/realtime-communication.md) |
| Axios | HTTP 客户端 | ^0.26.1 | API 请求库 | [→ 详情](architecture/api-layer.md) |
| ESLint + Prettier | 代码质量 | ^8.47.0 / ^2.6.2 | 代码规范和格式化 | [→ 详情](devops/eslint-prettier.md) |
| Jest | 单元测试 | ^27.4.3 | JavaScript 测试框架 | [→ 详情](testing/jest.md) |
| Cypress | E2E 测试 | ^10.1.0 | 端到端测试框架 | [→ 详情](testing/cypress.md) |
| MSW | API Mock | ^0.39.2 | Service Worker 拦截 API | [→ 详情](testing/msw.md) |

## 技术关系图

```mermaid
graph LR
    subgraph UI层
        React --> MUI
        React --> Emotion
        MUI --> Emotion
        React --> TailwindCSS
    end

    subgraph 数据层
        RTK["Redux Toolkit"] --> RTKQuery["RTK Query"]
        RTKQuery --> Axios
        Axios --> API["REST API"]
    end

    subgraph 表单
        Formik --> Yup
    end

    subgraph 可视化
        ECharts
        D3
    end

    subgraph 实时通信
        SignalR --> BroadcastChannel
    end

    subgraph 构建
        Vite --> TypeScript
        Vite --> ESLint
        Vite --> Prettier
    end

    React --> RTK
    React --> Formik
    React --> ECharts
    React --> D3
    React --> SignalR
    React --> i18next
    React --> ReactRouter["React Router"]
```

## 项目目录结构

```
src/
├── api/                 # API 接口层（Axios 实例 + 请求封装）
├── assets/              # 静态资源（图片、SVG、Lottie 动画）
├── components/          # 70+ 共享 UI 组件
├── config/              # 环境配置
├── constants/           # 常量定义（存储键、枚举等）
├── containers/          # 容器组件
├── hoc/                 # 高阶组件（withLayout 等）
├── hooks/               # 30+ 自定义 Hooks
├── middlewares/         # Redux 中间件（错误处理、响应处理）
├── mock/                # MSW Mock 数据和 Handlers
├── models/              # 数据模型
├── pages/               # 15+ 页面组件
├── services/            # 业务服务层
├── state/               # Redux Store（14 个 Slices + RTK Query）
├── themes/              # MUI 主题定制 + 品牌主题
├── types/               # 全局类型定义
├── typings/             # 业务类型定义
├── utils/               # 工具函数（日期、字符串、存储等）
└── websocket/           # SignalR WebSocket 连接管理
```
