# i18next

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [i18next.com](https://www.i18next.com) |
| 官方文档 | [i18next.com/overview](https://www.i18next.com/overview/getting-started) |
| GitHub | [i18next/i18next](https://github.com/i18next/i18next) |
| 项目中的版本 | ^21.6.14 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

i18next 是项目的国际化（i18n）核心框架，为 KYC 合规平台提供多语言支持能力。项目目前支持 7 种语言，采用 HTTP 后端按需加载翻译文件，并具备浏览器语言自动检测功能。项目中使用了以下相关包：

- **i18next ^21.6.14** -- 国际化核心引擎，提供翻译查找、插值、命名空间等基础能力
- **react-i18next ^11.16.2** -- React 绑定层，通过 Hooks 和高阶组件将翻译能力注入 React 组件树
- **i18next-http-backend ^1.4.0** -- HTTP 后端插件，支持从服务器按需加载翻译 JSON 文件
- **i18next-browser-languagedetector ^6.1.4** -- 浏览器语言检测插件，自动识别用户首选语言

## 为什么选它？

- **生态成熟度最高**：i18next 是 JavaScript 生态中历史最悠久、使用最广泛的国际化框架，社区活跃，插件丰富
- **按需加载翻译文件**：通过 HTTP backend 插件实现翻译文件的懒加载，避免首屏加载全部语言包，对包含 7 种语言的 KYC 平台尤为重要
- **浏览器语言自动检测**：自动识别用户的浏览器语言偏好，为全球化的合规审查人员提供零配置的本地化体验
- **运行时语言切换**：支持在不刷新页面的前提下切换语言，保持 KYC 案件审查的工作流连续性

### 与备选方案对比

| 维度 | i18next | react-intl | LinguiJS |
|------|---------|-----------|----------|
| 框架依赖 | 框架无关 | 仅 React | 框架无关 |
| 插件生态 | 丰富（后端加载、语言检测等） | 有限 | 中等 |
| 翻译文件懒加载 | 原生支持 | 需自行实现 | 支持 |
| 运行时切换 | 无刷新切换 | 需重新挂载 | 无刷新切换 |
| 学习曲线 | 中等 | 较低 | 中等 |

> 选择 i18next 的核心原因：插件化架构灵活，HTTP 后端加载与浏览器语言检测开箱即用，能够满足 KYC 平台多语言、多地区部署的复杂国际化需求。

## 在项目中怎么用的？

### 使用场景 1：初始化配置

项目在 `src/utils/i18n.ts` 中完成 i18next 的初始化，串联三个核心插件形成完整的国际化管道：

```typescript
// src/utils/i18n.ts
i18n
  .use(languageDetector)       // 1. 浏览器语言检测
  .use(Backend)                // 2. HTTP 后端加载翻译文件
  .use(initReactI18next)       // 3. 注入 React 绑定
  .init({
    fallbackLng: 'en',
    backend: {
      loadPath: '/reactapp/locales/{{lng}}/{{ns}}.json'
    },
    interpolation: { escapeValue: false }  // React 已自带 XSS 防护
  })
```

`loadPath` 中的 `{{lng}}` 和 `{{ns}}` 是 i18next 的占位符模板，运行时会被替换为当前语言代码和命名空间名称。`escapeValue` 设为 `false` 是因为 React 本身已对渲染内容进行转义，无需 i18next 重复处理。

### 使用场景 2：支持的语言

项目覆盖 7 种语言，满足 KYC 平台在全球多地区的部署需求：

| 代码 | 名称 | 别名映射 | 典型使用地区 |
|------|------|---------|------------|
| en | English | en-GB | 英国、美国、澳大利亚 |
| es | Espanol | es-ES | 西班牙、拉丁美洲 |
| fr | Francais | fr-FR | 法国、比利时 |
| de | Deutsch | de-DE | 德国、奥地利 |
| jp | 日本語 | ja-JP | 日本 |
| zh | 简体中文 | zh-Hans | 中国大陆 |
| zh-hk | 繁體中文 | zh-HK | 中国香港、中国台湾 |

别名映射确保浏览器返回的标准语言代码（如 `ja-JP`）能正确匹配项目中的翻译文件目录（如 `jp`）。

### 使用场景 3：语言检测优先级

`i18next-browser-languagedetector` 按以下顺序检测用户语言，第一个命中的结果即为当前语言：

1. **localStorage**：读取 `LANGUAGE_CODE` 键值，用户手动切换语言后会写入此处
2. **navigator**：读取 `navigator.language`，获取浏览器的默认语言设置
3. **Fallback**：以上均未命中时回退到 `en`（英语）

这一优先级设计确保用户的语言偏好在会话间持久化（通过 localStorage），同时对新用户提供合理的默认体验。

### 使用场景 4：翻译弹窗与全局翻译开关

项目实现了一套翻译控制机制，允许合规审查员在原文与翻译文本之间切换：

- **`isTranslationOn`**：存储在 Redux app slice 中的全局开关，控制是否启用翻译功能
- **`showOriginalLanguage`**：控制当前显示原文还是翻译后文本的切换状态
- **`TranslationPopup`** 组件：提供翻译状态的可视化控制界面
- **localStorage 持久化**：翻译偏好写入 localStorage，确保页面刷新后状态不丢失

这一机制在 KYC 场景中尤为重要 -- 审查员可能需要查看客户提交材料的原始语言，同时参考翻译版本进行合规判断。

## 关键概念

### 概念 1：命名空间 (Namespace)

命名空间是 i18next 组织翻译文件的核心机制。每个命名空间对应一个独立的 JSON 文件，通过 HTTP backend 按需加载。例如 `common.json` 包含全局通用翻译，`dashboard.json` 包含仪表盘专用翻译。这种拆分策略避免了单个翻译文件过大，同时实现了翻译资源的按需加载。

### 概念 2：useTranslation Hook

`react-i18next` 提供的核心 Hook，在函数式组件中获取翻译函数 `t` 和 i18n 实例：

```tsx
const { t, i18n } = useTranslation()
// 基本用法
<span>{t('welcome_message')}</span>
// 切换语言
i18n.changeLanguage('zh')
```

### 概念 3：插值 (Interpolation)

i18next 支持在翻译字符串中嵌入动态变量，运行时替换为实际值：

```typescript
// 翻译文件: { "greeting": "Hello, {{name}}" }
t('greeting', { name: 'John' })  // => "Hello, John"
```

这在 KYC 场景中广泛使用，例如在案件通知中插入案件编号、客户名称等动态信息。

## 踩坑与经验

- **翻译文件路径与 Vite base URL 对齐**：`loadPath` 中的 `/reactapp/` 前缀必须与 Vite 配置中的 `base` 选项一致，否则翻译文件会 404。部署环境变更时需同步检查两处配置。

- **语言代码映射不一致**：项目使用 `jp` 表示日语，而浏览器标准返回 `ja-JP`。这类非标准代码需要在 languageDetector 的配置中显式建立映射关系，否则自动检测会失效。

- **全局翻译开关的跨组件状态管理**：翻译开关状态存储在 Redux 中，任何依赖翻译状态的组件都需要正确订阅 store。初期曾出现部分组件未响应翻译切换的问题，根因是缺少对 `isTranslationOn` 的 selector 订阅。

- **首屏加载时的翻译闪烁**：HTTP 后端异步加载翻译文件时，组件可能短暂显示翻译 key 而非翻译文本。解决方案是在 `Suspense` 中包裹依赖翻译的组件，配合 `react-i18next` 的 `useSuspense` 选项控制加载行为。

## 延伸学习

- [i18next 官方文档](https://www.i18next.com)
- [react-i18next 使用指南](https://react.i18next.com)
- [i18next 最佳实践](https://www.i18next.com/principles/best-practices)
- [i18next 插值详解](https://www.i18next.com/translation-function/interpolation)

## 关联技术

- [-> React](react.md) -- i18next 的宿主框架，通过 react-i18next 集成
- [-> Redux Toolkit](redux-toolkit.md) -- 管理全局翻译开关状态
- [-> Vite](../devops/vite.md) -- 构建工具，翻译文件路径需与 base URL 对齐
