# Colleague-Core 项目技术深度分析

本文档旨在深入分析 `colleague-core` monorepo，提供一个全面的技术概览，以帮助新加入的开发者快速了解项目架构、技术栈和历史背景。

## 1. 核心贡献者分析：ocxers@gmail.com

根据 Git 提交历史，`ocxers@gmail.com` 是本项目的核心和主要贡献者，但并非版本库的最初创建者。

- **首次提交**: 该用户的首次提交是在 **2022-08-02**，提交信息为 "initial project"。
- **提交内容**: 该首次提交包含了 `colleague-fe` 项目的完整初始结构，是一个基于 `React` 的前端应用脚手架。这表明 `ocxers@gmail.com` 是前端项目的奠基人。
- **贡献量**: 该用户总共有 **超过 4800 次** 的提交，是绝对的主力开发者，深度参与了项目的架构设计和功能迭代。
- **项目初创**: 版本库的最初几次提交由另一位用户 `pipipi-pikachu` 在 `ocxers@gmail.com` 首次提交之前完成。这可能意味着该 Git 仓库在初期被用于其它目的，或后来被重置和调整用于当前项目。

**结论**: `ocxers@gmail.com` (名/别名 Bruce Chi 或 ShengXing Chi) 虽然不是 Git 仓库的创建者，但他是当前 `colleague` 项目，特别是前端部分的创始人和最核心的开发者。

---

## 2. 项目模块详解

本 Monorepo 包含多个独立的子项目，各自承担不同职责。

### 2.1 `colleague-fe` (核心前端)

- **用途**: 项目的核心主前端，一个功能丰富的单页应用 (SPA)，提供了平台所有面向用户的主要界面和交互。
- **主要技术栈**:
    - **框架**: React 18
    - **构建工具**: Vite
    - **UI 库**:
        - Material-UI (MUI)
        - Radix UI (用于无头组件)
        - Shadcn/ui (由 `tailwind-merge`, `clsx`, `class-variance-authority` 等推断)
    - **样式**: Tailwind CSS, Emotion (`@emotion/react`)
    - **状态管理**: Redux Toolkit, Zustand
    - **路由**: React Router
    - **数据请求**: Apollo Client (GraphQL), Axios (REST)
    - **富文本编辑**: Plate.js (`@udecode/plate-*`), Monaco Editor
    - **图表**: ECharts, Vega-Embed
    - **视频/动画**: Remotion, GSAP, Three.js
- **核心依赖**: `react`, `react-dom`, `@apollo/client`, `axios`, `vite`, `tailwindcss`, `@mui/material`, `@reduxjs/toolkit`, `zustand`
- **开发依赖**: `typescript`, `eslint`, `prettier`, `vitest`, `playwright`
- **主要脚本**:
    - `start`: 启动开发服务器。
    - `build`: 构建生产环境代码。
    - `test`: 运行单元测试和组件测试。
    - `prettier`: 格式化代码。

### 2.2 `colleague-be` (核心后端)

- **用途**: 项目的核心主后端，负责处理业务逻辑、数据存储、API 接口、用户认证和实时通信。
- **主要技术栈**:
    - **框架**: Express.js
    - **语言**: TypeScript (使用 `tsx` 进行实时编译和运行)
    - **API**: GraphQL (使用 `apollo-server`), RESTful
    - **数据库/数据存储**:
        - Elasticsearch (用于搜索和分析)
        - Redis (用于缓存和消息队列)
        - SQL (从 `pg` 依赖推断，可能是 PostgreSQL)
    - **实时通信**: Socket.IO, `graphql-ws` (WebSocket)
    - **任务队列**: BullMQ
    - **AI/ML 集成**:
        - OpenAI (`openai`)
        - Anthropic (`@anthropic-ai/sdk`)
        - Google GenAI (`@google/genai`)
        - AWS Bedrock (`@aws-sdk/client-bedrock`)
- **核心依赖**: `express`, `@apollo/server`, `graphql`, `bullmq`, `redis`, `@elastic/elasticsearch`, `socket.io`, `typescript`
- **开发依赖**: `tsx`, `nodemon`, `eslint`, `prettier`, `concurrently`
- **主要脚本**:
    - `dev`: 启动开发模式的后端服务 (使用 `tsx watch` 和 `concurrently`)。
    - `build`: 编译 TypeScript 代码。
    - `start`: 启动生产模式服务。
    - `lint`: 进行代码风格检查。
    - 各种数据迁移和处理脚本 (`migrate:*`, `import:*`)。

