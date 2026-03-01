# Design Spec: EdTech AI Portfolio Showcase SPA (CN)

> 本文档定义了 Portfolio Showcase 单页应用的完整设计规格。

---

## 1. 目标与定位

- **用途**: 面试/求职场景的技术能力展示页
- **受众**: 招聘经理和技术面试官
- **核心信息**: 展示 Bruce Chi 在 AI 教育平台中的全栈架构能力和技术领导力
- **风格**: Glassmorphism + Light Minimalist，参考 ashbyhq.com 的现代 SaaS 风格

## 2. 设计系统

### 配色方案

| 用途 | 色值 | 说明 |
|------|------|------|
| Primary | `#6366F1` (Indigo-500) | 主色调，标题、链接、重点元素 |
| Secondary | `#818CF8` (Indigo-400) | 辅助色，次级按钮、hover 态 |
| CTA | `#10B981` (Emerald-500) | 行动号召按钮、成功指标 |
| Background | `#F5F3FF` (Violet-50) | 页面底色，淡紫调 |
| Text Primary | `#1E1B4B` (Indigo-950) | 主文字色，深色高对比 |
| Text Muted | `#475569` (Slate-600) | 辅助文字 |
| Glass BG | `rgba(255, 255, 255, 0.70)` | Glassmorphism 卡片背景 |
| Glass Border | `rgba(255, 255, 255, 0.30)` | Glassmorphism 边框 |

### 字体

| 用途 | 字体 | 风格 |
|------|------|------|
| 标题 | Space Grotesk (400-700) | 科技感、创新、现代 |
| 正文 | DM Sans (400-700) | 高可读性、专业 |

Google Fonts 引入:
```
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
```

### 圆角与阴影

- Cards: `border-radius: 16px`
- Buttons: `border-radius: 12px`
- Modals: `border-radius: 20px`
- Shadow (default): `0 4px 6px -1px rgba(0,0,0,0.07), 0 2px 4px -1px rgba(0,0,0,0.04)`
- Shadow (hover): `0 10px 15px -3px rgba(0,0,0,0.08), 0 4px 6px -2px rgba(0,0,0,0.04)`

### Glassmorphism 效果

```css
.glass-card {
  background: rgba(255, 255, 255, 0.70);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.30);
  border-radius: 16px;
}
```

### 图标

- 图标库: Lucide Icons (SVG inline)
- 禁止使用 emoji 作为 UI 图标
- 统一尺寸: 24x24 (w-6 h-6)

## 3. 页面结构

### Section 1: Hero

- 大标题: "Full-Stack AI Platform Architecture"
- 副标题: "A technical showcase by Bruce Chi"
- 技术标签云: TypeScript, Node.js, React, GraphQL, AI Orchestration, SSE, Browser Extension
- 底部滚动引导箭头动画

### Section 2: Project Overview

- 一句话项目描述（脱敏处理）
- 4 个 glassmorphism 数据卡片:
  - 7 Modules (monorepo)
  - 4+ AI Providers (orchestration)
  - 10+ LMS Integrations
  - 50% DX Improvement
- 6 个核心能力图标网格

### Section 3: Architecture Diagram (Interactive)

- HTML/CSS 构建的可交互架构图
- 7 个模块块，分组: Frontend | Backend | AI | Extensions | Async
- 模块间用 CSS 连线表示关系
- 点击模块 → glassmorphism modal 弹出:
  - 模块名 + 职责
  - 核心技术栈标签
  - 个人关键贡献

### Section 4: Technical Deep Dives

3 张 glassmorphism 卡片:
1. **SSE Streaming AI Pipeline** — 问题 → 方案 → 结果
2. **Browser Extension DOM Injection** — 问题 → 方案 → 结果
3. **Multi-Provider AI Orchestration** — 问题 → 方案 → 结果

### Section 5: Technology Stack

分类网格展示:
- Backend: Node.js, Express, GraphQL, Redis, Elasticsearch, BullMQ
- Frontend: React, TypeScript, Vite, Apollo Client
- AI: OpenAI, Anthropic, AWS Bedrock, Google GenAI
- Extension: Preact, MutationObserver, Runtime Messaging
- DevOps: Yarn 4, ESLint, Husky, GraphQL Codegen

### Section 6: My Role & Impact

- 定位描述: "Foundational Technical Owner"
- 3-4 条核心架构决策
- 量化指标: TTFB <200ms, 98%+ injection rate, 80% fewer disconnections
- Highlight quote 块

### Section 7: Footer

- "Built by Bruce Chi"
- 联系方式 / 链接
- 展示用途标注

## 4. 交互行为

### 滚动触发动画

- IntersectionObserver 监听每个 section
- 进入视口时: `opacity: 0 → 1`, `translateY(20px → 0)`, `300ms ease-out`
- `prefers-reduced-motion` 下禁用动画

### 架构图交互

- Hover: 模块块轻微上浮 + 阴影加深
- Click: 弹出 glassmorphism modal
- Modal 关闭: ESC 键 / 点击遮罩层
- 遮罩: `background: rgba(0, 0, 0, 0.3)`, `backdrop-filter: blur(4px)`

### 导航

- 顶部浮动导航栏 (sticky)
- `top: 16px`, glass 效果
- 滚动时自动高亮当前 section
- 点击导航项: `scroll-behavior: smooth`

### 响应式断点

| 断点 | 布局 |
|------|------|
| 375px (Mobile) | 单列, 导航收起为汉堡菜单 |
| 768px (Tablet) | 两列网格 |
| 1024px (Desktop) | 完整布局 |
| 1440px (Large) | max-width 1200px 居中 |

## 5. 技术实现

- 单个 HTML 文件, 内联 CSS + JS
- Tailwind CSS CDN
- Google Fonts CDN (Space Grotesk + DM Sans)
- Lucide Icons CDN
- 纯 Vanilla JS, 无框架依赖
- 架构图: HTML/CSS (flexbox + CSS 连线), 非外部图片

## 6. 脱敏规则

| 原始 | 替换为 |
|------|--------|
| Colleague / Colleague Core | [EdTech Platform] |
| Hensun Innovation LLC | [Company] |
| 具体 LMS 名称 (Canvas 等) | "3rd-party LMS platforms" |

## 7. 质量检查清单

### 视觉
- [ ] 无 emoji 作为图标 (使用 SVG)
- [ ] 图标来自统一图标集 (Lucide)
- [ ] Hover 状态不导致布局位移
- [ ] Light mode 文字对比度 >= 4.5:1

### 交互
- [ ] 所有可点击元素有 `cursor-pointer`
- [ ] 过渡动画 150-300ms
- [ ] 键盘可见的焦点状态
- [ ] 支持 `prefers-reduced-motion`

### 布局
- [ ] 浮动导航有边距 (不贴顶)
- [ ] 内容不被固定导航遮挡
- [ ] 四个断点均可响应
- [ ] 移动端无水平滚动
