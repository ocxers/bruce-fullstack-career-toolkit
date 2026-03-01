# Plate Editor

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://platejs.org |
| Documentation | https://platejs.org/docs/getting-started |
| GitHub | https://github.com/udecode/plate |
| Version in Project | ^23.7.0 (all @udecode/plate-* plugins) |
| Layer | Frontend |
| License | MIT |

## What Is It?

Plate is a modular rich text editor framework built on top of Slate.js. Core features:
- **Plugin Architecture**: Each editor capability (bold, table, code block, etc.) corresponds to an independent plugin, composed on demand
- **Built on Slate**: Uses Slate (^0.94.1)'s immutable data model and operational primitives at the base layer, with Plate providing React bindings, UI components, and a plugin system on top
- **Customizable UI**: Every element and mark type can be mapped to custom React components

## Why Was It Chosen?

The education platform has complex rich text editing needs: lesson plans include headings, lists, tables, code blocks, math formulas, images, videos, Excalidraw whiteboards, and many other content types.

1. **Modular Design**: 33+ official plugins included on demand — zero cost for unused features
2. **Extensibility**: The project developed 4 custom plugins: LaTeX, Excalidraw, Interactive Chart, and InlineVideo
3. **DOCX Serialization**: Built-in `plate-serializer-docx` supports Word document import/export, an essential feature for education scenarios

| Feature | Plate (Slate) | TipTap (ProseMirror) | ProseMirror | Quill |
|------|-------------|----------------------|-------------|-------|
| Underlying Engine | Slate | ProseMirror | ProseMirror | Delta |
| Plugin Count | 33+ Official | 50+ Official | Core Library | Limited |
| React Integration | Native | Adapter | Adapter | Adapter |
| Collaborative Editing | Yjs Plugin | Yjs Plugin | Yjs | Limited |
| Customization Level | Very High | High | Very High | Moderate |
| Learning Curve | Steep | Moderate | Steepest | Lower |
| DOCX Import/Export | Built-in | Community | Community | None |
| Usage in This Project | Main App Editor | Not Used | pptist Text Editing | Not Used |

## How Is It Used in the Project?

### Use Case 1: Full Configuration of 33 Plate Plugins

The project configures 33 plugins in `plate-plugins.ts`, divided into 5 categories:

```typescript
// editor/lib/plate/plate-plugins.ts
export const plugins = createPlugins([
  // === Node Types (14) ===
  createExcalidrawPlugin(),       // Excalidraw whiteboard [Custom]
  createInteractiveChartPlugin(), // Interactive chart [Custom]
  createLatexPlugin(),            // LaTeX math formulas [Custom]
  createParagraphPlugin(),        // Paragraph
  createHeadingPlugin(),          // Headings (H1-H6)
  createBlockquotePlugin(),       // Blockquote
  createCodeBlockPlugin(),        // Code block
  createHorizontalRulePlugin(),   // Horizontal rule
  createLinkPlugin(),             // Link [Custom version]
  createListPlugin(),             // Ordered/unordered list [Custom version]
  createImagePlugin(),            // Image
  createMediaEmbedPlugin(),       // Media embed
  createCaptionPlugin(),          // Image/video caption
  createTablePlugin(),            // Table
  createTodoListPlugin(),         // To-do list
  createInlineVideoPlugin(),      // Inline video [Custom]

  // === Mark Types (11) ===
  createBoldPlugin(),             // Bold
  createItalicPlugin(),           // Italic
  createUnderlinePlugin(),        // Underline
  createStrikethroughPlugin(),    // Strikethrough
  createCodePlugin(),             // Inline code
  createSubscriptPlugin(),        // Subscript
  createSuperscriptPlugin(),      // Superscript
  createFontColorPlugin(),        // Font color [Custom]
  createFontFamilyPlugin(),       // Font family [Custom]
  createFontBackgroundColorPlugin(), // Background color [Custom]
  createFontSizePlugin(),         // Font size [Custom]
  createHighlightPlugin(),        // Highlight
  createKbdPlugin(),              // Keyboard key

  // === Block Styles (3) ===
  createAlignPlugin(),            // Alignment
  createIndentPlugin(),           // Indent [Custom version]
  createLineHeightPlugin(),       // Line height

  // === Functional (11) ===
  createAutoformatPlugin(),       // Auto-formatting (Markdown shortcuts)
  createBlockSelectionPlugin(),   // Block selection
  createComboboxPlugin(),         // Combobox (@ mentions, etc.)
  createDndPlugin(),              // Drag-and-drop sorting
  createEmojiPlugin(),            // Emoji
  createExitBreakPlugin(),        // Exit break
  createNodeIdPlugin(),           // Node ID
  createNormalizeTypesPlugin(),   // Type normalization
  createResetNodePlugin(),        // Node reset
  createSelectOnBackspacePlugin(),// Select on backspace
  createSoftBreakPlugin(),        // Soft break
  createTabbablePlugin(),         // Tab navigation
  createTrailingBlockPlugin(),    // Trailing empty paragraph

  // === Collaboration & Serialization (4) ===
  createCommentsPlugin(),         // Comment annotations [Custom]
  createDeserializeDocxPlugin(),  // DOCX deserialization
  createDeserializeMdPlugin(),    // Markdown deserialization [Custom]
  createJuicePlugin(),            // CSS inlining (for serialization)
], { components: withDraggables(withPlaceholders({...})) })
```

