# Tailwind CSS

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [tailwindcss.com](https://tailwindcss.com) |
| 官方文档 | [tailwindcss.com/docs](https://tailwindcss.com/docs) |
| GitHub | [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss) |
| 项目中的版本 | ^3.3.3 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Tailwind CSS 是一个实用优先（utility-first）的 CSS 框架，通过预定义的原子化类名直接在 HTML/JSX 中完成样式编写。在本项目中，Tailwind CSS 作为 MUI Emotion 样式系统的**补充方案**，主要负责布局和间距等快速样式需求。

## 为什么选它？

- **快速布局编写**：`flex`、`grid`、`gap-4`、`p-6` 等类名无需编写自定义 CSS 即可完成常见布局，开发效率高于手写样式
- **与 MUI 互补**：MUI 的 `sx` prop 和 `styled()` 擅长复杂组件样式，Tailwind 擅长简单布局和间距调整，两者各司其职
- **响应式设计**：`sm:`、`md:`、`lg:` 前缀提供了简洁的断点控制语法，无需编写 media query
- **零运行时开销**：构建阶段通过 PurgeCSS 移除未使用的类名，最终产物仅包含实际引用的样式

### 与同类方案对比

| 维度 | Tailwind CSS | 纯 Emotion/MUI sx | SCSS Modules |
|------|-------------|-------------------|--------------|
| 编写位置 | className 属性 | sx prop / styled() | 独立 .scss 文件 |
| 学习曲线 | 需记忆类名 | 类似 CSS 语法 | 标准 CSS 扩展 |
| 布局效率 | 极高 | 中等 | 中等 |
| 组件样式能力 | 弱（需组合大量类名） | 强（主题感知） | 中等 |
| 运行时开销 | 零 | CSS-in-JS 运行时 | 零 |

> 项目中的混合策略：**MUI sx/styled** 处理组件级样式（颜色、变体、主题关联），**Tailwind** 处理布局级样式（flex、spacing、responsive），**SCSS** 处理少量组件作用域样式。

## 在项目中怎么用的？

### 使用场景 1：布局和间距

Tailwind 在页面和容器组件中用于快速实现 flexbox/grid 布局：

```tsx
// 常见的页面布局模式
<div className="flex items-center justify-between gap-4 p-6">
  <h2 className="text-lg font-semibold">Case Details</h2>
  <div className="flex gap-2">
    <Button variant="outlined">Cancel</Button>
    <Button variant="contained">Submit</Button>
  </div>
</div>
```

注意上面的 `<Button>` 仍使用 MUI 组件及其 variant 系统处理样式，Tailwind 仅负责外层容器的排列和间距。

### 使用场景 2：响应式断点

利用 Tailwind 的响应式前缀快速实现不同屏幕尺寸下的布局调整：

```tsx
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
  {cases.map(caseItem => (
    <CaseCard key={caseItem.id} data={caseItem} />
  ))}
</div>
```

### 使用场景 3：与 SCSS 并存

项目同时安装了 `sass ^1.69.0`，部分组件使用 `.module.scss` 文件编写作用域样式。三种样式方案的分工如下：

```
样式方案选择:

  MUI sx / styled()
    └─ 组件变体、主题色、动态样式、MUI 组件覆盖

  Tailwind CSS
    └─ 容器布局（flex/grid）、间距（p/m/gap）、响应式断点

  SCSS Modules
    └─ 复杂的组件专属样式、动画、伪元素
```

## 关键概念

### 概念 1：实用优先（Utility-First）

不同于传统 CSS 的语义化类名（如 `.card-header`），Tailwind 采用功能描述类名（如 `flex items-center p-4`）。每个类名只做一件事，通过组合多个类名构建完整样式。这种方式在布局场景中减少了样式文件的创建和维护成本。

### 概念 2：PurgeCSS 构建优化

Tailwind 在构建时扫描所有模板文件（`content` 配置项），仅保留被引用的类名。最终 CSS 产物通常只有几 KB，远小于完整的 Tailwind CSS 体积。`tailwind.config.js` 中的 `content` 配置需要覆盖所有使用 Tailwind 类名的文件路径：

```javascript
// tailwind.config.js
module.exports = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  // ...
}
```

### 概念 3：样式优先级管理

当 Tailwind 与 MUI Emotion 共存时，需要注意 CSS 优先级冲突。Emotion 的样式通过 `<style>` 标签注入到 `<head>` 中，而 Tailwind 通过全局 CSS 文件加载。项目中通过确保 Tailwind 的 `@layer` 指令和 Emotion 的注入顺序来管理优先级，避免样式覆盖问题。

## 踩坑与经验

- **Tailwind 类名与 MUI 样式冲突**：Tailwind 的 `text-*` 类可能与 Emotion 注入的字体样式产生覆盖。对于 MUI 组件的文字样式，始终使用 `sx` prop 或 `Typography` 组件，避免混用 Tailwind 文字类名。
  - 解决方案：约定 Tailwind 仅用于布局类（flex、grid、spacing），文字和颜色样式交给 MUI 主题系统。

- **PurgeCSS 误删动态类名**：模板中使用字符串拼接生成的类名（如 `` `text-${color}` ``）不会被 PurgeCSS 识别，导致生产环境样式丢失。
  - 解决方案：使用完整的类名书写（`text-red-500`），或在 `safelist` 配置中显式声明动态类名。

- **CSS 注入顺序**：开发环境和生产环境下 Emotion 与 Tailwind 的加载顺序可能不同，导致样式表现不一致。
  - 解决方案：在 `CacheProvider` 中配置 Emotion 的 `prepend` 选项，确保 Emotion 样式始终在 Tailwind 之后注入。

## 延伸学习

- [Tailwind CSS 官方文档](https://tailwindcss.com/docs) -- 类名速查和配置参考
- [Tailwind CSS 与 CSS-in-JS 共存策略](https://tailwindcss.com/docs/using-with-preprocessors) -- 官方多样式方案整合指南
- [Utility-First 设计理念](https://tailwindcss.com/docs/utility-first) -- 理解实用优先的设计哲学

## 关联技术

- [MUI](mui.md) -- 主要组件样式方案，与 Tailwind 互补使用
- [Emotion](emotion.md) -- MUI 底层样式引擎，与 Tailwind 共享 CSS 优先级空间
- [Vite](../devops/vite.md) -- 构建工具，处理 Tailwind 的 PostCSS 编译和 PurgeCSS 优化
