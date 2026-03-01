# Framer Motion

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.framer.com/motion/ |
| 官方文档 | https://www.framer.com/motion/introduction/ |
| GitHub | https://github.com/framer/motion |
| 项目中的版本 | ^11.11.9 |
| 所属层级 | 前端 |
| 许可证 | MIT |

## 是什么？

Framer Motion 是 React 声明式动画库，提供简洁的 API 实现复杂的 UI 动画。核心特点：
- **声明式动画**：通过 `animate`、`initial`、`exit` 等 prop 描述动画状态，而非命令式操作
- **物理弹簧模型**：内置 spring 物理引擎，动画效果自然流畅
- **手势支持**：`whileHover`、`whileTap`、`whileDrag` 等手势 prop 直接附加到组件

## 为什么选它？

1. **React 原生集成**：组件直接替换 HTML 元素（`<motion.div>`），无需额外 ref 或命令式 API
2. **动画复杂度**：spring 物理模型、布局动画、拖拽手势等能力，CSS 动画难以实现
3. **开发体验**：API 直观声明式，学习曲线远低于 GSAP 等命令式动画库

| 特性 | Framer Motion | react-spring | CSS Animations | GSAP |
|------|--------------|--------------|----------------|------|
| 范式 | 声明式 prop | Hook 驱动 | 关键帧 | 命令式 |
| 物理模型 | Spring (内置) | Spring (内置) | 无 | 无 (需插件) |
| 手势支持 | 原生 | 无 | 无 | 无 |
| 布局动画 | layoutId | 无 | 无 | Flip |
| 退出动画 | AnimatePresence | 需手动 | 需手动 | 需手动 |
| Bundle Size | ~32KB | ~20KB | 0 | ~28KB |
| 本项目角色 | UI 微交互 | 备选 (已引入) | 基础动画 | 3D/复杂动画 |

> 注意：项目同时引入了 `@react-spring/web` ^10.0.1 和 `gsap` ^3.13.0，三种动画方案各有侧重。Framer Motion 用于组件级微交互，GSAP 用于复杂时间线动画 [推断]，react-spring 作为备选方案。

## 在项目中怎么用的？

### 使用场景 1：ShinyButton 闪光按钮动画

项目中 Framer Motion 最典型的应用是 `ShinyButton` 组件，实现光泽扫过效果：

```tsx
// components/ShinyButton/ShinyButton.tsx
import { motion, type AnimationProps, type TapHandlers } from 'framer-motion'

const animationProps: AnimationProps & TapHandlers = {
  initial: { '--x': '100%', scale: 0.85 },
  animate: { '--x': '-100%', scale: 1 },
  whileTap: { scale: 0.97 },                 // 点击时缩小反馈
  transition: {
    repeat: 1,
    repeatType: 'loop',
    repeatDelay: 2,
    type: 'spring',                            // 弹簧物理模型
    stiffness: 20,                             // 刚度
    damping: 15,                               // 阻尼
    mass: 2,                                   // 质量
    scale: {                                   // scale 独立过渡配置
      type: 'spring',
      stiffness: 200,
      damping: 7,
      mass: 0.5
    }
  }
}

const ShinyButton = ({ children, className, ...props }: ShinyButtonProps) => {
  return (
    <motion.button
      style={{ marginTop: '4px', backgroundColor: 'white' }}
      {...animationProps}
      {...props}
      className={cn(
        'relative rounded-lg px-6 py-2 font-medium backdrop-blur-xl',
        'transition-shadow duration-300 ease-in-out hover:shadow',
        className
      )}
    >
      <span className="relative block size-full text-sm tracking-wide text-[rgb(0,0,0,65%)]"
        style={{
          maskImage: 'linear-gradient(-75deg, hsl(var(--primary)) calc(var(--x) + 20%), ...)'
        }}
      >
        {children}
      </span>
    </motion.button>
  )
}
```

这个组件展示了 Framer Motion 的核心模式：
- **CSS 变量动画**：`--x` 从 `100%` 到 `-100%` 驱动 mask-image 位移，实现光泽扫过效果
- **Spring 物理**：`stiffness: 20, damping: 15, mass: 2` 创造慢速弹性进入效果
- **交互反馈**：`whileTap: { scale: 0.97 }` 提供即时的点击缩放反馈
- **复合过渡**：`scale` 属性使用独立的 spring 配置，与位移动画参数不同

### 使用场景 2：教育 UI 中的微交互 [推断]

基于 Framer Motion 的声明式 API，教育平台中适合的动画场景包括：

```tsx
// 典型模式：进入/退出动画
<AnimatePresence>
  {isVisible && (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
    >
      <LessonCard />
    </motion.div>
  )}
</AnimatePresence>

// 典型模式：列表项交错动画
{items.map((item, i) => (
  <motion.div
    key={item.id}
    initial={{ opacity: 0, x: -20 }}
    animate={{ opacity: 1, x: 0 }}
    transition={{ delay: i * 0.1 }}
  />
))}
```

## 关键概念

1. **motion 组件**：`motion.div`、`motion.button` 等是原生 HTML 元素的增强版本，支持动画 prop
2. **Spring 物理参数**：`stiffness`（刚度，越大越快），`damping`（阻尼，越大越少振荡），`mass`（质量，越大越慢）
3. **CSS 变量动画**：Framer Motion 可以动画化 CSS 自定义属性（`--x`），用于驱动 gradient、mask 等纯 CSS 效果
4. **AnimatePresence**：管理子组件的退出动画——React 中组件卸载默认会立即消失，AnimatePresence 让退出时也有过渡效果
5. **whileTap / whileHover**：手势 prop 直接声明交互状态的样式，无需 event handler + state 管理

## 踩坑与经验

1. **Bundle Size 考量**：Framer Motion ~32KB (gzipped ~12KB)，对于仅使用少量动画的项目来说体积偏大。项目中同时引入了 `gsap` 和 `react-spring`，需评估是否可统一为单一方案
2. **与 Tailwind 协作**：`motion.div` 的 `className` 可正常使用 Tailwind 类，但 `animate` prop 中的样式会覆盖 Tailwind 的同名属性
3. **Server Component 兼容**：Framer Motion 需要客户端运行时，如果未来迁移到 Next.js/RSC 架构，需要在使用 motion 组件的文件添加 `'use client'` 指令
4. **Spring vs Tween**：默认使用 spring 过渡，如需精确的持续时间控制（如跟随音频节奏），应显式使用 `type: 'tween'` + `duration`

## 延伸学习

- [Framer Motion 官方文档](https://www.framer.com/motion/)
- [Spring 物理动画原理](https://www.framer.com/motion/transition/#spring)
- [AnimatePresence 详解](https://www.framer.com/motion/animate-presence/)
- [Framer Motion + Tailwind 最佳实践](https://www.framer.com/motion/component/#styling)

## 关联技术
- [React](./react.md) — 框架基础
- [Material UI](./material-ui.md) — MUI 的 Transition 组件与 Framer Motion 互补
