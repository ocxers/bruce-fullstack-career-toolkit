# Vite

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://vite.dev |
| 官方文档 | https://vite.dev/guide/ |
| GitHub | https://github.com/vitejs/vite |
| 项目中的版本 | ^7.3.1 (colleague-fe), ^5.3.5 (colleague-pptist) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Vite 是由 Vue 作者尤雨溪创建的下一代前端构建工具。核心特点：
- **原生 ESM 开发服务器**：利用浏览器原生 ES Module 实现极速冷启动，无需打包
- **Rollup 生产构建**：生产环境使用 Rollup 进行高度优化的代码分割和 tree-shaking
- **丰富的插件生态**：兼容 Rollup 插件体系，同时拥有 Vite 专属插件 API

## 为什么选它？

1. **开发体验**：对比 Webpack，HMR 速度从秒级降至毫秒级
2. **框架无关**：同时支撑 React (colleague-fe) 和 Vue (colleague-pptist) 两个子项目
3. **现代标准**：原生支持 TypeScript、JSX、CSS Modules、PostCSS

| 特性 | Vite 7 | Webpack 5 | Turbopack |
|------|--------|-----------|-----------|
| 冷启动速度 | 极快 (ESM) | 慢 (打包) | 快 (Rust) |
| HMR 速度 | 毫秒级 | 秒级 | 毫秒级 |
| 生产构建 | Rollup (稳定) | 成熟 | 实验中 |
| 插件生态 | 丰富 | 最丰富 | 有限 |
| 配置复杂度 | 低 | 高 | 低 |
| 本项目状态 | 生产使用 | 已迁移 | 未采用 |

## 在项目中怎么用的？

### 使用场景 1：React 主应用配置 (colleague-fe)

```typescript
// vite.config.mts — React 主应用
export default defineConfig({
  base: '/',
  plugins: [
    react(),                    // @vitejs/plugin-react — React Fast Refresh
    Markdown({ mode: [Mode.HTML, Mode.TOC, Mode.MARKDOWN] }), // Markdown 导入
    viteTsconfigPaths(),        // tsconfig paths 别名解析
    svgrPlugin(),               // SVG 作为 React 组件导入
    handlebars({ partialDirectory: resolve(__dirname, 'src/partials') }),
    envCompatible({             // CRA 兼容：process.env.REACT_APP_* 变量
      prefix: 'REACT_APP_',
      mountedPath: 'process.env',
      ignoreProcessEnv: true
    }),
    checker({                   // 实时 TypeScript + ESLint 检查
      overlay: { initialIsOpen: false },
      typescript: true,
      eslint: { lintCommand: 'eslint "./src/**/*.{ts,tsx}"' }
    })
  ],
  build: {
    target: 'es2022',
    outDir: 'build',
    chunkSizeWarningLimit: 2000,
    rollupOptions: {
      output: {
        manualChunks(id) {      // 手动代码分割：大依赖独立打包
          if (id.includes('mammoth-plus')) return 'mammoth-plus'
          else if (id.includes('pdfjs')) return 'pdfjs-dist'
          else if (id.includes('js-screenshot')) return 'js-screenshot'
        }
      }
    }
  },
  server: { port: 3001 }
})
```

关键设计决策：
- **CRA 迁移兼容**：使用 `vite-plugin-env-compatible` 保留 `process.env.REACT_APP_*` 环境变量模式
- **手动 chunk 分割**：mammoth-plus (Word 解析)、pdfjs-dist (PDF 渲染)、js-screenshot 独立打包，避免单个 chunk 过大
- **TypeScript + ESLint Overlay**：开发时实时检查类型错误和代码规范

### 使用场景 2：Vue 幻灯片编辑器配置 (colleague-pptist)

```typescript
// vite.config.ts — Vue 幻灯片编辑器
export default defineConfig(({ mode }) => ({
  base: mode === 'development' ? '/' : '/system/',
  plugins: [
    vue(),
    qiankun('slides', {         // Qiankun 微前端插件
      useDevMode: mode === 'development'
    })
  ],
  css: {
    preprocessorOptions: {
      scss: {                    // 全局 SCSS 变量注入
        additionalData: `
          @use '@/assets/styles/variable.scss' as *;
          @use '@/assets/styles/mixin.scss' as *;
        `
      }
    }
  },
  build: {
    rollupOptions: {
      output: {
        dir: 'dist',
        entryFileNames: 'static/js/[name].[hash].js',  // 微前端资源路径
        chunkFileNames: 'static/js/[name].[hash].js'
      }
    }
  },
  server: { port: 5173, cors: true }  // 跨域支持微前端开发
}))
```

关键设计决策：
- **微前端构建输出**：`base: '/system/'` + UMD 格式确保主应用可正确加载子应用资源
- **CORS 开发服务器**：`cors: true` 和 `Access-Control-Allow-Origin: *` 支持跨域微前端开发
- **SCSS 全局注入**：通过 `additionalData` 在每个 SCSS 文件自动注入变量和 mixin

## 关键概念

1. **两套配置并行**：colleague-fe 使用 Vite 7 (.mts 配置)，colleague-pptist 使用 Vite 5 (.ts 配置)，版本差异源于各自依赖的兼容性需求
2. **插件体系**：React 项目使用 7 个插件（react、markdown、tsconfig-paths、svgr、handlebars、env-compatible、checker），Vue 项目使用 2 个（vue、qiankun）
3. **环境变量迁移**：从 CRA 的 `REACT_APP_*` 前缀模式平滑迁移，无需修改业务代码
4. **ES2022 构建目标**：利用现代浏览器特性（top-level await、class fields），减少 polyfill 体积

## 踩坑与经验

1. **CRA 迁移路径**：从 Create React App 迁移到 Vite 时，最大挑战是 `process.env` 变量替换。`vite-plugin-env-compatible` 解决了这一问题，但需注意 `ignoreProcessEnv: true` 的设置
2. **pdfjs-dist 别名**：PDF.js 的模块解析需要显式别名 `'pdfjs-dist': path.resolve('./node_modules/pdfjs-dist/build/pdf.min.mjs')`，否则会加载错误的入口文件
3. **构建内存**：大型项目构建时需设置 `NODE_OPTIONS="--max-old-space-size=8192"`，默认堆内存不足以处理 40+ 页面的 TypeScript 编译
4. **微前端 optimizeDeps**：pptist 配置中 `optimizeDeps: { exclude: ['qiankun'] }` 防止 Vite 预构建 Qiankun 导致运行时错误

## 延伸学习

- [Vite 7 发布说明](https://vite.dev/blog/)
- [从 CRA 迁移到 Vite 指南](https://vite.dev/guide/migration)
- [Vite 插件开发指南](https://vite.dev/guide/api-plugin)
- [Rollup 代码分割策略](https://rollupjs.org/configuration-options/#output-manualchunks)

## 关联技术
- [React](./react.md) — 主应用框架
- [Vue](./vue.md) — 幻灯片编辑器框架
