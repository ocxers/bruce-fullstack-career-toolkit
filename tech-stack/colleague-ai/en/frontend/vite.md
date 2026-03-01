# Vite

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://vite.dev |
| Documentation | https://vite.dev/guide/ |
| GitHub | https://github.com/vitejs/vite |
| Version in Project | ^7.3.1 (colleague-fe), ^5.3.5 (colleague-pptist) |
| Layer | Frontend |
| License | MIT |

## What Is It?

Vite is a next-generation frontend build tool created by Evan You, the author of Vue. Core features:
- **Native ESM Dev Server**: Leverages the browser's native ES Modules for blazing-fast cold starts without bundling
- **Rollup Production Builds**: Uses Rollup for highly optimized code splitting and tree-shaking in production
- **Rich Plugin Ecosystem**: Compatible with the Rollup plugin system while also offering Vite-specific plugin APIs

## Why Was It Chosen?

1. **Developer Experience**: Compared to Webpack, HMR speed dropped from seconds to milliseconds
2. **Framework Agnostic**: Supports both the React (colleague-fe) and Vue (colleague-pptist) sub-projects simultaneously
3. **Modern Standards**: Native support for TypeScript, JSX, CSS Modules, and PostCSS

| Feature | Vite 7 | Webpack 5 | Turbopack |
|------|--------|-----------|-----------|
| Cold Start Speed | Very Fast (ESM) | Slow (Bundling) | Fast (Rust) |
| HMR Speed | Milliseconds | Seconds | Milliseconds |
| Production Build | Rollup (Stable) | Mature | Experimental |
| Plugin Ecosystem | Rich | Richest | Limited |
| Configuration Complexity | Low | High | Low |
| Status in This Project | In Production | Migrated Away | Not Adopted |

## How Is It Used in the Project?

### Use Case 1: React Main Application Configuration (colleague-fe)

```typescript
// vite.config.mts — React Main Application
export default defineConfig({
  base: '/',
  plugins: [
    react(),                    // @vitejs/plugin-react — React Fast Refresh
    Markdown({ mode: [Mode.HTML, Mode.TOC, Mode.MARKDOWN] }), // Markdown import
    viteTsconfigPaths(),        // tsconfig paths alias resolution
    svgrPlugin(),               // Import SVG as React component
    handlebars({ partialDirectory: resolve(__dirname, 'src/partials') }),
    envCompatible({             // CRA compatibility: process.env.REACT_APP_* variables
      prefix: 'REACT_APP_',
      mountedPath: 'process.env',
      ignoreProcessEnv: true
    }),
    checker({                   // Real-time TypeScript + ESLint checking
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
        manualChunks(id) {      // Manual code splitting: large dependencies bundled separately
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

Key design decisions:
- **CRA Migration Compatibility**: Uses `vite-plugin-env-compatible` to preserve the `process.env.REACT_APP_*` environment variable pattern
- **Manual Chunk Splitting**: mammoth-plus (Word parsing), pdfjs-dist (PDF rendering), and js-screenshot are bundled separately to avoid oversized chunks
- **TypeScript + ESLint Overlay**: Real-time type error and code style checking during development

### Use Case 2: Vue Slide Editor Configuration (colleague-pptist)

```typescript
// vite.config.ts — Vue Slide Editor
export default defineConfig(({ mode }) => ({
  base: mode === 'development' ? '/' : '/system/',
  plugins: [
    vue(),
    qiankun('slides', {         // Qiankun micro-frontend plugin
      useDevMode: mode === 'development'
    })
  ],
  css: {
    preprocessorOptions: {
      scss: {                    // Global SCSS variable injection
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
        entryFileNames: 'static/js/[name].[hash].js',  // Micro-frontend asset paths
        chunkFileNames: 'static/js/[name].[hash].js'
      }
    }
  },
  server: { port: 5173, cors: true }  // CORS support for micro-frontend development
}))
```

Key design decisions:
- **Micro-frontend Build Output**: `base: '/system/'` + UMD format ensures the main app can correctly load sub-application assets
- **CORS Dev Server**: `cors: true` and `Access-Control-Allow-Origin: *` support cross-origin micro-frontend development
- **SCSS Global Injection**: Variables and mixins are automatically injected into every SCSS file via `additionalData`

## Key Concepts

1. **Two Parallel Configurations**: colleague-fe uses Vite 7 (.mts config), colleague-pptist uses Vite 5 (.ts config); the version difference stems from each project's dependency compatibility requirements
2. **Plugin System**: The React project uses 7 plugins (react, markdown, tsconfig-paths, svgr, handlebars, env-compatible, checker), while the Vue project uses 2 (vue, qiankun)
3. **Environment Variable Migration**: Smooth migration from CRA's `REACT_APP_*` prefix pattern without modifying business code
4. **ES2022 Build Target**: Leverages modern browser features (top-level await, class fields) to reduce polyfill size

## Pitfalls & Lessons Learned

1. **CRA Migration Path**: When migrating from Create React App to Vite, the biggest challenge was `process.env` variable replacement. `vite-plugin-env-compatible` solved this, but the `ignoreProcessEnv: true` setting requires attention
2. **pdfjs-dist Alias**: PDF.js module resolution requires an explicit alias `'pdfjs-dist': path.resolve('./node_modules/pdfjs-dist/build/pdf.min.mjs')`, otherwise the wrong entry file is loaded
3. **Build Memory**: Large project builds require setting `NODE_OPTIONS="--max-old-space-size=8192"` — the default heap memory is insufficient for TypeScript compilation of 40+ pages
4. **Micro-frontend optimizeDeps**: `optimizeDeps: { exclude: ['qiankun'] }` in the pptist config prevents Vite's pre-bundling of Qiankun, which would cause runtime errors

## Further Learning

- [Vite 7 Release Notes](https://vite.dev/blog/)
- [Migrating from CRA to Vite Guide](https://vite.dev/guide/migration)
- [Vite Plugin Development Guide](https://vite.dev/guide/api-plugin)
- [Rollup Code Splitting Strategies](https://rollupjs.org/configuration-options/#output-manualchunks)

## Related Technologies
- [React](./react.md) — Main application framework
- [Vue](./vue.md) — Slide editor framework
