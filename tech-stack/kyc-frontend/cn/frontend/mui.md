# MUI (Material-UI)

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [mui.com](https://mui.com) |
| 官方文档 | [mui.com/material-ui](https://mui.com/material-ui/getting-started/) |
| GitHub | [mui/material-ui](https://github.com/mui/material-ui) |
| 项目中的版本 | ^6.4.3 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

MUI 是项目的主要 UI 组件库，实现了 Google 的 Material Design 设计规范。项目中使用了以下核心包：

- **@mui/material ^6.4.3** - 核心组件库（Button、TextField、Dialog、Table 等）
- **@mui/icons-material ^6.4.3** - Material Design 图标库
- **@mui/lab ^6.0.0-beta.26** - 实验性组件（LoadingButton、Timeline 等）
- **@mui/x-date-pickers ^5.0.8** - 日期/时间选择器
- **@kyc-ui/react 0.8.1** - 基于 MUI 封装的 KYC 定制组件库

## 为什么选它？

- **组件完整度高**：提供 50+ 开箱即用的企业级组件，覆盖 KYC 平台所需的表格、表单、对话框、导航等全部场景
- **主题定制能力强**：支持深度主题定制，满足多品牌（multi-brand）客户定制需求
- **TypeScript 原生支持**：所有组件均附带完整类型定义，与项目的 TypeScript 技术栈无缝集成
- **社区生态成熟**：拥有最大的 React 组件库社区，文档详尽，问题排查资源丰富

### 与备选方案对比

| 维度 | MUI | Ant Design | Chakra UI |
|------|-----|-----------|-----------|
| 设计语言 | Material Design | Ant Design | 自定义 |
| 主题定制深度 | createTheme 深度合并 | ConfigProvider | Theme tokens |
| 企业级组件 | DataGrid、DatePicker 等 | 更丰富的业务组件 | 偏基础 |
| 包体积 | 支持 tree-shaking | 较大 | 较轻 |
| .NET 生态契合度 | 中立，灵活度高 | 偏 Java/Ant 生态 | 中立 |

> 选择 MUI 的核心原因：主题定制能力强，能够支持 KYC 平台的多品牌白标需求；同时通过 @kyc-ui/react 封装了业务通用组件，形成了统一的设计系统。

## 在项目中怎么用的？

### 使用场景 1：主题定制系统

项目在 `src/themes/theme.ts` 中实现了动态品牌主题系统，支持按客户切换主题：

```tsx
export const theme = (brand = '') => {
  const brandThemes = import.meta.glob('./themes/*.ts', { eager: true })
  return createTheme(
    defaultTheme,  // 来自 @kyc-ui/react 的默认主题
    merge({
      lotties: { emptyMemberList },
      images: { logo, userPanelBackground },
      colorName: {
        infoButton: 'info',
        secondaryButton: 'secondary',
        primaryButton: 'primary',
        checkbox: 'secondary',
        cardBorderColor: '#4A4B651F'
      }
    }, brandTheme),
    { components: { MuiPaper: { styleOverrides: { /* ... */ } } } }
  )
}
```

主题通过三层合并实现定制：`@kyc-ui/react 默认主题` → `项目级覆盖` → `品牌主题文件`。每个客户的品牌主题存放在 `src/themes/themes/` 目录下，包含品牌色、Logo、背景图等配置。

### 使用场景 2：Tree-shaking 优化

通过 Babel 插件实现 MUI 组件的按需加载，避免打包未使用的组件：

```json
["babel-plugin-import", {
  "libraryName": "@mui/material",
  "libraryDirectory": "",
  "camel2DashComponentName": false
}, "core"]
```

同样的策略也应用于图标库和 Lab 组件：

```json
["babel-plugin-import", {
  "libraryName": "@mui/icons-material",
  "libraryDirectory": "",
  "camel2DashComponentName": false
}, "icons"]
```

这确保了最终产物只包含实际引用的组件代码，有效控制包体积。

### 使用场景 3：公共组件封装

项目对 MUI 组件进行了二次封装，统一样式和行为：

- **StyledDatePicker** - 封装 MUI X Date Pickers，统一日期格式和交互行为
- **StyledSelect** - 自定义下拉选择器，集成搜索和多选功能
- **StyledDrawer** - 侧边抽屉组件，统一打开/关闭动画和宽度规范
- **KycTablePagination** - 表格分页组件，支持每页条数的本地持久化存储

这些封装组件位于 `src/components/` 目录下，确保了全应用范围内的 UI 一致性。

## 关键概念

### 概念 1：createTheme 主题定制

`createTheme` 是 MUI 的核心 API，接受多个主题对象进行深度合并（deep merge）。项目利用此特性实现了三层主题叠加：基础主题提供默认值，项目主题覆盖业务相关配置，品牌主题处理客户定制需求。主题对象包括调色板（palette）、排版（typography）、间距（spacing）和组件样式覆盖（component overrides）。

### 概念 2：Emotion 样式引擎

MUI 6 使用 Emotion 作为底层样式引擎。`@emotion/react` 和 `@emotion/styled` 是必需的 peer dependencies。项目中通过 `styled()` API 和 `sx` prop 两种方式编写自定义样式。Emotion 的 CSS-in-JS 方案使得样式可以直接访问主题变量，实现动态样式计算。

### 概念 3：组件变体 (Variants)

项目通过主题配置定义了统一的组件变体。例如 Button 的 `contained`、`outlined`、`text` 变体分别对应不同的业务含义（主操作、次操作、文字链接），并在主题层面统一配置了颜色、圆角和间距。这确保了 KYC 平台上百个页面中按钮样式的一致性。

### 概念 4：@kyc-ui/react 设计系统

`@kyc-ui/react`（v0.8.1）是团队基于 MUI 构建的 KYC 专用组件库，提供了包含默认主题（`defaultTheme`）、业务组件和设计规范在内的完整设计系统。项目通过 `import { defaultTheme } from '@kyc-ui/react'` 获取基础主题，再在此基础上进行定制。

### 概念 5：MUI X 扩展组件

MUI X 提供了高级组件如 DatePicker、DataGrid 等。项目使用 `@mui/x-date-pickers ^5.0.8` 处理 KYC 流程中大量的日期相关操作（如证件有效期、审查截止日期等）。MUI X 组件与核心库共享主题系统，确保视觉一致性。

## 踩坑与经验

- **MUI 5 到 6 的迁移**：MUI 6 调整了部分组件的 import 路径和主题 API。迁移过程中需要逐一更新 `import` 语句，并检查 `createTheme` 的参数结构变化。建议使用官方的 codemods 工具辅助迁移。
  - 解决方案：分模块逐步迁移，每次迁移后运行完整测试套件验证。

- **KYC-UI 与 MUI 版本对齐**：`@kyc-ui/react` 的 peer dependency 指定了 MUI 版本范围，升级 MUI 核心库时必须同步确认 KYC-UI 的兼容性，否则可能出现样式异常或运行时错误。
  - 解决方案：在 `package.json` 中通过 `peerDependencies` 严格管理版本范围。

- **Date Picker 版本滞后**：`@mui/x-date-pickers` 5.x 与 MUI 核心 6.x 存在小版本兼容性问题，部分 TypeScript 类型定义不匹配。
  - 解决方案：使用类型断言（type assertion）临时绕过，待 MUI X 发布兼容版本后升级。

- **主题深度合并冲突**：多层主题合并时，数组类型的配置项（如 `shadows`）不会被深度合并，而是直接覆盖。
  - 解决方案：对数组类型的主题属性手动编写合并逻辑，或在品牌主题中提供完整的数组值。

## 延伸学习

- [MUI 官方文档 - 快速开始](https://mui.com/material-ui/getting-started/)
- [MUI 主题定制指南](https://mui.com/material-ui/customization/theming/)
- [MUI 组件 API 参考](https://mui.com/material-ui/api/)
- [MUI X Date Pickers 文档](https://mui.com/x/react-date-pickers/)
- [MUI 从 v5 迁移到 v6 指南](https://mui.com/material-ui/migration/migration-v5/)

## 关联技术

- [→ React](react.md) - MUI 组件的宿主框架
- [→ Emotion](emotion.md) - MUI 底层样式引擎
- [→ Tailwind CSS](tailwindcss.md) - 项目中与 MUI 并用的原子化 CSS 方案
- [→ TypeScript](../devops/typescript.md) - MUI 的类型定义支持
- [→ Vite](../devops/vite.md) - 构建工具，处理 MUI 的 tree-shaking
