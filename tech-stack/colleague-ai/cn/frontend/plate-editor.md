# Plate Editor

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://platejs.org |
| 官方文档 | https://platejs.org/docs/getting-started |
| GitHub | https://github.com/udecode/plate |
| 项目中的版本 | ^23.7.0 (所有 @udecode/plate-* 插件) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Plate 是构建在 Slate.js 之上的模块化富文本编辑器框架。核心特点：
- **插件架构**：每个编辑器能力（加粗、表格、代码块等）对应一个独立插件，按需组合
- **基于 Slate**：底层使用 Slate (^0.94.1) 的不可变数据模型和操作原语，Plate 在其上提供 React 绑定、UI 组件和插件体系
- **可定制 UI**：每个元素和标记类型都可映射到自定义 React 组件

## 为什么选它？

教育平台的富文本编辑需求复杂：课程计划包含标题、列表、表格、代码块、数学公式、图片、视频、Excalidraw 白板等多种内容类型。

1. **模块化设计**：33+ 官方插件按需引入，不需要的功能零成本
2. **可扩展性**：项目自定义了 LaTeX、Excalidraw、Interactive Chart、InlineVideo 等 4 个自研插件
3. **DOCX 序列化**：内置 `plate-serializer-docx` 支持 Word 文档导入导出，教育场景刚需

| 特性 | Plate (Slate) | TipTap (ProseMirror) | ProseMirror | Quill |
|------|-------------|----------------------|-------------|-------|
| 底层引擎 | Slate | ProseMirror | ProseMirror | Delta |
| 插件数量 | 33+ 官方 | 50+ 官方 | 核心库 | 有限 |
| React 集成 | 原生 | 适配器 | 适配器 | 适配器 |
| 协同编辑 | Yjs 插件 | Yjs 插件 | Yjs | 有限 |
| 自定义程度 | 极高 | 高 | 极高 | 中等 |
| 学习曲线 | 陡峭 | 中等 | 最陡峭 | 较低 |
| DOCX 导入导出 | 内置 | 社区 | 社区 | 无 |
| 本项目场景 | 主应用编辑器 | 未使用 | pptist 文本编辑 | 未使用 |

## 在项目中怎么用的？

### 使用场景 1：33 个 Plate 插件的完整配置

项目在 `plate-plugins.ts` 中配置了 33 个插件，分为 5 大类：

```typescript
// editor/lib/plate/plate-plugins.ts
export const plugins = createPlugins([
  // === 节点类型 (14 个) ===
  createExcalidrawPlugin(),       // Excalidraw 白板 [自研]
  createInteractiveChartPlugin(), // 交互式图表 [自研]
  createLatexPlugin(),            // LaTeX 数学公式 [自研]
  createParagraphPlugin(),        // 段落
  createHeadingPlugin(),          // 标题 (H1-H6)
  createBlockquotePlugin(),       // 引用块
  createCodeBlockPlugin(),        // 代码块
  createHorizontalRulePlugin(),   // 分隔线
  createLinkPlugin(),             // 链接 [自研版本]
  createListPlugin(),             // 有序/无序列表 [自研版本]
  createImagePlugin(),            // 图片
  createMediaEmbedPlugin(),       // 媒体嵌入
  createCaptionPlugin(),          // 图片/视频标题
  createTablePlugin(),            // 表格
  createTodoListPlugin(),         // 待办列表
  createInlineVideoPlugin(),      // 行内视频 [自研]

  // === 标记类型 (11 个) ===
  createBoldPlugin(),             // 加粗
  createItalicPlugin(),           // 斜体
  createUnderlinePlugin(),        // 下划线
  createStrikethroughPlugin(),    // 删除线
  createCodePlugin(),             // 行内代码
  createSubscriptPlugin(),        // 下标
  createSuperscriptPlugin(),      // 上标
  createFontColorPlugin(),        // 字体颜色 [自研]
  createFontFamilyPlugin(),       // 字体族 [自研]
  createFontBackgroundColorPlugin(), // 背景色 [自研]
  createFontSizePlugin(),         // 字体大小 [自研]
  createHighlightPlugin(),        // 高亮
  createKbdPlugin(),              // 键盘按键

  // === 块样式 (3 个) ===
  createAlignPlugin(),            // 对齐
  createIndentPlugin(),           // 缩进 [自研版本]
  createLineHeightPlugin(),       // 行高

  // === 功能性 (11 个) ===
  createAutoformatPlugin(),       // 自动格式化 (Markdown 快捷键)
  createBlockSelectionPlugin(),   // 块选择
  createComboboxPlugin(),         // 组合框 (@ 提及等)
  createDndPlugin(),              // 拖拽排序
  createEmojiPlugin(),            // 表情符号
  createExitBreakPlugin(),        // 退出中断
  createNodeIdPlugin(),           // 节点 ID
  createNormalizeTypesPlugin(),   // 类型规范化
  createResetNodePlugin(),        // 节点重置
  createSelectOnBackspacePlugin(),// 退格选中
  createSoftBreakPlugin(),        // 软换行
  createTabbablePlugin(),         // Tab 导航
  createTrailingBlockPlugin(),    // 尾部空段落

  // === 协作 & 序列化 (4 个) ===
  createCommentsPlugin(),         // 评论批注 [自研]
  createDeserializeDocxPlugin(),  // DOCX 反序列化
  createDeserializeMdPlugin(),    // Markdown 反序列化 [自研]
  createJuicePlugin(),            // CSS 内联 (用于序列化)
], { components: withDraggables(withPlaceholders({...})) })
```

