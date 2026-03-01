# TypeScript

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [typescriptlang.org](https://www.typescriptlang.org) |
| 官方文档 | [typescriptlang.org/docs](https://www.typescriptlang.org/docs/) |
| GitHub | [microsoft/TypeScript](https://github.com/microsoft/TypeScript) |
| 项目中的版本 | ^5.8.4 |
| 所属层级 | DevOps / 开发语言 |
| 许可证 | Apache-2.0 |

## 是什么？

TypeScript 5.8，启用 strict 模式。整个项目代码库均使用 TypeScript 编写，为 KYC 合规平台前端提供完整的静态类型检查能力。

## 为什么选它？

- **编译期类型安全**：在代码运行前捕获类型错误，对金融合规类系统尤为关键
- **优秀的 IDE 支持**：自动补全、重构、跳转定义等功能显著提升开发效率
- **RTK Query 类型安全 API 层的基础**：泛型系统驱动端到端类型安全的接口调用
- **大型代码库的企业级标准**：团队协作中提供明确的接口契约，降低沟通成本

## 在项目中怎么用的？

### 使用场景 1：编译配置

`tsconfig.json` 定义了项目级别的 TypeScript 编译选项：

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "jsx": "react-jsx",
    "allowJs": true,
    "skipLibCheck": true,
    "paths": { "src/*": ["./src/*"] }
  }
}
```

关键配置说明：

- `target: "ES2020"` -- 输出目标为 ES2020，支持 optional chaining、nullish coalescing 等语法
- `moduleResolution: "bundler"` -- 与 Vite 的模块解析策略对齐
- `strict: true` -- 开启全部严格检查，禁止隐式 any
- `jsx: "react-jsx"` -- 使用 React 17+ 的自动 JSX 转换，无需手动 `import React`

### 使用场景 2：业务类型定义

项目在 `src/typings/` 目录下维护了丰富的业务类型体系，覆盖 KYC 核心领域模型：

| 文件 | 核心类型 | 业务含义 |
|------|----------|----------|
| `case.ts` | `ICase`, `ISearchCaseStatus`, `ICreateCaseStep` | 案件生命周期 |
| `caseDetails.ts` | `IEntityCaseDetail`, `IIndividualCaseDetail` | 企业/个人案件详情 |
| `aml.ts` | `IAmlCase`, `IAmlCaseDetails` | 反洗钱检查 |
| `app.ts` | `IUserProfile`, `IMenuPayload`, `IGlobalLoading` | 应用全局状态 |
| `user.ts` | `IUser`, `IAssignee` | 用户与分配人 |
| `country.ts` | `ICountryV2`, `INationality` | 国家与国籍数据 |
| `journey.ts` | `IJourney`, `IDefaultJourney` | KYC 审查流程 |
| `table.ts` | 表格配置类型 | 数据表格通用配置 |
| `integrations.ts` | 第三方集成类型 | 外部服务对接 |
| `casePermission.ts` | 权限相关类型 | 案件操作权限控制 |
| `docusign.ts` | DocuSign 集成类型 | 电子签名集成 |

### 使用场景 3：Redux 类型安全

通过类型推导实现 Redux 全链路类型安全：

```typescript
// 从 store 推导根状态类型和 dispatch 类型
export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch

// 封装类型安全的 hooks，替代原生 useDispatch/useSelector
export const useAppDispatch = () => useDispatch<AppDispatch>()
export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector
```

这种模式确保了从 store 定义到组件消费的完整类型链路，任何 state 结构变更都会在编译期暴露所有受影响的组件。

## 关键概念

### 概念 1：严格模式

`strict: true` 是一个总开关，等价于同时启用以下检查：

- `strictNullChecks` -- 空值必须显式处理，避免运行时 `Cannot read property of undefined`
- `noImplicitAny` -- 禁止隐式 any，所有变量和参数必须有明确类型
- `strictFunctionTypes` -- 函数参数采用逆变检查，确保回调类型安全
- `strictPropertyInitialization` -- class 属性必须在构造函数中初始化

对 KYC 合规系统而言，严格模式能从根本上减少因类型疏忽导致的数据处理错误。

### 概念 2：路径别名

`src/*` 路径别名消除了相对路径的层级嵌套问题：

```typescript
// 使用路径别名（推荐）
import { formatDate } from 'src/utils/date'

// 相对路径（避免）
import { formatDate } from '../../../utils/date'
```

路径别名需要在 `tsconfig.json` 和 Vite 配置中同步定义才能生效。

### 概念 3：接口 vs 类型

项目采用统一的命名约定区分用途：

- **Interface（`IXxx` 命名）**：用于数据模型定义，如 `ICase`、`IUser`，支持声明合并
- **Type（无前缀）**：用于联合类型、交叉类型和工具类型，如 `type Status = 'active' | 'closed'`

`IXxx` 前缀是团队约定而非 TypeScript 官方推荐风格，但在大型代码库中有助于快速区分接口与类。

### 概念 4：泛型在 RTK Query 中的应用

泛型系统为 RTK Query 的 API 端点提供端到端类型安全：

```typescript
// 泛型参数分别指定返回类型和请求参数类型
getCaseById: builder.query<ICase, string>({
  query: (caseId) => `/cases/${caseId}`,
})
```

调用方自动获得正确的返回类型推导，无需手动类型断言。

## 踩坑与经验

- **`allowJs: true`** -- 允许 TypeScript 和 JavaScript 文件共存，支持渐进式迁移策略。项目中仍存在少量 `.js` 文件，后续可逐步转换
- **`skipLibCheck: true`** -- 跳过 `.d.ts` 文件的类型检查，显著加快编译速度。代价是可能漏掉第三方库类型定义中的冲突
- **`moduleResolution: "bundler"`** -- TypeScript 5.0 引入的模块解析模式，与 Vite 的解析策略完全对齐，解决了早期 `node` 模式下的路径解析不一致问题
- **`IXxx` 命名约定** -- 团队约定优先于社区风格指南。保持内部一致性比遵循外部规范更重要，但需在 onboarding 文档中明确说明
- **类型导出管理** -- 集中在 `src/typings/` 目录维护类型定义，避免类型散落在各业务模块中，降低循环依赖的风险

## 延伸学习

- [TypeScript 手册](https://www.typescriptlang.org/docs/handbook/) -- 官方教程，涵盖基础到高级用法
- [TypeScript 5.0 新特性](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-0.html) -- 了解 decorators、const type parameters 等新增能力
- [React + TypeScript 速查表](https://react-typescript-cheatsheet.netlify.app/) -- React 项目中常见的 TypeScript 模式与最佳实践

## 关联技术

- [Vite](vite.md) -- 构建工具，与 TypeScript 的 `bundler` 模块解析模式配合使用
- [ESLint + Prettier](eslint-prettier.md) -- 代码规范工具，配合 `@typescript-eslint` 插件进行类型感知的静态分析
- [React](../frontend/react.md) -- UI 框架，TypeScript 提供 JSX 类型检查和组件 props 类型推导
- [Redux Toolkit](../frontend/redux-toolkit.md) -- 状态管理，依赖 TypeScript 泛型实现类型安全的 store 和 API 层
