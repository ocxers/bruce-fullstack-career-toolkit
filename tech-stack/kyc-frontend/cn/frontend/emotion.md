# Emotion

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [emotion.sh](https://emotion.sh) |
| 官方文档 | [emotion.sh/docs/introduction](https://emotion.sh/docs/introduction) |
| GitHub | [emotion-js/emotion](https://github.com/emotion-js/emotion) |
| 项目中的版本 | ^11.14.0 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Emotion 是一个高性能的 CSS-in-JS 库，也是 MUI 6 的默认样式引擎。项目中安装了两个核心包：

- **@emotion/react ^11.14.0** -- 提供 `css` prop、`Global` 组件和 `ThemeProvider`
- **@emotion/styled ^11.14.0** -- 提供 `styled()` API，用于创建带样式的 React 组件

在 KYC 合规平台中，开发者通常不会直接调用 Emotion API，而是通过 MUI 的 `sx` prop、`styled()` 和主题系统间接使用。仅在需要超出 MUI 组件能力的自定义样式时，才会直接使用 Emotion。

## 为什么选它？

- **MUI 6 绑定选择**：MUI 6 将 Emotion 作为默认样式引擎，替代了 MUI 4 时期的 JSS。项目采用 MUI 即意味着使用 Emotion
- **主题感知样式**：样式函数可直接访问 MUI `theme` 对象，实现动态的主题关联样式计算
- **CSS-in-JS 优势**：样式与组件共存，避免全局样式污染；支持条件样式、动态计算和 TypeScript 类型推导
- **服务端渲染友好**：虽然当前项目为 SPA，但 Emotion 的 SSR 支持为未来架构演进保留了可能性

### 与同类方案对比

| 维度 | Emotion | styled-components | Tailwind CSS | CSS Modules |
|------|---------|-------------------|-------------|-------------|
| 运行时 | 有（CSS-in-JS） | 有 | 无 | 无 |
| 主题集成 | ThemeProvider 原生支持 | ThemeProvider | 需额外配置 | 不支持 |
| MUI 兼容性 | 官方默认引擎 | 需额外配置 | 互补方案 | 独立方案 |
| TypeScript 支持 | 完整类型推导 | 完整类型推导 | className 字符串 | 需要额外类型生成 |
| 包体积 | ~11 KB | ~12 KB | 按需（PurgeCSS） | 零 |

## 在项目中怎么用的？

### 使用场景 1：通过 MUI sx prop 间接使用

`sx` prop 是开发者最常接触的 Emotion 入口。MUI 在底层将 `sx` 对象编译为 Emotion 样式：

```tsx
<Box
  sx={{
    display: 'flex',
    alignItems: 'center',
    gap: 2,                          // theme.spacing(2) = 16px
    bgcolor: 'background.paper',     // 来自 theme.palette
    borderRadius: 1,                 // theme.shape.borderRadius * 1
    p: 3,                            // theme.spacing(3) = 24px
  }}
>
  <Typography variant="h6">Case Overview</Typography>
</Box>
```

`sx` prop 的简写属性（如 `p`、`m`、`bgcolor`）由 MUI 的 `@mui/system` 解析，最终转换为 Emotion 的 `css()` 调用。

### 使用场景 2：styled() 创建自定义组件

当样式逻辑较为复杂或需要复用时，使用 `styled()` 封装为独立组件：

```tsx
import { styled } from '@mui/material/styles'

const StyledStatusBadge = styled('span')<{ status: string }>(
  ({ theme, status }) => ({
    padding: theme.spacing(0.5, 1.5),
    borderRadius: theme.shape.borderRadius,
    fontSize: '0.75rem',
    fontWeight: 600,
    backgroundColor:
      status === 'approved'
        ? theme.palette.success.light
        : status === 'rejected'
          ? theme.palette.error.light
          : theme.palette.warning.light,
    color:
      status === 'approved'
        ? theme.palette.success.dark
        : status === 'rejected'
          ? theme.palette.error.dark
          : theme.palette.warning.dark,
  })
)
```

注意 `styled()` 从 `@mui/material/styles` 导入而非直接从 `@emotion/styled`，以确保自动获得 MUI 主题注入。

### 使用场景 3：全局样式和 CSS Reset

Emotion 的 `Global` 组件用于注入全局样式，如滚动条样式、字体加载等：

```tsx
import { Global, css } from '@emotion/react'

const GlobalStyles = () => (
  <Global
    styles={css`
      * {
        box-sizing: border-box;
      }
      ::-webkit-scrollbar {
        width: 6px;
      }
      ::-webkit-scrollbar-thumb {
        background-color: rgba(0, 0, 0, 0.2);
        border-radius: 3px;
      }
    `}
  />
)
```

## 关键概念

### 概念 1：CSS-in-JS 运行时

Emotion 在运行时将 JavaScript 对象或模板字符串编译为实际的 CSS，并通过 `<style>` 标签注入到 DOM 中。每个样式会生成唯一的类名（如 `css-1a2b3c`），天然避免全局命名冲突。对 KYC 平台的多品牌主题场景，运行时样式生成使得主题切换无需重新加载页面。

### 概念 2：主题访问机制

Emotion 通过 React Context（`ThemeProvider`）向组件树传递主题对象。`styled()` 函数和 `sx` prop 的回调自动接收 `theme` 参数：

```tsx
// styled() 中访问主题
const Header = styled('header')(({ theme }) => ({
  backgroundColor: theme.palette.primary.main,
  padding: theme.spacing(2),
}))

// sx prop 中使用主题简写
<Box sx={{ color: 'primary.main' }} />  // 等价于 theme.palette.primary.main
```

MUI 的 `createTheme()` 创建的主题对象会自动注入到 Emotion 的 ThemeProvider 中。

### 概念 3：样式序列化与缓存

Emotion 对相同的样式输入只生成一次 CSS，后续复用缓存结果。这通过样式序列化（serialization）实现 -- 将样式对象转换为哈希字符串作为缓存键。在 KYC 平台的表格场景中（大量重复的行样式），此机制有效减少了 DOM 中 `<style>` 标签的数量。

### 概念 4：MUI styled() vs Emotion styled()

项目中存在两个 `styled()` 的导入源，行为有细微差异：

| 来源 | 主题支持 | MUI 系统属性 |
|------|----------|-------------|
| `@mui/material/styles` | 自动注入 MUI 主题 | 支持 `sx` prop 转发 |
| `@emotion/styled` | 需手动配置 ThemeProvider | 不支持 MUI 系统属性 |

项目约定统一从 `@mui/material/styles` 导入 `styled`，确保所有自定义组件都能访问 MUI 主题。

## 踩坑与经验

- **Emotion 与 Tailwind 优先级冲突**：Emotion 注入的 `<style>` 标签和 Tailwind 的全局 CSS 可能产生优先级竞争。当同一元素同时使用 `className`（Tailwind）和 `sx`（Emotion），结果取决于 CSS 注入顺序。
  - 解决方案：配置 Emotion 的 `CacheProvider` 使用 `prepend: true`，确保 Emotion 样式在 `<head>` 中排在 Tailwind 之后，获得更高优先级。

- **styled() 导入源混淆**：从 `@emotion/styled` 而非 `@mui/material/styles` 导入时，`theme` 参数为空或缺少 MUI 扩展属性，导致 `theme.palette` 等访问报错。
  - 解决方案：ESLint 规则约束 `styled` 只能从 `@mui/material/styles` 导入。

- **开发环境样式闪烁**：Vite 的 HMR 更新时，Emotion 可能短暂移除旧样式再注入新样式，导致界面闪烁。
  - 解决方案：这是已知的 CSS-in-JS + HMR 问题，不影响生产环境。开发中可忽略。

## 延伸学习

- [Emotion 官方文档](https://emotion.sh/docs/introduction) -- API 参考和最佳实践
- [MUI 样式引擎文档](https://mui.com/material-ui/integrations/styled-components/) -- MUI 与 Emotion 集成说明
- [CSS-in-JS 性能分析](https://emotion.sh/docs/best-practices) -- 运行时样式方案的性能优化策略

## 关联技术

- [MUI](mui.md) -- 使用 Emotion 作为默认样式引擎，开发者主要通过 MUI API 间接使用 Emotion
- [Tailwind CSS](tailwindcss.md) -- 与 Emotion 并存的原子化 CSS 方案，需要注意优先级管理
- [TypeScript](../devops/typescript.md) -- Emotion 的 `styled()` 支持泛型参数，实现 props 类型安全
