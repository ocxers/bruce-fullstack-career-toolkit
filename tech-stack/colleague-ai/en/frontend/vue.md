# Vue 3

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://vuejs.org |
| Documentation | https://vuejs.org/guide/introduction |
| GitHub | https://github.com/vuejs/core |
| Version in Project | ^3.4.34 (vue), ^2.1.7 (pinia), ^4.4.5 (vue-router) |
| Layer | Frontend |
| License | MIT |

## What Is It?

Vue 3 is a progressive JavaScript framework, used in this project to build the embedded slide editor (colleague-pptist). Core features:
- **Composition API**: The Composition API enables more flexible logic reuse, replacing the mixin pattern of the Options API
- **Reactivity System**: Fine-grained reactivity tracking based on Proxy, outperforming Vue 2's Object.defineProperty
- **SFC Compilation Optimization**: `.vue` Single-File Components are optimized by the compiler for minimal runtime overhead

## Why Was It Chosen?

Reasons the slide editor (colleague-pptist) chose Vue over React:

1. **Upstream Project**: pptist is a secondary development based on the open-source project [PPTist](https://github.com/pptist/pptist), which uses Vue 3
2. **Independent Runtime Requirements**: The slide editor is embedded as a micro-frontend sub-application via Qiankun, so its independent tech stack does not affect the main application
3. **Template Syntax Advantage**: The slide editor involves extensive template/layout-related DOM operations, where Vue's template syntax is more intuitive

| Aspect | React (Main App) | Vue 3 (pptist) |
|------|---------------|----------------|
| Page Count | 40+ feature modules | 4 views (Editor/Mobile/Screen/components) |
| State Management | Redux Toolkit (36 slices) | Pinia (6 stores) |
| Routing | React Router 6 | Vue Router 4 |
| CSS Approach | Tailwind + Emotion | SCSS + CSS Variables |
| Integration Method | Main Application | Qiankun micro-frontend sub-application |

## How Is It Used in the Project?

### Use Case 1: Slide Editor Main View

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

The editor consists of 7 core regions: EditorHeader (top toolbar), Thumbnails (thumbnail panel), CanvasTool (canvas tools), Canvas (main canvas), Remark (notes area), TemplateTool (template tools), and Toolbar (right-side property panel).

### Use Case 2: Pinia State Management

6 Pinia stores manage the complete state of the slide editor:

```
src/store/
├── index.ts      # Store entry and exports
├── main.ts       # Main state: selected elements, canvas zoom, panel visibility, format painter
├── slides.ts     # Slide data: page list, theme, animations, element operations
├── snapshot.ts   # History snapshots: undo/redo
├── keyboard.ts   # Keyboard shortcut state
└── screen.ts     # Presentation mode state
```

```typescript
// store/main.ts — Pinia Store Example
export const useMainStore = defineStore('main', {
  state: (): MainState => ({
    activeElementIdList: [],    // Selected element ID list
    canvasPercentage: 90,       // Canvas visible area percentage
    canvasScale: 1,             // Canvas zoom ratio
    thumbnailsFocus: false,     // Whether thumbnails have focus
    editorAreaFocus: false,     // Whether the editor area has focus
    disableHotkeys: false,      // Whether hotkeys are disabled
    creatingElement: null,      // Element type currently being created
    richTextAttrs: defaultRichTextAttrs, // Rich text attributes
    toolbarVisible: true,       // Toolbar visibility
    // ... more state
  })
})
```

### Use Case 3: ProseMirror Rich Text Editing

In-slide text editing uses the ProseMirror engine (different from the main app's Plate/Slate):

```json
// ProseMirror dependencies in package.json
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

### Use Case 4: Qiankun Micro-frontend Integration

The Vue slide editor is embedded into the React main application via Qiankun:

```typescript
// vite.config.ts — Micro-frontend configuration
plugins: [
  vue(),
  qiankun('slides', {
    useDevMode: mode === 'development'
  })
]
```

```json
// Micro-frontend dependencies in package.json
"qiankun": "^2.10.16",
"vite-plugin-qiankun": "^1.0.15"
```

### Use Case 5: PPTXGenJS Export

PPTXGenJS is used to export slides to PowerPoint format:

```json
"pptxgenjs": "^3.12.0",    // PPTX generation
"pptxtojson": "^1.0.3"     // PPTX parsing to JSON
```

## Key Concepts

1. **Composition API + `<script setup>`**: All Vue components use the `<script lang="ts" setup>` syntax, which automatically exposes top-level bindings to the template
2. **Pinia vs Vuex**: The project chose Pinia over Vuex because Pinia offers better TypeScript type inference and a more concise API
3. **storeToRefs**: `storeToRefs()` is used when destructuring reactive state from a Pinia store to preserve reactivity
4. **Micro-frontend Communication**: The main application (React) and sub-application (Vue) communicate via Qiankun's `props` passing and EventBus
5. **SCSS Variable System**: Global SCSS variables are automatically injected into every component via Vite's `additionalData`

## Pitfalls & Lessons Learned

1. **Micro-frontend Routing Conflicts**: When Vue Router and React Router coexist, the `base` path must be configured correctly. Development uses `base: '/'`, production uses `base: '/system/'`
2. **Qiankun Style Isolation**: The sub-application's global CSS can pollute the main application; isolation must be achieved via `experimentalStyleIsolation` or CSS Modules
3. **ProseMirror Learning Curve**: ProseMirror's Schema + Plugin architecture is powerful but steep; debugging document model changes requires understanding the Transaction mechanism
4. **Dual Build Tool Versions**: The main app uses Vite 7 and pptist uses Vite 5 with different versions; compatibility must be tested separately during upgrades

## Further Learning

- [Vue 3 Composition API Complete Guide](https://vuejs.org/guide/extras/composition-api-faq)
- [Pinia Official Documentation](https://pinia.vuejs.org)
- [Qiankun Micro-frontend Practices](https://qiankun.umijs.org/guide)
- [ProseMirror Getting Started Guide](https://prosemirror.net/docs/guide/)
- [PPTist Open Source Project](https://github.com/pptist/pptist)

## Related Technologies
- [Vite](./vite.md) — Build tool (pptist uses Vite 5)
- [GraphQL](../backend/graphql.md) — Apollo Client data layer (@vue/apollo-composable)
