# Material UI (MUI)

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://mui.com |
| 官方文档 | https://mui.com/material-ui/getting-started/ |
| GitHub | https://github.com/mui/material-ui |
| 项目中的版本 | ^6.4.12 (@mui/material), ^6.0.1-beta.35 (@mui/lab), ^7.29.4 (@mui/x-date-pickers), ^7.29.1 (@mui/x-tree-view) |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Material UI 是基于 Google Material Design 规范的 React 组件库，MUI 6 是最新主版本。核心特点：
- **开箱即用的组件**：Button、Dialog、DataGrid、DatePicker 等 60+ 生产级组件
- **主题系统**：通过 `createTheme` 实现全局样式定制，支持 Light/Dark 模式
- **Emotion 引擎**：MUI 6 默认使用 Emotion 作为 CSS-in-JS 引擎，支持 `styled()` 和 `sx` prop

## 为什么选它？

1. **组件完整度**：教育平台需要大量表单、对话框、表格、日期选择器等复杂 UI，MUI 开箱即用
2. **企业级稳定性**：MUI 是 React 生态使用量最大的组件库，文档和社区支持完善
3. **主题定制深度**：支持组件级样式覆盖，满足教育产品的品牌定制需求

| 特性 | MUI 6 | Ant Design 5 | Chakra UI |
|------|-------|--------------|-----------|
| 设计语言 | Material Design 3 | Ant Design | 自定义 |
| 样式引擎 | Emotion (默认) | CSS-in-JS (antd-style) | Emotion |
| 高级组件 | DataGrid, DatePicker, TreeView | Table, DatePicker, TreeSelect | 基础为主 |
| TypeScript | 完整 | 完整 | 完整 |
| Bundle Size | 较大 (tree-shakable) | 较大 | 较小 |
| 本项目集成 | 主要组件库 | 未使用 | 未使用 |

## 在项目中怎么用的？

### 使用场景 1：全局主题定制

项目通过 `ThemeWrapper` 组件在应用顶层注入 MUI 主题：

```tsx
// ThemeWrapper.tsx
const ThemeWrapper: FC<IProps> = ({ children }) => {
  return <ThemeProvider theme={getTheme()}>{children}</ThemeProvider>
}
```

主题配置中深度定制了教育产品的视觉风格：

```typescript
// theming/index.ts — 关键覆盖示例
export const getTheme = (): Theme => {
  return createTheme(defaultTheme, {
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: '8px',       // 圆角统一 8px
            boxShadow: 'none',         // 去掉默认阴影
            textTransform: 'none',     // 取消大写转换
          }
        }
      },
      MuiOutlinedInput: {
        styleOverrides: {
          root: { borderRadius: '12px' }  // 输入框圆角 12px
        }
      }
    },
    typography: {
      fontFamily: 'Hanken Grotesk, Inter, sans-serif'  // 教育品牌字体
    },
    palette: {
      mode: 'light',
      text: { primary: '#101828', secondary: '#667085' }
    }
  })
}
```

### 使用场景 2：Emotion styled 组件

MUI 的 `styled` API 与 Emotion 深度集成，用于创建可复用的布局组件：

```tsx
// DraggableSplitContainer.tsx
const Main = styled('main', {
  shouldForwardProp: (prop) => prop !== 'open' && prop !== 'drawerWidth'
})<{ open?: boolean; drawerWidth?: string | number }>(
  ({ theme, open, drawerWidth = 240 }) => ({
    flexGrow: 1,
    transition: theme.transitions.create('margin', {
      easing: theme.transitions.easing.sharp,
      duration: theme.transitions.duration.leavingScreen
    }),
    marginRight: -drawerWidth,
    ...(open && { marginRight: 0 })
  })
)
```

### 使用场景 3：MUI X 高级组件

项目使用了 MUI X 系列的付费/免费高级组件：
- `@mui/x-date-pickers` ^7.29.4 — 日期/时间选择器（课程日程安排）
- `@mui/x-tree-view` ^7.29.1 — 树形视图（课程目录结构）
- `@mui/lab` ^6.0.1-beta.35 — 实验性组件（LoadingButton、TabContext 等）

## 关键概念

1. **sx prop**：MUI 的快捷样式 API，支持响应式和主题感知，如 `<Box sx={{ p: 2, bgcolor: 'background.paper' }}>`
2. **组件级样式覆盖**：通过 `components.MuiXxx.styleOverrides` 在主题层统一修改组件默认样式
3. **Emotion 引擎**：MUI 6 内部使用 `@emotion/react` ^11.14.0 和 `@emotion/styled` ^11.14.0，与 Tailwind CSS 并行使用
4. **自定义颜色系统**：项目定义了 `selfDefinedColors.ts`，包含 base、gray、primary、success 四组语义色板
5. **与 Radix UI 共存**：项目同时使用 MUI 和 Radix UI 原语（dialog、popover、tooltip 等），Radix 用于 Plate Editor 的 UI 层

## 踩坑与经验

1. **MUI + Tailwind 冲突**：两者的 CSS 优先级可能冲突。项目通过让 MUI 管理组件级样式、Tailwind 管理布局/间距来划分职责
2. **styled shouldForwardProp**：使用 `styled` 创建自定义组件时，必须通过 `shouldForwardProp` 过滤非 DOM 属性，否则 React 会在控制台报警告
3. **serializableCheck 关闭**：Redux store 配置中关闭了 `serializableCheck`，部分原因是 MUI 主题对象包含非序列化值
4. **字体加载策略**：`Hanken Grotesk` 作为主字体需要确保在 MUI 主题和 Tailwind 配置中同步声明

## 延伸学习

- [MUI 6 迁移指南](https://mui.com/material-ui/migration/migration-v5/)
- [MUI 主题定制深度教程](https://mui.com/material-ui/customization/theming/)
- [MUI X DataGrid 高级用法](https://mui.com/x/react-data-grid/)
- [Emotion + MUI 最佳实践](https://mui.com/material-ui/integrations/interoperability/)

## 关联技术
- [React](./react.md) — 框架基础
- [样式方案](./styling.md) — Tailwind CSS + Emotion 双样式体系
