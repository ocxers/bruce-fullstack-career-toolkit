# Vue 3

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://vuejs.org |
| 官方文档 | https://vuejs.org/guide/introduction |
| GitHub | https://github.com/vuejs/core |
| 项目中的版本 | ^3.4.34 (vue), ^2.1.7 (pinia), ^4.4.5 (vue-router) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Vue 3 是渐进式 JavaScript 框架，在本项目中用于构建嵌入式幻灯片编辑器 (colleague-pptist)。核心特点：
- **Composition API**：组合式 API 支持更灵活的逻辑复用，替代 Options API 的 mixin 模式
- **响应式系统**：基于 Proxy 的细粒度响应式追踪，性能优于 Vue 2 的 Object.defineProperty
- **SFC 编译优化**：`.vue` 单文件组件经编译器优化后，运行时开销极小

## 为什么选它？

幻灯片编辑器 (colleague-pptist) 选择 Vue 而非 React 的原因：

1. **上游项目**：pptist 基于开源项目 [PPTist](https://github.com/pptist/pptist) 二次开发，原项目使用 Vue 3
2. **独立运行需求**：幻灯片编辑器作为微前端子应用通过 Qiankun 嵌入，技术栈独立不影响主应用
3. **模板语法优势**：幻灯片编辑器涉及大量模板/布局相关的 DOM 操作，Vue 的模板语法更直观

| 场景 | React (主应用) | Vue 3 (pptist) |
|------|---------------|----------------|
| 页面数量 | 40+ 功能模块 | 4 个视图 (Editor/Mobile/Screen/components) |
| 状态管理 | Redux Toolkit (36 slices) | Pinia (6 stores) |
| 路由 | React Router 6 | Vue Router 4 |
| CSS 方案 | Tailwind + Emotion | SCSS + CSS Variables |
| 集成方式 | 主应用 | Qiankun 微前端子应用 |

## 在项目中怎么用的？

### 使用场景 1：幻灯片编辑器主视图

```vue
<!-- views/Editor/index.vue -->
<template>
  <div class="slides-editor" :class="{
    'readonly': slidesStore.loading,
    'readonly-canvas': slidesStore.isReadonly
  }">
    <EditorHeader class="layout-header hide-readonly hide-v2" />
    <div class="layout-content">
      <Thumbnails v-if="mainStore.thumbnailsVisible" class="layout-content-left" />
      <div class="layout-content-center" id="colleague-slides-container">
        <CanvasTool class="center-top hide-readonly" />
        <Canvas class="center-body" />
        <Remark class="center-bottom hide-readonly" v-model:height="remarkHeight" />
        <TemplateTool class="template-tool hide-readonly hide-v2" />
      </div>
      <Toolbar class="layout-content-right hide-readonly hide-v2" />
    </div>
  </div>
</template>

<script lang="ts" setup>
import { ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useMainStore, useSlidesStore } from '@/store'
import useGlobalHotkey from '@/hooks/useGlobalHotkey'
import usePasteEvent from '@/hooks/usePasteEvent'

const mainStore = useMainStore()
const { dialogForExport, showSelectPanel } = storeToRefs(mainStore)
const slidesStore = useSlidesStore()
const remarkHeight = ref(40)

useGlobalHotkey()
usePasteEvent()
</script>
```

编辑器由 7 个核心区域组成：EditorHeader（头部工具栏）、Thumbnails（缩略图面板）、CanvasTool（画布工具）、Canvas（主画布）、Remark（备注区）、TemplateTool（模板工具）、Toolbar（右侧属性面板）。

### 使用场景 2：Pinia 状态管理

6 个 Pinia store 管理幻灯片编辑器的完整状态：

```
src/store/
├── index.ts      # Store 入口与导出
├── main.ts       # 主状态：选中元素、画布缩放、面板可见性、格式刷
├── slides.ts     # 幻灯片数据：页面列表、主题、动画、元素操作
├── snapshot.ts   # 历史快照：撤销/重做
├── keyboard.ts   # 快捷键状态
└── screen.ts     # 放映模式状态
```

```typescript
// store/main.ts — Pinia Store 示例
export const useMainStore = defineStore('main', {
  state: (): MainState => ({
    activeElementIdList: [],    // 选中元素 ID 列表
    canvasPercentage: 90,       // 画布可见区域百分比
    canvasScale: 1,             // 画布缩放比例
    thumbnailsFocus: false,     // 缩略图是否获得焦点
    editorAreaFocus: false,     // 编辑区是否获得焦点
    disableHotkeys: false,      // 是否禁用快捷键
    creatingElement: null,      // 正在创建的元素类型
    richTextAttrs: defaultRichTextAttrs, // 富文本属性
    toolbarVisible: true,       // 工具栏可见性
    // ... 更多状态
  })
})
```

### 使用场景 3：ProseMirror 富文本编辑

幻灯片内文本编辑使用 ProseMirror 引擎（不同于主应用的 Plate/Slate）：

```json
// package.json 中的 ProseMirror 依赖
"prosemirror-commands": "^1.6.0",
"prosemirror-dropcursor": "^1.8.1",
"prosemirror-gapcursor": "^1.3.2",
"prosemirror-history": "^1.3.2",
"prosemirror-inputrules": "^1.4.0",
"prosemirror-keymap": "^1.2.2",
"prosemirror-model": "^1.22.2",
"prosemirror-schema-basic": "^1.2.3",
"prosemirror-schema-list": "^1.4.1",
"prosemirror-state": "^1.4.3",
"prosemirror-view": "^1.33.9"
```

### 使用场景 4：Qiankun 微前端集成

通过 Qiankun 将 Vue 幻灯片编辑器嵌入 React 主应用：

```typescript
// vite.config.ts — 微前端配置
plugins: [
  vue(),
  qiankun('slides', {
    useDevMode: mode === 'development'
  })
]
```

```json
// package.json 中的微前端依赖
"qiankun": "^2.10.16",
"vite-plugin-qiankun": "^1.0.15"
```

### 使用场景 5：PPTXGenJS 导出

使用 PPTXGenJS 将幻灯片导出为 PowerPoint 格式：

```json
"pptxgenjs": "^3.12.0",    // PPTX 生成
"pptxtojson": "^1.0.3"     // PPTX 解析为 JSON
```

## 关键概念

1. **Composition API + `<script setup>`**：所有 Vue 组件使用 `<script lang="ts" setup>` 语法，自动暴露顶层绑定到模板
2. **Pinia vs Vuex**：项目选择 Pinia 而非 Vuex，因为 Pinia 支持 TypeScript 类型推断更好、API 更简洁
3. **storeToRefs**：从 Pinia store 解构响应式状态时使用 `storeToRefs()` 保持响应性
4. **微前端通信**：主应用 (React) 与子应用 (Vue) 通过 Qiankun 的 `props` 传递和 EventBus 通信
5. **SCSS 变量体系**：全局 SCSS 变量通过 Vite 的 `additionalData` 自动注入每个组件

## 踩坑与经验

1. **微前端路由冲突**：Vue Router 和 React Router 共存时，需确保 `base` 路径正确配置。开发环境 `base: '/'`，生产环境 `base: '/system/'`
2. **Qiankun 样式隔离**：子应用的全局 CSS 可能污染主应用，需通过 `experimentalStyleIsolation` 或 CSS Modules 隔离
3. **ProseMirror 学习曲线**：ProseMirror 的 Schema + Plugin 架构强大但陡峭，调试文档模型变更需要理解 Transaction 机制
4. **双构建工具版本**：主应用 Vite 7 和 pptist 的 Vite 5 使用不同版本，升级时需分别测试兼容性

## 延伸学习

- [Vue 3 Composition API 完全指南](https://vuejs.org/guide/extras/composition-api-faq)
- [Pinia 官方文档](https://pinia.vuejs.org)
- [Qiankun 微前端实践](https://qiankun.umijs.org/guide)
- [ProseMirror 入门指南](https://prosemirror.net/docs/guide/)
- [PPTist 开源项目](https://github.com/pptist/pptist)

## 关联技术
- [Vite](./vite.md) — 构建工具 (pptist 使用 Vite 5)
- [GraphQL](../backend/graphql.md) — Apollo Client 数据层 (@vue/apollo-composable)
