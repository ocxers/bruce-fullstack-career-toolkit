# Formik + Yup

## 基本信息

| 属性 | 值 |
|------|-----|
| Formik 官方文档 | [formik.org](https://formik.org) |
| Yup 官方文档 | [github.com/jquense/yup](https://github.com/jquense/yup) |
| Formik GitHub | [jaredpalmer/formik](https://github.com/jaredpalmer/formik) |
| Formik 版本 | ^2.4.3 |
| Yup 版本 | ^0.32.11 |
| 所属层级 | 前端 |
| 许可证 | MIT (both) |

## 是什么？

Formik 是 React 生态中成熟的表单状态管理库，负责处理表单的值（values）、错误（errors）、触碰状态（touched）和提交（submit）。Yup 是基于 schema 的声明式验证库，通过链式 API 定义数据校验规则。两者协同驱动 KYC 平台中所有复杂业务表单。Formik 原生支持 `validationSchema` 属性，直接传入 Yup schema 即可完成表单级验证。

## 为什么选它？

- **减少样板代码**：Formik 将 `onChange`、`onBlur`、`onSubmit` 和验证逻辑抽象为声明式 API
- **Schema 复用性强**：Yup 验证规则独立定义，可跨表单复用，对合规类系统尤为重要
- **国际化友好**：Yup 错误消息支持模板字符串和自定义函数，便于接入多语言方案
- **MUI 集成成熟**：项目中的 StyledDatePicker、StyledSelect 等封装组件均基于 Formik + MUI 方案

### 与备选方案对比

| 维度 | Formik + Yup | React Hook Form + Zod | 原生 React 状态管理 |
|------|-------------|----------------------|-------------------|
| 状态管理 | 受控组件，集中式 state | 非受控组件，ref 驱动 | 手动 useState |
| 验证方式 | Yup schema 声明式 | Zod schema 声明式 | 手动编写校验函数 |
| 渲染性能 | 每次变更触发重渲染 | 局部渲染，性能更优 | 取决于实现 |
| 包体积 | ~45KB | ~25KB | 0KB |
| TypeScript | 需手动类型声明 | Zod 自动推断 | 手动类型声明 |

> 项目选择 Formik + Yup 的核心原因：项目启动时 Formik 是 React 表单管理的事实标准，且团队已积累了丰富的使用经验。虽然 React Hook Form 在性能上更优，但迁移成本高于收益。

## 在项目中怎么用的？

### 使用场景 1：案件创建表单

案件创建经历 `INITIAL -> GET_ENTITIES -> VALIDATE -> CONFIRMATION -> CREATE` 五个阶段。Formik 在各步骤间维护表单状态，每个步骤对应独立的 Yup schema：

```tsx
const formik = useFormik({
  initialValues: { caseType: '', entityName: '', jurisdiction: '', riskLevel: '' },
  validationSchema: yup.object({
    caseType: yup.string().required('Case type is required'),
    entityName: yup.string().required('Entity name is required'),
    jurisdiction: yup.string().required('Jurisdiction is required'),
    riskLevel: yup.string().oneOf(['low', 'medium', 'high']),
  }),
  onSubmit: (values) => handleCaseCreation(values),
})
```

### 使用场景 2：上传门户配置

上传门户配置表单包含文件类型、大小限制等复杂验证。Yup 的条件验证（`when`）在此场景中发挥关键作用：

```typescript
const uploadPortalSchema = yup.object({
  portalName: yup.string().required().max(100),
  allowedFileTypes: yup.array().of(yup.string()).min(1, 'Select at least one file type'),
  maxFileSize: yup.number().positive().max(50, 'Max 50MB'),
  isRequired: yup.boolean(),
  expirationDate: yup.date().when('isRequired', {
    is: true,
    then: (schema) => schema.required('Expiration date is required for mandatory uploads'),
  }),
})
```

### 使用场景 3：旅程配置（Journey Builder）

旅程构建器允许配置 KYC 验证步骤，每个步骤拥有独立的 schema。Formik 的嵌套对象与 Yup 的 `array().of()` 配合管理复杂结构：

```typescript
const journeyStepSchema = yup.object({
  stepName: yup.string().required(),
  verificationType: yup.string().oneOf(['identity', 'address', 'aml', 'pep']).required(),
  config: yup.object({ timeout: yup.number().positive().default(30) }),
})
const journeySchema = yup.object({
  journeyName: yup.string().required(),
  steps: yup.array().of(journeyStepSchema).min(1, 'At least one step is required'),
})
```

### 使用场景 4：与 MUI 集成

项目在 `src/components/` 下封装了自定义包装组件，将 Formik 字段状态与 MUI 视觉反馈桥接：

```tsx
const StyledDatePicker = ({ name, label, ...props }) => {
  const [field, meta, helpers] = useField(name)

  return (
    <DatePicker
      label={label}
      value={field.value}
      onChange={(date) => helpers.setValue(date)}
      slotProps={{
        textField: {
          error: meta.touched && Boolean(meta.error),
          helperText: meta.touched && meta.error,
          onBlur: field.onBlur,
        },
      }}
      {...props}
    />
  )
}
```

## 关键概念

### 概念 1：useFormik Hook

`useFormik` 是 Formik 的核心 Hook，返回 `values`、`errors`、`touched`、`handleChange`、`handleBlur`、`handleSubmit` 等属性。通过 `FormikProvider` 将实例注入组件树，子组件可通过 `useFormikContext` 访问表单状态。

### 概念 2：Yup Schema 声明式验证

Yup 通过链式 API 构建规则：`yup.string().required().min(2).max(100)`。通过 Formik 的 `validationSchema` 属性绑定后，Formik 在 `onBlur` 或 `onChange` 时自动调用 Yup 验证并将错误映射到对应字段。

### 概念 3：Field-Level 验证与条件校验

对于复杂的条件验证场景（如某字段的必填性取决于另一字段的值），Yup 提供 `when` 方法实现声明式条件校验。此外，Formik 支持 `validate` 属性进行 Field-Level 验证，适用于需要异步校验（如检查用户名唯一性）或无法用 Yup schema 表达的特殊逻辑。

### 概念 4：表单提交流程

提交生命周期：点击提交 -> 标记所有字段 touched -> Yup 验证 -> 通过则调用 `onSubmit` -> `isSubmitting` 禁用重复提交。`dirty` 属性追踪未保存修改，配合路由守卫可弹出离开确认对话框。

## 踩坑与经验

- **Yup 0.32.x 与 1.x 的 API 差异**：项目使用 ^0.32.11，`when` 方法签名与 1.x 不同（0.32.x 接收对象，1.x 接收函数）。查阅文档时务必确认版本，统一使用 0.32.x 风格。

- **嵌套 initialValues 结构**：`initialValues` 必须与 Yup schema 结构完全匹配，缺少嵌套层级会导致运行时错误。解决方案：确保嵌套对象初始化为 `{}`，数组初始化为 `[]`。

- **MUI onBlur 丢失**：MUI 的 Autocomplete、DatePicker 不会自动传递 `onBlur` 给 Formik，导致 `touched` 状态异常。解决方案：在封装组件中手动绑定 `field.onBlur` 或调用 `helpers.setTouched(true)`。

- **大型表单性能**：受控组件模式下，20+ 字段的表单每次变更触发全量重渲染。解决方案：`React.memo` + `useField` 实现字段级隔离渲染。

## 延伸学习

- [Formik 官方教程](https://formik.org/docs/tutorial)
- [Yup 验证 API 参考](https://github.com/jquense/yup#api)
- [Formik + MUI 集成示例](https://formik.org/docs/examples/with-material-ui)
- [Formik 性能优化指南](https://formik.org/docs/guides/validation)

## 关联技术

- [React](react.md) -- 宿主框架，提供 Hooks 和组件模型
- [MUI](mui.md) -- UI 组件库，通过封装组件与 Formik 集成
- [Redux Toolkit](redux-toolkit.md) -- 全局状态管理，表单提交后触发 RTK Query 请求
- [TypeScript](../devops/typescript.md) -- 类型系统，为表单值和验证 schema 提供类型安全