### Use Case 2: NewEditor Component

```tsx
// newEditor/NewEditor.tsx — Editor Main Component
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

Editor feature highlights:
- **AI Toolbar**: A floating AI toolbar that can perform AI rewriting, translation, and expansion on selected content
- **MathJax Integration**: Real-time LaTeX formula rendering (better-react-mathjax)
- **Comment Annotations**: Supports teachers adding comments to lesson plan content
- **Drag-and-Drop Sorting**: Content block drag-and-drop reordering via react-dnd

### Use Case 3: Custom Plugin System

The project developed multiple custom plugins under `editor/collegue/plugins/`:

```
editor/collegue/plugins/
├── comments/           # Comment annotation system
├── createDeserializeMdPlugin  # Markdown import
├── excalidraw/         # Excalidraw whiteboard embedding
├── font/               # Font color/family/size/background
├── indent/             # Custom indent logic
├── interactiveChart/   # Interactive chart (ECharts)
├── latex/              # LaTeX formulas
│   ├── createLatexPlugin.ts
│   ├── floatingLatexStore.ts    # Floating edit panel state
│   └── element/latex-element.tsx
├── link/               # Custom link behavior
├── list/               # Custom list behavior
└── inlineVideo/        # Inline video playback
```

## Key Concepts

1. **Slate Data Model**: Editor content is a tree-structured JSON, where each node has a `type` (element type) and `children` (child nodes), and leaf nodes contain `text` and mark attributes
2. **Plugin = Behavior + Rendering**: Each `createXxxPlugin()` defines a node's serialization, deserialization, keyboard shortcuts, and normalization rules, mapping React rendering components via `components`
3. **createPlugins + withDraggables + withPlaceholders**: Three-layer nested configuration — plugin logic, drag handles, and empty state placeholders
4. **Autoformat**: Typing `# ` auto-converts to heading, `- ` auto-converts to list, and other Markdown shortcuts configured via `autoformatPlugin` rules
5. **DOCX Serialization**: `plate-serializer-docx` + `mammoth-plus` enables bidirectional Word document conversion

## Pitfalls & Lessons Learned

1. **Version Pinned at 23.7.0**: Plate v24+ introduced breaking API changes (migration from `createPlugins` to `createPlateEditor`); the project is pinned at v23 for stability
2. **DnD Scroller Bug**: `createDndPlugin({ options: { enableScroller: false } })` disables the scroller because Plate's [issue #2891](https://github.com/udecode/plate/issues/2891) caused page jitter during drag operations
3. **React 18 Double Rendering**: Under StrictMode, Plate's `NodeId` may generate duplicates; the `createNodeIdPlugin` ID generation must be idempotent
4. **Slate + Chinese Input**: Slate has known cursor jumping issues with IME input methods, mitigated by pinning `slate-react` ^0.98.3 and custom composition event handling

## Further Learning

- [Plate Official Documentation](https://platejs.org)
- [Slate.js Conceptual Model](https://docs.slatejs.org/concepts/01-interfaces)
- [Building Custom Plate Plugins](https://platejs.org/docs/plugin)
- [Plate Component Library (plate-ui)](https://platejs.org/docs/components)

## Related Technologies
- [React](./react.md) — Plate is built on React
- [State Management](./state-management.md) — Editor state managed through Redux editorSlice and Plate's internal store
