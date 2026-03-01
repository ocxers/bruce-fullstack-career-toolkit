# ESLint + Prettier

## 基本信息

| 属性 | 值 |
|------|-----|
| ESLint 官方网站 | [eslint.org](https://eslint.org) |
| Prettier 官方网站 | [prettier.io](https://prettier.io) |
| ESLint 版本 | ^8.47.0 |
| Prettier 版本 | ^2.6.2 |
| Husky 版本 | ^7.0.0 |
| lint-staged 版本 | ^12.3.7 |
| 所属层级 | DevOps / 代码质量 |
| 许可证 | MIT |

## 是什么？

ESLint 和 Prettier 共同构成了项目的代码质量工具链。ESLint 负责检测代码逻辑问题和最佳实践违规，Prettier 负责统一代码格式。两者通过 `eslint-config-prettier` 和 `eslint-plugin-prettier` 衔接，避免规则冲突。Husky + lint-staged 在 Git 提交时自动触发检查，确保不合格代码无法进入版本库。

## 为什么选它？

- **行业标准组合**：ESLint + Prettier 是 React/TypeScript 项目的事实标准代码质量方案，团队无需额外培训
- **自动化强制执行**：通过 pre-commit hook 在提交时自动检查和格式化，消除人为遗漏
- **减少 Code Review 噪音**：格式问题由工具统一处理，Review 可聚焦于业务逻辑和架构设计
- **TypeScript 深度集成**：`@typescript-eslint` 插件提供类型感知的代码分析能力

## 在项目中怎么用的？

### 使用场景 1：ESLint 配置（.eslintrc.js）

项目的 ESLint 配置继承 `react-app` 和 `prettier` 预设，并添加了团队定制规则：

```javascript
// .eslintrc.js 关键配置
module.exports = {
  extends: ['react-app', 'prettier'],
  plugins: ['prettier', 'import'],
  rules: {
    'prettier/prettier': 'error',
    'max-len': ['error', { code: 120 }],
    'no-console': process.env.NODE_ENV === 'production' ? 'error' : 'warn',
    'no-debugger': process.env.NODE_ENV === 'production' ? 'error' : 'warn',
  }
}
```

关键规则说明：

| 规则 | 配置 | 含义 |
|------|------|------|
| `max-len` | code: 120 | 单行最大 120 字符 |
| `no-console` | production: error | 生产环境禁止 console 输出 |
| `no-debugger` | production: error | 生产环境禁止 debugger 语句 |
| `prettier/prettier` | error | 格式不符视为错误 |

### 使用场景 2：Import 排序规则

通过 `eslint-plugin-import` 强制执行统一的模块导入顺序，提升代码可读性：

```javascript
'import/order': ['error', {
  groups: [
    'builtin',     // Node.js 内置模块
    'external',    // node_modules 第三方包
    'internal',    // 项目内部路径别名（src/*）
    'parent',      // 父级目录导入（../）
    'sibling',     // 同级目录导入（./）
    'index'        // 目录入口文件
  ],
  'newlines-between': 'always'
}]
```

实际效果示例：

```typescript
// builtin
import path from 'path'

// external
import React from 'react'
import { useSelector } from 'react-redux'
import { Box, Typography } from '@mui/material'

// internal
import { useAppDispatch } from 'src/state/store'
import { CaseCard } from 'src/components/CaseCard'

// parent
import { formatDate } from '../utils/date'

// sibling
import { StatusBadge } from './StatusBadge'
```

### 使用场景 3：Prettier 配置（.prettierrc）

```json
{
  "printWidth": 120,
  "tabWidth": 2,
  "useTabs": false,
  "semi": false,
  "singleQuote": true,
  "trailingComma": "none",
  "bracketSpacing": true,
  "arrowParens": "always"
}
```

配置要点：

- **无分号**（`semi: false`）-- 依赖 ASI（自动分号插入），减少视觉噪音
- **单引号**（`singleQuote: true`）-- 与 JavaScript 社区主流风格一致
- **无尾逗号**（`trailingComma: "none"`）-- 团队偏好，减少 diff 行数
- **120 字符行宽** -- 与 ESLint `max-len` 规则保持一致

### 使用场景 4：Husky + lint-staged 自动化

Git 提交时自动执行代码检查和格式化，确保提交到仓库的代码始终符合规范：

```json
// package.json
{
  "husky": {
    "hooks": {
      "pre-commit": "lint-staged"
    }
  },
  "lint-staged": {
    "src/**/*.{js,jsx,ts,tsx}": [
      "eslint --fix",
      "prettier --write"
    ],
    "src/**/*.{css,scss,sass}": [
      "prettier --write"
    ]
  }
}
```

执行流程：

```
git commit 触发
  └─ Husky pre-commit hook
       └─ lint-staged（仅检查暂存区的文件）
            ├─ .js/.jsx/.ts/.tsx → ESLint --fix → Prettier --write
            └─ .css/.scss/.sass → Prettier --write
```

仅对暂存区（staged）文件执行检查，避免全量扫描带来的性能损耗。

### 使用场景 5：Mock 文件豁免

测试 Mock 文件不需要严格的类型检查，项目通过 `overrides` 对 Mock 目录放宽规则：

```javascript
overrides: [{
  files: ['src/mock/**/*'],
  rules: {
    '@typescript-eslint/no-explicit-any': 'off'
  }
}]
```

### 使用场景 6：生产构建优化

`babel-plugin-react-remove-properties` 在生产构建时移除测试属性：

```javascript
// babel.config.js (生产环境)
plugins: [
  ['react-remove-properties', {
    properties: ['data-testid', 'data-testvalue']
  }]
]
```

这确保了测试专用的 DOM 属性不会出现在生产代码中，减小 HTML 体积并避免向用户暴露内部测试标识。

## 关键概念

### 概念 1：ESLint 与 Prettier 的职责分离

ESLint 负责**代码质量**（如未使用的变量、潜在的空指针访问、不推荐的 API 使用），Prettier 负责**代码格式**（缩进、换行、引号风格）。通过 `eslint-config-prettier` 关闭 ESLint 中与 Prettier 冲突的格式规则，实现两者无冲突协作。

### 概念 2：lint-staged 增量检查

lint-staged 只对 `git add` 添加到暂存区的文件执行检查，而非全量扫描代码库。在 KYC 平台这种大型项目中（70+ 组件、15+ 页面），增量检查将提交前的等待时间从数十秒降低到几秒。

### 概念 3：@typescript-eslint 类型感知分析

`@typescript-eslint` 插件不仅能检查语法层面的问题，还能利用 TypeScript 编译器的类型信息进行深度分析。例如检测未 await 的 Promise、不安全的 `any` 类型使用等。这种类型感知能力对 KYC 合规系统的数据安全尤为重要。

## 踩坑与经验

- **ESLint 8 与 Flat Config**：项目使用 ESLint 8 的传统配置格式（`.eslintrc.js`）。ESLint 9 将全面转向 Flat Config（`eslint.config.js`），升级时需要重写配置文件。建议在 ESLint 升级前先评估所有自定义规则和插件的兼容性。

- **Prettier 与 ESLint 规则冲突**：如果同时在 ESLint 和 Prettier 中配置了格式规则（如 `indent`），两者可能产生循环冲突 -- ESLint 修复后 Prettier 再次修改。确保通过 `eslint-config-prettier` 关闭所有重叠规则。

- **Husky 安装问题**：在 CI 环境中运行 `npm install` 可能触发 Husky 安装失败。通过在 `package.json` 中设置 `"prepare": "husky install"` 并在 CI 脚本中使用 `--ignore-scripts` 避免此问题。

- **行宽 120 字符的权衡**：团队选择 120 字符而非社区常见的 80 字符。优势是减少换行，尤其在 TypeScript 泛型和 MUI sx prop 场景中；劣势是在小屏幕或分屏编辑时可能需要水平滚动。

## 延伸学习

- [ESLint 官方文档](https://eslint.org/docs/latest/) -- 规则参考和配置指南
- [Prettier 官方文档](https://prettier.io/docs/en/) -- 配置选项和编辑器集成
- [typescript-eslint 官方文档](https://typescript-eslint.io/) -- TypeScript 专用规则和类型感知 lint
- [Husky 官方文档](https://typicode.github.io/husky/) -- Git hooks 管理
- [lint-staged 官方文档](https://github.com/lint-staged/lint-staged) -- 暂存区增量检查

## 关联技术

- [TypeScript](typescript.md) -- `@typescript-eslint` 依赖 TypeScript 编译器进行类型感知分析
- [Vite](vite.md) -- 构建工具链的一部分，生产构建时配合 Babel 插件移除测试属性
- [React](../frontend/react.md) -- `eslint-config-react-app` 预设提供 React 专用的 lint 规则
