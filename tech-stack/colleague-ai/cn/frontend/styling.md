# 样式方案

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://tailwindcss.com / https://emotion.sh |
| 官方文档 | https://tailwindcss.com/docs / https://emotion.sh/docs/introduction |
| GitHub | https://github.com/tailwindlabs/tailwindcss / https://github.com/emotion-js/emotion |
| 项目中的版本 | ^3.3.3 (tailwindcss), ^11.14.0 (@emotion/react), ^11.14.0 (@emotion/styled), ^0.7.1 (class-variance-authority) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

项目采用 **Tailwind CSS + Emotion** 双样式体系，配合 MUI 主题系统形成三层样式架构：

- **Tailwind CSS**：原子化 CSS 工具类框架，通过 `className` 直接在 JSX 中编写样式，无需创建 CSS 文件
- **Emotion**：CSS-in-JS 库，通过 `styled()` 和 `css` 函数在 JavaScript 中编写样式，支持动态主题和组件级封装
- **Class Variance Authority (CVA)**：用于管理组件变体的工具库，结合 Tailwind 实现类型安全的样式变体

## 为什么选它？

教育平台前端有两类截然不同的样式需求：

1. **布局和间距**：大量页面级布局需要快速开发 → Tailwind CSS 的原子类最高效
2. **组件级样式**：MUI 组件定制需要 CSS-in-JS → Emotion 与 MUI 原生集成
3. **变体管理**：按钮、卡片等组件有多种变体 → CVA 提供类型安全的变体 API

| 特性 | Tailwind CSS | Emotion (styled) | CSS Modules | styled-components |
|------|-------------|------------------|-------------|-------------------|
| 编写方式 | className 原子类 | JS 对象/模板 | .module.css 文件 | JS 模板 |
| 运行时开销 | 零 (编译时) | 有 (运行时注入) | 零 (编译时) | 有 (运行时注入) |
| 动态样式 | 有限 (variants) | 完全支持 | 有限 | 完全支持 |
| 主题集成 | CSS 变量 | 原生 Context | 手动 | 原生 Context |
| MUI 兼容性 | 共存 | 原生引擎 | 共存 | 需配置 |
| 本项目角色 | 布局/间距/编辑器 UI | MUI 定制/布局组件 | 未使用 | 未使用 |

## 在项目中怎么用的？

### 使用场景 1：Tailwind CSS 配置与 CSS 变量体系

```javascript
// tailwind.config.js
module.exports = {
  content: ['src/**/*.{tsx,jsx}', './index.html'],
  theme: {
    container: {
      center: true,
      padding: '2rem',
      screens: { '2xl': '1400px' }
    },
    extend: {
      fontFamily: {
        'hanken-grotesk': ['Hanken Grotesk', 'sans-serif']
      },
      colors: {
        // CSS 变量驱动的语义色彩系统（shadcn/ui 风格）
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: {
          DEFAULT: 'hsl(var(--primary))',
          foreground: 'hsl(var(--primary-foreground))'
        },
        secondary: { DEFAULT: 'hsl(var(--secondary))', foreground: 'hsl(var(--secondary-foreground))' },
        destructive: { DEFAULT: 'hsl(var(--destructive))', foreground: 'hsl(var(--destructive-foreground))' },
        muted: { DEFAULT: 'hsl(var(--muted))', foreground: 'hsl(var(--muted-foreground))' },
        accent: { DEFAULT: 'hsl(var(--accent))', foreground: 'hsl(var(--accent-foreground))' },
        // 自定义品牌色
        'grey-60': '#8d8f91',
        'grey-90': '#2E3135',
        bg: '#f5f8ff'
      },
      animation: {
        gradient: 'gradient 8s linear infinite',
        sparkle: 'sparkle 4s ease-in-out infinite'
      }
    }
  },
  plugins: [require('tailwindcss-animate')]  // 动画插件
}
```

关键设计：CSS 变量 (`hsl(var(--xxx))`) 驱动的色彩系统，与 shadcn/ui 风格一致，方便主题切换。

### 使用场景 2：Tailwind 在编辑器 UI 中的应用