### 2.3 `colleague-agent`

- **用途**: 一个独立的代理服务，可能用于执行后台任务、与第三方 AI 服务（如 Claude Agent）交互或运行 Puppeteer 进行浏览器自动化。
- **主要技术栈**:
    - **语言**: TypeScript
    - **核心运行时**: Node.js (`ts-node`)
    - **AI/SDK**: `@anthropic-ai/claude-agent-sdk`
    - **任务队列**: BullMQ (与 `colleague-be` 共享任务)
    - **浏览器自动化**: Puppeteer
    - **数据存储**: Elasticsearch, Redis
- **核心依赖**: `@anthropic-ai/claude-agent-sdk`, `bullmq`, `puppeteer`, `redis`, `@elastic/elasticsearch`
- **开发依赖**: `nodemon`, `ts-node`, `typescript`, `eslint`
- **主要脚本**:
    - `dev`: 启动开发模式的代理服务。
    - `build`: 编译 TypeScript。
    - `start`: 运行编译后的代码。

### 2.4 `colleague-chat-extension` (浏览器插件)

- **用途**: 一个浏览器扩展（Chrome Extension），为用户提供在浏览器中直接与 Colleague AI 交互的能力。
- **主要技术栈**:
    - **框架**: Preact (通过 `react` 和 `react-dom` 的 npm alias `preact/compat` 实现)
    - **UI 库**: Material-UI (MUI)
    - **构建工具**: esbuild (通过自定义的 `build.mjs` 脚本)
    - **状态管理**: Redux Toolkit
    - **样式**: `github-markdown-css`, Tailwind CSS, Emotion
- **核心依赖**: `preact`, `@reduxjs/toolkit`, `@mui/material`, `webextension-polyfill`
- **开发依赖**: `esbuild`, `typescript`, `eslint`, `chokidar-cli` (用于文件监听)
- **主要脚本**:
    - `build`: 构建生产版本的插件。
    - `build:dev`: 构建开发版本的插件。
    - `watch`: 监听文件变化并自动重建开发版本。

### 2.5 `colleague-connect`

- **用途**: 一个专门用于处理与外部教育系统集成的服务，特别是通过 OneRoster API 标准。
- **主要技术栈**:
    - **框架**: Express.js
    - **语言**: TypeScript
    - **任务调度**: `node-cron`
    - **任务队列**: BullMQ
    - **数据存储**: Elasticsearch
- **核心依赖**: `express`, `axios`, `bullmq`, `node-cron`, `@elastic/elasticsearch`
- **开发依赖**: `ts-node`, `typescript`
- **主要脚本**:
    - `start`: 启动同步工作进程。
    - `schedule`: 启动每日调度任务。
    - `dev`: 在开发模式下运行同步工作进程。

### 2.6 `colleague-processes`

- **用途**: 一个轻量级的 Node.js 应用，用于执行定期的后台脚本或进程（"cron jobs"）。
- **主要技术栈**:
    - **语言**: TypeScript (ESM `type: "module"`)
    - **任务调度**: `node-cron`
    - **AI 集成**: OpenAI, Anthropic
    - **数据存储**: Elasticsearch
- **核心依赖**: `node-cron`, `openai`, `@anthropic-ai/sdk`, `@elastic/elasticsearch`
- **开发依赖**: `typescript`, `eslint`, `prettier`
- **主要脚本**:
    - `start`: 编译并以 Source Maps 支持模式运行主脚本。
    - `script`: 立即执行一次脚本任务。

### 2.7 根目录 (`colleague-core`)

- **用途**: 作为 Monorepo 的根目录，主要用于协调各个子项目的安装、开发和构建流程。
- **主要技术栈**:
    - **包管理器**: Yarn Workspaces (从 `yarn.lock` 和 `.yarnrc.yml` 文件推断)
    - **脚本协调**: `concurrently`
- **核心依赖**: `concurrently`
- **主要脚本**:
    - `dev`: 并发启动 `colleague-be`, `colleague-fe` 的开发服务器。
    - `install:all`: 在所有子项目中执行 `install` 命令。
    - `build:all`: 构建所有子项目。
