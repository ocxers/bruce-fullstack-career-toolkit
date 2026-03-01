# Vite

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [vite.dev](https://vite.dev) |
| 官方文档 | [vite.dev/guide](https://vite.dev/guide/) |
| GitHub | [vitejs/vite](https://github.com/vitejs/vite) |
| 项目中的版本 | ^7.1.12 |
| 所属层级 | DevOps / 构建工具 |
| 许可证 | MIT |

## 是什么？

Vite 是项目中替代 Create React App (CRA) 的下一代前端构建工具。开发阶段利用浏览器原生 ES Modules 按需加载源码，无需打包即可启动开发服务器；生产阶段基于 Rollup 执行高度优化的构建，输出适合部署的静态资源。在 KYC 合规平台这类包含大量表单、图表和复杂业务逻辑的项目中，Vite 显著缩短了开发反馈周期。

## 为什么选它？

- **启动速度提升 10 倍以上**：相比 webpack/CRA 需要打包全部模块才能启动，Vite 利用原生 ESM 按需加载，冷启动时间从分钟级降到秒级
- **原生 ESM + HMR**：模块热替换只更新变更的文件，不重新打包整个依赖图，保存即可看到界面变化
- **内置 TypeScript 支持**：无需额外配置 ts-loader 或 babel，esbuild 直接转译 TypeScript
- **丰富的插件生态**：兼容 Rollup 插件体系，社区插件覆盖 SVG 组件化、Bundle 分析等常见需求

### 与同类工具对比

| 特性 | Vite | webpack (CRA) | esbuild | Turbopack |
|------|------|---------------|---------|-----------|
| 开发启动速度 | 极快 (ESM) | 慢 (全量打包) | 极快 | 快 |
| HMR 速度 | 毫秒级 | 秒级 | 不支持 | 毫秒级 |
| 生产构建 | Rollup (成熟) | webpack (成熟) | 有限 | 实验性 |
| 插件生态 | 丰富 | 最丰富 | 有限 | 发展中 |
| 配置复杂度 | 低 | 高 | 低 | 低 |

## 在项目中怎么用的？

### 使用场景 1：多环境构建

KYC 平台需要对接不同环境的后端服务和合规接口，通过 Vite 的 mode 机制实现多环境构建：

```json
"scripts": {
  "dev": "vite",
  "dev:mock": "VITE_ENABLE_MOCK=true vite",
  "build": "tsc && vite build",
  "build:staging": "tsc && vite build --mode staging",
  "build:production": "tsc && vite build --mode production",
  "build:analyze": "ANALYZE=true vite build"
}
```

环境文件对应关系：
- `.env` -- 所有环境共享的变量
- `.env.staging` -- 预发布环境（对接测试合规接口）
- `.env.production` -- 生产环境（对接正式合规接口）

`dev:mock` 模式启用 Mock 数据，前端可独立于后端进行 KYC 表单和审核流程的开发调试。

### 使用场景 2：代码分割策略

KYC 平台依赖较多大型库（UI 组件库、图表库、状态管理等），通过 `manualChunks` 将其拆分为独立 chunk，利用浏览器缓存提升加载性能：

```typescript
// vite.config.ts - rollupOptions
rollupOptions: {
  output: {
    manualChunks: {
      'vendor-mui': ['@mui/*', '@kyc-ui/react'],
      'vendor-redux': ['@reduxjs/toolkit', 'react-redux'],
      'vendor-charts': ['echarts', 'echarts-for-react', 'd3'],
      'vendor': [/* 其他第三方依赖 */]
    }
  }
}
```

分割逻辑：将更新频率不同的依赖分开打包。UI 库和图表库变动较少，可长期缓存；业务代码频繁变动，独立打包后不影响 vendor chunk 的缓存命中率。

### 使用场景 3：插件体系

项目中使用的核心 Vite 插件：

| 插件 | 用途 |
|------|------|
| `@vitejs/plugin-react` | React 支持 + Fast Refresh 热更新 |
| `vite-plugin-svgr` | 将 SVG 文件作为 React 组件导入（`?react` 后缀） |
| `vite-tsconfig-paths` | 自动解析 `tsconfig.json` 中的路径别名 |
| `rollup-plugin-visualizer` | 生成 Bundle 体积分析报告 |
| `vite-plugin-static-copy` | 将国旗图标等静态资源复制到构建输出目录 |

### 使用场景 4：生产优化

```typescript
// vite.config.ts - 生产构建优化
build: {
  chunkSizeWarningLimit: 1000,  // chunk 体积警告阈值 1000 KB
  assetsInlineLimit: 1000,       // 小于 1 KB 的资源内联为 base64
  sourcemap: true,               // 生成 source map 用于线上调试
  manifest: true,                // 生成 manifest.json 供 ViteHelper 映射资源路径
},
esbuild: {
  drop: ['console', 'debugger']  // 生产环境移除 console 和 debugger
}
```

`manifest.json` 的生成尤为关键 -- KYC 平台通过后端 ViteHelper 读取 manifest 来注入正确的资源路径，确保带 hash 的文件名能被正确引用。

### 使用场景 5：开发服务器配置

```typescript
// vite.config.ts - 开发服务器
server: {
  base: '/reactapp/',            // 开发环境基础路径
  https: {
    cert: '~/.cert.pem',        // mkcert 生成的本地 HTTPS 证书
    key: '~/.key.pem'
  }
}

// 生产环境基础路径
base: '/public/build/reactapp/'
```

KYC 平台需要 HTTPS 环境来测试某些合规相关功能（如摄像头调用、安全 Cookie 等），通过 mkcert 在本地生成可信证书来实现。

## 关键概念

### 概念 1：ESM 原生开发

Vite 开发服务器将每个源文件作为独立的 ES Module 提供给浏览器。浏览器通过 `import` 语句按需请求模块，无需预先打包。这意味着无论项目有多少文件，启动时间几乎恒定 -- 对 KYC 平台这种模块数量庞大的项目尤为重要。

### 概念 2：Rollup 生产构建

生产环境使用 Rollup 进行完整打包，结合 `manualChunks` 配置实现最优的缓存策略。Rollup 的 Tree Shaking 能力确保未使用的代码不会进入最终产物，减小部署体积。

### 概念 3：环境变量机制

只有 `VITE_` 前缀的变量才会暴露到客户端代码中，通过 `import.meta.env.VITE_XXX` 访问。这是一个安全设计，防止服务端密钥等敏感信息意外泄露到浏览器端。

## 踩坑与经验

1. **CRA 迁移环境变量改造**：CRA 使用 `process.env.REACT_APP_*`，迁移到 Vite 后需全部替换为 `import.meta.env.VITE_*`。建议用全局搜索替换，注意同步修改 CI/CD 脚本中的变量名前缀
2. **SVG 导入语法变更**：CRA 中 `import { ReactComponent as Logo } from './logo.svg'` 在 Vite 中需改为 `import Logo from './logo.svg?react'`，依赖 `vite-plugin-svgr` 插件
3. **Base URL 双环境差异**：开发环境基础路径为 `/reactapp/`，生产环境为 `/public/build/reactapp/`，需在 `vite.config.ts` 中根据 mode 动态设置，否则资源路径会 404
4. **大型依赖预构建**：首次启动时 Vite 会用 esbuild 预构建 `node_modules` 中的依赖（将 CommonJS 转为 ESM）。依赖较多时首次启动可能较慢，后续会使用缓存

## 延伸学习

- [Vite 官方指南](https://vite.dev/guide/) -- 核心概念和配置参考
- [Vite 插件 API](https://vite.dev/guide/api-plugin.html) -- 自定义插件开发
- [从 CRA 迁移到 Vite](https://vite.dev/guide/migration) -- 官方迁移指引
- [Rollup 文档](https://rollupjs.org/) -- 深入理解生产构建机制

## 关联技术

- [TypeScript](typescript.md) -- Vite 内置 TypeScript 转译支持
- [ESLint + Prettier](eslint-prettier.md) -- 代码质量工具链，与 Vite 开发流程协同
- [React](../frontend/react.md) -- 通过 `@vitejs/plugin-react` 集成 Fast Refresh