Plate Editor 的 UI 层大量使用 Tailwind + CVA：

```tsx
// ShinyButton.tsx — Tailwind + Framer Motion
<motion.button
  className={cn(
    'relative rounded-lg px-6 py-2 font-medium backdrop-blur-xl',
    'transition-shadow duration-300 ease-in-out hover:shadow',
    className
  )}
>
  <span className="relative block size-full text-sm tracking-wide text-[rgb(0,0,0,65%)]">
    {children}
  </span>
</motion.button>
```

`cn()` 工具函数（基于 `clsx` + `tailwind-merge`）处理条件类名合并和 Tailwind 类名冲突。

### 使用场景 3：Emotion styled 组件与 MUI 集成

MUI 组件的深度定制通过 Emotion `styled()` 实现：

```tsx
// DraggableSplitContainer.tsx — Emotion + MUI Theme
const Main = styled('main', {
  shouldForwardProp: (prop) => prop !== 'open' && prop !== 'drawerWidth'
})<{ open?: boolean; drawerWidth?: number }>(
  ({ theme, open, drawerWidth = 240 }) => ({
    flexGrow: 1,
    transition: theme.transitions.create('margin', {
      easing: theme.transitions.easing.sharp,
      duration: theme.transitions.duration.leavingScreen
    }),
    marginRight: open ? 0 : -drawerWidth
  })
)
```

### 使用场景 4：MUI 全局主题样式覆盖

```typescript
// theming/index.ts — 组件级全局覆盖
components: {
  MuiButton: {
    styleOverrides: {
      root: {
        borderRadius: '8px',
        boxShadow: 'none',
        textTransform: 'none'
      }
    }
  },
  MuiTooltip: {
    styleOverrides: {
      tooltip: {
        fontSize: '14px',
        borderRadius: '8px',
        background: '#525152'
      }
    }
  }
}
```

## 关键概念

1. **三层样式架构**：Tailwind (原子类) → Emotion (组件封装) → MUI Theme (全局覆盖)，从下到上优先级递增
2. **cn() 工具函数**：`clsx` ^2.0.0 + `tailwind-merge` ^1.14.0 组合，解决 Tailwind 类名冲突（如 `p-2` 和 `p-4` 只保留后者）
3. **CVA 变体模式**：`class-variance-authority` ^0.7.1 为组件定义类型安全的 variant，如 `button({ variant: 'primary', size: 'lg' })`
4. **CSS 变量 + HSL**：颜色定义为 HSL 格式的 CSS 变量，支持运行时主题切换而无需重新编译 Tailwind
5. **tailwindcss-animate**：动画插件提供 `animate-in`、`animate-out` 等过渡动画类，用于 accordion、dialog 等组件

## 踩坑与经验

1. **Tailwind + MUI 优先级冲突**：MUI 通过 Emotion 注入的样式可能被 Tailwind `!important` 覆盖。解决方案：MUI 组件用 `sx` prop 或 `styled()`，布局用 Tailwind
2. **purge 范围**：`content: ['src/**/*.{tsx,jsx}']` 确保 Tailwind 扫描所有 TSX/JSX 文件。如果动态生成类名（如 `bg-${color}-500`），需要在 safelist 中声明
3. **Emotion SSR 无关**：本项目为纯 SPA (Vite + React)，无 SSR 需求，因此无需配置 Emotion 的服务端提取
4. **字体一致性**：`Hanken Grotesk` 需要在三处同步声明 —— Tailwind 的 `fontFamily`、MUI Theme 的 `typography.fontFamily`、以及 CSS `@font-face`

## 延伸学习

- [Tailwind CSS 3 文档](https://tailwindcss.com/docs)
- [Emotion styled 组件指南](https://emotion.sh/docs/styled)
- [MUI + Tailwind 集成指南](https://mui.com/material-ui/integrations/interoperability/#tailwind-css)
- [Class Variance Authority 文档](https://cva.style/docs)
- [shadcn/ui CSS 变量方案](https://ui.shadcn.com/docs/theming)

## 关联技术
- [React](./react.md) — 框架基础
- [Material UI](./material-ui.md) — MUI Theme + Emotion 引擎
