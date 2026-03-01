# Monorepo 架构

## 概述

Colleague AI 采用 Yarn 4 Workspaces 管理的 Monorepo 架构，将 8 个功能模块（后端、前端、演示文稿编辑器、浏览器扩展、连接器、后台处理、AI Agent、原型）组织在一个代码仓库中。通过 `concurrently` 实现多服务并行启动，统一的依赖管理和构建编排确保了团队开发效率和代码一致性。

## 架构设计

```mermaid
graph TB
    Root["colleague-core<br/>(Yarn 4 Workspaces)"]

    Root --> BE["colleague-be<br/>Express + Apollo Server<br/>Node.js ≥22"]
    Root --> FE["colleague-fe<br/>React 前端<br/>教师/管理端"]
    Root --> PPTIST["colleague-pptist<br/>Vue.js 演示文稿编辑器"]
    Root --> EXT["colleague-chat-extension<br/>浏览器扩展"]
    Root --> CONNECT["colleague-connect<br/>集成连接器"]
    Root --> PROC["colleague-processes<br/>后台处理服务"]
    Root --> AGENT["colleague-agent<br/>AI Agent 服务"]
    Root --> PROTO["elc_prototype<br/>原型探索"]

    BE -->|GraphQL API| FE
    BE -->|GraphQL API| PPTIST
    BE -->|REST API| EXT
    BE -->|WebSocket| FE
    BE -->|WebSocket| PPTIST

    subgraph SharedInfra["共享基础设施"]
        Redis["Redis"]
        ES["Elasticsearch"]
        S3["AWS S3"]
    end

    BE --> SharedInfra
    PROC --> SharedInfra
```

## 技术组成

| 技术 | 角色 | 版本 |
|------|------|------|
| Yarn | 包管理器 + Workspaces | 4.9.4 / 4.12.0 |
| Node.js | 运行时环境 | ≥22.0.0 |
| concurrently | 多进程并行启动 | ^9.1.2 |
| TypeScript | 类型安全 | ^5.7.2 |
| tsx | TypeScript 直接执行 | ^4.19.4 |

## 实现细节

### 细节 1：Yarn 4 Workspaces 配置

根目录 `package.json` 定义了所有模块的脚本入口，但未使用 Yarn Workspaces 的 `workspaces` 字段自动链接。每个模块通过 `cd` 命令独立管理依赖。

```json
// package.json (根目录)
{
  "name": "colleague-core",
  "private": true,
  "scripts": {
    "dev": "concurrently -n \"BE,FE,PPTIST\" -c \"cyan,green,magenta\" \"yarn dev:be\" \"yarn dev:fe\" \"yarn dev:pptist\"",
    "dev:be": "cd colleague-be && yarn dev",
    "dev:fe": "cd colleague-fe && yarn start",
    "dev:pptist": "cd colleague-pptist && npm run dev",
    "install:all": "yarn install && yarn install:be && yarn install:fe && yarn install:pptist && yarn install:extension",
    "build:all": "yarn build:be && yarn build:fe && yarn build:pptist && yarn build:connect && yarn build:extension"
  },
  "packageManager": "yarn@4.9.4"
}
```

### 细节 2：Yarn 4 linker 配置

项目使用传统的 `node-modules` linker 而非 Yarn 4 默认的 PnP（Plug'n'Play），以确保与所有依赖包（特别是原生模块如 sharp）的兼容性。

```yaml
# .yarnrc.yml
nodeLinker: node-modules
```

### 细节 3：模块职责划分

```
colleague-core/
├── colleague-be/          # Express 5 + Apollo Server + Socket.IO
│   ├── src/
│   │   ├── app.ts         # 应用入口
│   │   ├── graphql/       # GraphQL schema + resolvers
│   │   ├── routes/        # REST API 路由
│   │   ├── models/        # Elasticsearch 数据模型
│   │   ├── socket/        # Socket.IO 实时通信
│   │   ├── workers/       # BullMQ 后台任务
│   │   └── services/      # 业务服务层
│   └── package.json       # Yarn 4.12.0
├── colleague-fe/          # React 前端（教师端/管理端）
├── colleague-pptist/      # Vue.js 演示文稿编辑器（PPTist 魔改）
├── colleague-chat-extension/ # Chrome/Edge/Firefox 浏览器扩展
├── colleague-connect/     # 第三方集成连接器
├── colleague-processes/   # 后台批处理服务
├── colleague-agent/       # AI Agent 独立服务
├── elc_prototype/         # 实验性原型
├── assets/                # 共享静态资源
├── docs/                  # 项目文档
└── tickets/               # 需求/工单文档
```