### 使用场景 2：NewEditor 编辑器组件

```tsx
// newEditor/NewEditor.tsx — 编辑器主组件
export default function NewEditor({
  editorId, isReadonly, content, comments,
  height, tools, placeholder, onChange,
  showFloatingToolbar = true, showAiToolbar = true, ...
}: EditorProps) {
  const converted = useMemo(() => getConvertedJson(content), [content])

  return (
    <DndProvider backend={HTML5Backend}>
      <MathJaxContext config={mathJaxConfig}>
        <Plate plugins={plugins} value={converted} onChange={onChange}>
          <FixedToolbar>
            <FixedToolbarButtons tools={tools} />
          </FixedToolbar>
          {showFloatingToolbar && <FloatingToolbar><FloatingToolbarButtons /></FloatingToolbar>}
          {showAiToolbar && <AiToolbar><AiToolbarButtons /></AiToolbar>}
          <CursorOverlay />
          <CommentsPopover />
        </Plate>
      </MathJaxContext>
    </DndProvider>
  )
}
```

编辑器功能亮点：
- **AI 工具栏**：浮动的 AI 工具栏可对选中内容进行 AI 改写、翻译、扩展
- **MathJax 集成**：LaTeX 公式实时渲染 (better-react-mathjax)
- **评论批注**：支持教师对教案内容添加评论
- **拖拽排序**：通过 react-dnd 实现内容块拖拽重排

### 使用场景 3：自研插件体系

项目在 `editor/collegue/plugins/` 下自研了多个插件：

```
editor/collegue/plugins/
├── comments/           # 评论批注系统
├── createDeserializeMdPlugin  # Markdown 导入
├── excalidraw/         # Excalidraw 白板嵌入
├── font/               # 字体颜色/族/大小/背景
├── indent/             # 自定义缩进逻辑
├── interactiveChart/   # 交互式图表 (ECharts)
├── latex/              # LaTeX 公式
│   ├── createLatexPlugin.ts
│   ├── floatingLatexStore.ts    # 浮动编辑面板状态
│   └── element/latex-element.tsx
├── link/               # 自定义链接行为
├── list/               # 自定义列表行为
└── inlineVideo/        # 行内视频播放
```

## 关键概念

1. **Slate 数据模型**：编辑器内容是树形 JSON 结构，每个节点有 `type`（元素类型）和 `children`（子节点），叶子节点包含 `text` 和标记属性
2. **Plugin = 行为 + 渲染**：每个 `createXxxPlugin()` 定义了节点的序列化、反序列化、快捷键、规范化规则，并通过 `components` 映射 React 渲染组件
3. **createPlugins + withDraggables + withPlaceholders**：三层嵌套配置——插件逻辑、拖拽手柄、空状态占位符
4. **Autoformat**：输入 `# ` 自动转标题、`- ` 自动转列表等 Markdown 快捷键，通过 `autoformatPlugin` 配置规则
5. **DOCX 序列化**：`plate-serializer-docx` + `mammoth-plus` 实现 Word 文档的双向转换

## 踩坑与经验

1. **版本锁定 23.7.0**：Plate v24+ 的 API 发生重大变更（从 `createPlugins` 迁移到 `createPlateEditor`），项目锁定在 v23 以保持稳定
2. **DnD Scroller Bug**：`createDndPlugin({ options: { enableScroller: false } })` 禁用了滚动器，因为 Plate 的 [issue #2891](https://github.com/udecode/plate/issues/2891) 导致拖拽时页面抖动
3. **React 18 双渲染**：StrictMode 下 Plate 的 `NodeId` 可能重复生成，需要确保 `createNodeIdPlugin` 的 ID 生成是幂等的
4. **Slate + 中文输入**：Slate 在 IME 输入法场景下有已知的光标跳动问题，通过锁定 `slate-react` ^0.98.3 版本和自定义 composition 事件处理规避

## 延伸学习

- [Plate 官方文档](https://platejs.org)
- [Slate.js 概念模型](https://docs.slatejs.org/concepts/01-interfaces)
- [构建自定义 Plate 插件](https://platejs.org/docs/plugin)
- [Plate 组件库 (plate-ui)](https://platejs.org/docs/components)

## 关联技术
- [React](./react.md) — Plate 基于 React 构建
- [状态管理](./state-management.md) — 编辑器状态通过 Redux editorSlice 和 Plate 内部 store 管理
