# Colleague-Core Monorepo 技术全景文档

> 本文档面向合作程序员与新加入开发者，提供项目架构、技术栈、模块职责及贡献者分析的全面参考。  
> 文档生成日期：2026-02-28

---

## 目录

1. [项目概览](#1-项目概览)
2. [核心贡献者分析：ocxers@gmail.com](#2-核心贡献者分析ocxersgmailcom)
3. [Monorepo 根目录](#3-monorepo-根目录)
4. [colleague-fe：核心前端](#4-colleague-fe核心前端)
5. [colleague-be：核心后端](#5-colleague-be核心后端)
6. [colleague-chat-extension：浏览器扩展](#6-colleague-chat-extension浏览器扩展)
7. [colleague-agent：AI 代理服务](#7-colleague-agentai-代理服务)
8. [colleague-connect：教育系统集成](#8-colleague-connect教育系统集成)
9. [colleague-processes：定时任务与后台进程](#9-colleague-processes定时任务与后台进程)
10. [技术栈速查表](#10-技术栈速查表)
11. [学习路径建议](#11-学习路径建议)

---

## 1. 项目概览

### 1.1 产品定位

Colleague 是一个面向 K-12 教育的 AI 驱动平台，主要功能包括：

- **教案管理**：创建、编辑、组织教案与文件夹
- **AI 辅助**：生成教案、幻灯片、评分、讨论、头脑风暴等
- **课堂管理**：班级、作业、学生提交、AI 评分
- **文档与素材**：文档上传、处理、对比、富文本编辑
- **集成能力**：OneRoster、LTI、SSO、Microsoft Teams、Google Classroom 等

### 1.2 Monorepo 结构

```
colleague-core/
├── package.json              # 根协调脚本
├── colleague-fe/             # 核心前端 SPA
├── colleague-be/             # 核心后端 API 服务
├── colleague-chat-extension/ # Chrome/Edge 浏览器扩展
├── colleague-agent/          # AI 代理（Claude Agent、Puppeteer 等）
├── colleague-connect/        # OneRoster 等教育系统集成
├── colleague-processes/      # 定时任务与后台脚本
└── colleague-pptist/        # 幻灯片编辑微应用（本文档不分析其提交历史）
```

### 1.3 运行要求

- **Node.js**：>= 22.0.0
- **包管理器**：Yarn 4.9.x+
- **主要外部服务**：Elasticsearch、Redis、PostgreSQL、S3、各类 AI 提供商

---

## 2. 核心贡献者分析：ocxers@gmail.com

> 说明：以下分析**排除** `colleague-pptist` 的提交历史。

### 2.1 是否从项目创建之初就参与？

**结论：是。ocxers@gmail.com（Bruce Chi）是 Colleague 项目的创建者与核心开发者。**

| 证据类型 | 说明 |
|---------|------|
| **首次提交** | 2022-08-02 11:33:07，提交信息 `initial project` |
| **提交哈希** | `d9e4692cd` |
| **提交内容** | 引入 React/TypeScript 前端项目骨架（`src/App.tsx`、`config/`、`src/api/` 等） |
| **说明** | 2020 年仓库中的 Vue 项目为外部引入，非 Colleague 本体；Colleague 实际起点为 2022-08-02 的 `initial project` |

### 2.2 提交量统计（排除 pptist）

| 指标 | 数值 |
|-----|------|
| **全仓库提交数（排除 pptist）** | 约 3,880 次 |
| **全仓库提交数（含 pptist）** | 约 4,912 次 |
| **主要贡献者排名** | 第一 |

### 2.3 各子项目提交分布（排除 pptist）

| 项目 | ocxers 提交数 | 说明 |
|-----|---------------|------|
| colleague-fe | 544 | 前端主应用 |
| colleague-be | 325 | 后端 API |
| colleague-agent | 41 | AI 代理 |
| colleague-chat-extension | 13 | 浏览器扩展 |
| colleague-processes | 1 | 定时任务 |
| colleague-connect | 0 | 教育系统集成 |

> 注：Monorepo 于 2025 年通过 subtree 合并，部分历史在路径过滤下可能未完全计入。

### 2.4 代码中的署名

- `colleague-fe/src/event/eventBus.ts`：文件头 `Author: ocxers@gmail.com`
- `colleague-chat-extension/package.json`：`contributors` 中包含 `"ocxers <ocxers@gmail.com>"`

### 2.5 Monorepo 初始化

- 提交 `4dad74f602`、`64272c186`：`chore/EDU-1764 initilize mono repo`
- ocxers 参与了当前 monorepo 结构的搭建与整合。

---

## 3. Monorepo 根目录

### 3.1 职责

协调各子项目的安装、开发与构建，不包含业务逻辑。

### 3.2 技术栈

- **包管理**：Yarn Workspaces
- **并发执行**：`concurrently`
- **Node**：>= 22.0.0

### 3.3 常用脚本

| 脚本 | 说明 |
|-----|------|
| `yarn dev` | 并发启动 BE、FE、PPTIST 开发服务 |
| `yarn dev:be` | 启动后端 |
| `yarn dev:fe` | 启动前端 |
| `yarn dev:extension` | 构建扩展开发版 |
| `yarn install:all` | 安装所有子项目依赖 |
| `yarn build:all` | 构建所有子项目 |

---

## 4. colleague-fe：核心前端

### 4.1 职责

主前端 SPA，承载平台主要用户界面与交互。

### 4.2 技术栈

#### 4.2.1 核心框架与构建

| 类别 | 技术 | 版本 |
|-----|------|------|
| 框架 | React | ^18.3.1 |
| 构建 | Vite | ^7.3.1 |
| 语言 | TypeScript | ^5.7.2 |
| 路由 | React Router | ^6.28.0 |

#### 4.2.2 UI 与样式

| 类别 | 技术 | 说明 |
|-----|------|------|
| 主 UI 库 | Material-UI (MUI) | ^6.4.12 |
| 无头组件 | Radix UI | Avatar、Dialog、Dropdown、Popover、Select 等 |
| 动画 | Framer Motion | ^11.11.9 |
| 动画 | GSAP | ^3.13.0 |
| 动画 | @react-spring/web | ^10.0.1 |
| 样式 | Tailwind CSS | ^3.3.3 |
| 样式 | Emotion | @emotion/react, @emotion/styled |
| 样式 | SCSS Modules | 组件级样式 |
| 工具类 | tailwind-merge, clsx, class-variance-authority | 样式组合 |

#### 4.2.3 状态管理

| 技术 | 说明 |
|-----|------|
| Redux Toolkit | 全局状态、RTK Query |
| Zustand | 轻量状态 |

#### 4.2.4 数据与 API

| 技术 | 说明 |
|-----|------|
| Apollo Client | GraphQL |
| Axios | REST |
| graphql-ws | WebSocket 订阅 |
| Socket.IO Client | 实时通信 |

#### 4.2.5 富文本与文档

| 技术 | 说明 |
|-----|------|
| Plate.js (@udecode/plate-*) | 富文本编辑器 |
| Slate | 底层编辑器 |
| Monaco Editor | 代码编辑 |
| docx, mammoth-plus | Word 文档处理 |
| PDF.js | PDF 渲染 |

#### 4.2.6 图表与可视化

| 技术 | 说明 |
|-----|------|
| ECharts | 图表 |
| Vega-Embed | 可视化 |
| Mermaid | 流程图、时序图 |
| Excalidraw | 手绘风格绘图 |
| Three.js | 3D |

#### 4.2.7 视频与媒体

| 技术 | 说明 |
|-----|------|
| Remotion | 视频合成 |
| Video.js / videojs-record | 视频播放与录制 |
| Microsoft Cognitive Services Speech SDK | 语音 |
| Web Speech API | 语音识别 |

#### 4.2.8 认证与集成

| 技术 | 说明 |
|-----|------|
| @azure/msal-browser, @azure/msal-react | Microsoft 认证 |
| @react-oauth/google | Google OAuth |
| @microsoft/teams-js | Microsoft Teams |

### 4.3 目录结构

```
colleague-fe/src/
├── index.tsx              # 入口
├── App.tsx                # 根组件
├── routes.ts              # 路由配置
├── constants/             # 常量
├── components/            # 通用组件
├── pages/                 # 页面（按功能模块）
│   ├── Auth/              # 登录、注册、SSO
│   ├── LessonPlan/        # 教案
│   ├── AIChat/            # AI 对话、生成
│   ├── Classroom/         # 课堂、作业、评分
│   ├── Documents/         # 文档
│   ├── Assistant/         # AI 助手
│   ├── Slides/            # 幻灯片
│   ├── OrgInsights/       # 组织洞察
│   └── ...
├── state/                 # Redux slices
├── hooks/                 # 自定义 Hooks
├── api/                   # API 封装
├── services/rtkQueries/   # RTK Query 定义
├── utils/                 # 工具函数
├── typings/               # 类型定义
├── event/                 # 事件总线（eventBus.ts）
└── editor/                # 编辑器相关
```

### 4.4 开发命令

| 命令 | 说明 |
|-----|------|
| `yarn start` | 开发服务器（端口 3001） |
| `yarn build` | 生产构建 |
| `yarn serve` | 预览构建 |
| `yarn prettier` | 格式化 |
| `yarn test` | Vitest 测试 |

### 4.5 主要功能模块

- **LessonPlan**：教案 CRUD、文件夹、模板
- **AIChat**：AI 对话、生成教案/幻灯片/评分
- **Classroom**：班级、作业、学生提交、AI 评分、讨论
- **Assistant**：AI 教学助手
- **Documents**：文档上传、处理、对比
- **Slides**：幻灯片生成与编辑
- **OrgInsights**：组织级数据分析
- **Auth**：登录、注册、SSO、LTI

---

## 5. colleague-be：核心后端

### 5.1 职责

主后端服务：GraphQL/REST API、业务逻辑、数据存储、认证、实时通信、AI 集成。

### 5.2 技术栈

#### 5.2.1 核心框架

| 类别 | 技术 | 版本 |
|-----|------|------|
| 框架 | Express | ^5.1.0 |
| 语言 | TypeScript | ^5.7.2 |
| 运行时 | tsx | 开发时编译运行 |

#### 5.2.2 API 层

| 技术 | 说明 |
|-----|------|
| @apollo/server | GraphQL 服务 |
| @as-integrations/express5 | Express 集成 |
| graphql-ws | WebSocket 订阅 |
| graphql-subscriptions | 订阅支持 |

#### 5.2.3 数据存储

| 技术 | 说明 |
|-----|------|
| Elasticsearch (@elastic/elasticsearch) | 主数据存储与搜索 |
| Redis | 缓存、Pub/Sub、BullMQ |
| PostgreSQL (pg) | 关系型数据（部分场景） |
| AWS S3 (@aws-sdk/client-s3) | 文件存储 |

#### 5.2.4 实时与任务

| 技术 | 说明 |
|-----|------|
| Socket.IO | 实时通信 |
| BullMQ | 任务队列 |
| @socket.io/redis-adapter | Socket.IO 多实例 |

#### 5.2.5 AI 集成

| 技术 | 说明 |
|-----|------|
| OpenAI (openai) | GPT 系列 |
| Anthropic (@anthropic-ai/sdk) | Claude |
| Google GenAI (@google/genai) | Gemini |
| AWS Bedrock | Bedrock 模型 |
| Replicate | 第三方模型 |

#### 5.2.6 认证与集成

| 技术 | 说明 |
|-----|------|
| jsonwebtoken, jwks-rsa | JWT |
| @azure/msal-node | Microsoft 认证 |
| googleapis | Google API |
| ims-lti | LTI 集成 |
| Stripe | 支付 |

### 5.3 目录结构

```
colleague-be/src/
├── app.ts                 # 入口
├── graphql/
│   ├── typeDefs/          # GraphQL 类型定义
│   └── resolvers/        # 解析器
├── models/                # 数据模型（ES 等）
├── controllers/           # 业务逻辑
├── routes/                # REST 路由
├── middleware/            # 认证、配置等
├── services/              # 外部服务、AI 等
├── workers/               # BullMQ Workers
├── redis/                 # Redis 客户端
├── config/                # 配置、索引定义
├── directives/            # GraphQL 指令（@auth 等）
└── typings/               # 类型
```

### 5.4 开发命令

| 命令 | 说明 |
|-----|------|
| `yarn dev` | 开发模式（端口 4007） |
| `yarn build` | 类型检查 |
| `yarn typings` | 生成 GraphQL 类型 |
| `yarn lint` | ESLint |
| `yarn import:data:all` | 导入教育内容数据 |
| `yarn reindex` | 重建 ES 索引 |

### 5.5 GraphQL 模块

- **auth**：登录、注册、SSO、邀请、激活
- **lessonPlan**：教案、文件夹
- **classroom**：班级、作业、提交
- **organization**：组织、成员
- **slides**：幻灯片
- **coreDocs**：核心文档
- **aiProvider**：AI 提供商配置
- **notification**：通知
- **research**：研究相关

---

## 6. colleague-chat-extension：浏览器扩展

### 6.1 职责

Chrome/Edge 扩展，在浏览器中直接使用 Colleague AI（阅读、总结、对话等）。

### 6.2 技术栈

| 类别 | 技术 | 说明 |
|-----|------|------|
| 框架 | Preact | 轻量 React 替代 |
| React 兼容 | preact/compat | react/react-dom 别名 |
| 构建 | esbuild | 打包 |
| UI | Material-UI | ^5.11.9 |
| 状态 | Redux Toolkit | ^1.9.3 |
| 样式 | Tailwind, Emotion, github-markdown-css | |
| 数学 | rehype-katex, remark-math | |
| Markdown | react-markdown, remark-gfm | |
| 其他 | webextension-polyfill | 跨浏览器 API |

### 6.3 构建产物

- `src/content-script/index.tsx`：内容脚本
- `src/background/index.ts`：后台脚本
- `src/popup/index.tsx`：弹出页
- `src/options/index.tsx`：选项页

### 6.4 开发命令

| 命令 | 说明 |
|-----|------|
| `npm run build` | 生产构建 |
| `npm run build:dev` | 开发构建 |
| `npm run watch` | 监听并自动构建 |

### 6.5 贡献者

- support@hensuninnovation.com
- ocxers <ocxers@gmail.com>

---

## 7. colleague-agent：AI 代理服务

### 7.1 职责

独立代理服务：与 Claude Agent 等交互、Puppeteer 自动化、后台任务执行。

### 7.2 技术栈

| 类别 | 技术 | 说明 |
|-----|------|------|
| 语言 | TypeScript | |
| AI | @anthropic-ai/claude-agent-sdk | Claude Agent |
| 任务队列 | BullMQ | 与 colleague-be 共享 |
| 浏览器 | Puppeteer | 自动化 |
| 存储 | Elasticsearch, Redis | |
| 开发 | ts-node, nodemon | 热重载 |

### 7.3 开发命令

| 命令 | 说明 |
|-----|------|
| `yarn dev` | 开发模式 |
| `yarn build` | 编译 |
| `yarn start` | 运行编译后代码 |

---

## 8. colleague-connect：教育系统集成

### 8.1 职责

通过 OneRoster 等标准与外部教育系统（SIS、LMS）同步数据。

### 8.2 技术栈

| 类别 | 技术 | 说明 |
|-----|------|------|
| 框架 | Express | ^5.1.0 |
| 语言 | TypeScript | |
| 调度 | node-cron | 定时任务 |
| 任务队列 | BullMQ | |
| 存储 | Elasticsearch | ^9.0.1 |
| HTTP | Axios | |

### 8.3 脚本

| 脚本 | 说明 |
|-----|------|
| `start` | 同步 Worker |
| `schedule` | 每日调度 |
| `dev` | 开发模式 |

---

## 9. colleague-processes：定时任务与后台进程

### 9.1 职责

执行定期后台脚本（如数据同步、AI 批处理等）。

### 9.2 技术栈

| 类别 | 技术 | 说明 |
|-----|------|------|
| 语言 | TypeScript (ESM) | type: "module" |
| 调度 | node-cron | ^4.2.1 |
| AI | OpenAI, Anthropic | |
| 存储 | Elasticsearch | 8.4.0 |

### 9.3 脚本

| 脚本 | 说明 |
|-----|------|
| `start` | 编译并运行 |
| `script` | 立即执行一次 |

---

## 10. 技术栈速查表

| 项目 | 框架/运行时 | 构建 | 数据/存储 | 主要特性 |
|-----|-------------|------|-----------|----------|
| colleague-fe | React 18 | Vite | Apollo, RTK | SPA、Plate 编辑器、MUI |
| colleague-be | Express 5 | tsx | ES, Redis, pg, S3 | GraphQL、Socket.IO、BullMQ、多 AI |
| colleague-chat-extension | Preact | esbuild | - | Chrome 扩展 |
| colleague-agent | Node/ts-node | tsc | ES, Redis | Claude Agent、Puppeteer |
| colleague-connect | Express 5 | tsc | ES | OneRoster、node-cron |
| colleague-processes | Node ESM | tsc | ES | node-cron、AI 批处理 |

---

## 11. 学习路径建议

### 11.1 快速上手

1. 阅读 `colleague-fe/CLAUDE.md`、`colleague-be/CLAUDE.md`
2. 配置 `.env`（ES、Redis、AI 密钥等）
3. 运行 `yarn install:all`、`yarn dev`
4. 访问前端 `http://localhost:3001`、GraphQL `http://localhost:4007/graphql`

### 11.2 前端深入

1. `src/routes.ts`：路由与页面映射
2. `src/state/`：Redux 结构
3. `src/services/rtkQueries/`：API 调用
4. `src/pages/`：按模块阅读（如 Classroom、AIChat）
5. `src/editor/`：Plate 编辑器

### 11.3 后端深入

1. `src/app.ts`：服务启动与中间件
2. `src/graphql/typeDefs/`：Schema
3. `src/graphql/resolvers/`：解析器
4. `src/models/`：数据访问
5. `src/workers/`：异步任务

### 11.4 扩展与集成

1. `colleague-chat-extension/build.mjs`：构建流程
2. `colleague-connect`：OneRoster 同步逻辑
3. `colleague-agent`：Claude Agent 与 Puppeteer 用法

---

## 附录：验证 ocxers 贡献的命令

```bash
# 提交数量（排除 pptist）
git log --all --author="ocxers@gmail.com" --oneline -- . ':!colleague-pptist' | wc -l

# 最早提交
git log --all --author="ocxers@gmail.com" --format="%ai %s" --reverse | head -1

# 代码中的作者署名
grep -r "ocxers@gmail.com" colleague-fe colleague-chat-extension
```

---

*文档结束*