### 细节 4：并行开发启动

`concurrently` 为每个服务分配命名标签和颜色，方便在终端中区分不同服务的输出。

```json
{
  "dev": "concurrently -n \"BE,FE,PPTIST\" -c \"cyan,green,magenta\" \"yarn dev:be\" \"yarn dev:fe\" \"yarn dev:pptist\"",
  "dev:all": "concurrently -n \"BE,FE,PPTIST\" -c \"cyan,green,magenta\" \"yarn dev:be\" \"yarn dev:fe\" \"yarn dev:pptist\""
}
```

后端开发模式使用 `tsx watch` 实现热重载，同时 `npm-watch` 监听 GraphQL typeDefs 变化自动重新生成类型：

```json
{
  "dev": "PATH=$PATH:./node_modules/.bin concurrently -n server,typings \"yarn run dev:server\" \"yarn run npm-watch\"",
  "dev:server": "tsx watch src/app.ts"
}
```

## 关键概念

1. **独立依赖管理**：每个模块维护独立的 `package.json` 和 `node_modules`，避免依赖冲突。根目录只安装 `concurrently` 作为编排工具
2. **混合包管理器**：后端和前端使用 Yarn 4，而 `colleague-pptist` 和 `colleague-connect` 使用 npm，体现了渐进式迁移策略
3. **顺序构建编排**：`build:all` 使用 `&&` 串行执行，确保后端先构建完成（前端可能依赖后端生成的类型定义）
4. **Node.js 22+ 要求**：`engines` 字段要求 Node.js ≥22.0.0，利用其原生 ESM 支持和性能改进

## Monorepo 方案对比

| 特性 | Yarn Workspaces | Nx | Turborepo | Lerna |
|------|----------------|-----|-----------|-------|
| 依赖提升 | 支持 | 支持 | 支持 | 支持 |
| 增量构建 | 无 [推断] | 强 | 强 | 弱 |
| 任务编排 | 基础 | 高级 | 高级 | 基础 |
| 缓存 | 无 | 本地+远程 | 本地+远程 | 无 |
| 学习曲线 | 低 | 高 | 中 | 低 |
| 配置复杂度 | 极低 | 高 | 中 | 中 |
| **Colleague AI 选择** | **当前方案** | - | - | - |

**选型理由** [推断]：Colleague AI 选择 Yarn Workspaces 可能基于以下考虑：配置极简（仅需 `.yarnrc.yml` 一行），各模块技术栈差异大（React / Vue / Chrome Extension / Node.js）不太适合强约束的构建工具，且团队规模适中，不需要 Nx/Turborepo 的远程缓存等高级特性。

## 踩坑与经验

- **Sharp 原生模块问题**：`sharp` 包含 C++ 原生绑定，在不同架构间容易出问题。后端 `package.json` 专门包含 `postinstall` 脚本 `node scripts/fix-sharp-deps.js` 来修复依赖，并显式安装 `@img/sharp-libvips-darwin-arm64` 适配 Apple Silicon
- **PnP vs node-modules**：最终选择 `nodeLinker: node-modules` 放弃 PnP，因为多个原生依赖（sharp、bcryptjs）和一些老旧包不兼容 PnP 的虚拟文件系统
- **混合包管理器共存**：部分模块使用 npm 而非 Yarn，需要在 `install:all` 中分别处理，增加了脚本复杂度
- **GraphQL 类型生成**：后端使用 `graphql-codegen` 从 typeDefs 生成 TypeScript 类型，开发模式下通过 `npm-watch` 监听变化自动重新生成

## 延伸学习

- [Yarn 4 Workspaces 文档](https://yarnpkg.com/features/workspaces)
- [Monorepo 工具对比](https://monorepo.tools/)
- [Nx vs Turborepo 对比](https://nx.dev/concepts/turbo-and-nx)
- [concurrently 文档](https://github.com/open-cli-tools/concurrently)

## 关联技术

- [React 前端](../frontend/react.md) - colleague-fe 主前端模块
- [Vue.js 前端](../frontend/vue.md) - colleague-pptist 演示文稿模块
- [Express 后端](../backend/express.md) - colleague-be 核心后端模块
