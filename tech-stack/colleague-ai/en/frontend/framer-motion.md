# Framer Motion

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://www.framer.com/motion/ |
| Documentation | https://www.framer.com/motion/introduction/ |
| GitHub | https://github.com/framer/motion |
| Version in Project | ^11.11.9 |
| Layer | Frontend |
| License | MIT |

## What Is It?

Framer Motion is a declarative animation library for React that provides a concise API for implementing complex UI animations. Core features:
- **Declarative Animations**: Describes animation states via `animate`, `initial`, `exit` props, rather than imperative operations
- **Physics-Based Spring Model**: Built-in spring physics engine for natural, fluid animation effects
- **Gesture Support**: Gesture props like `whileHover`, `whileTap`, `whileDrag` attach directly to components

## Why Was It Chosen?

1. **Native React Integration**: Components directly replace HTML elements (`<motion.div>`), requiring no additional refs or imperative APIs
2. **Animation Complexity**: Spring physics models, layout animations, drag gestures, and other capabilities that CSS animations struggle to achieve
3. **Developer Experience**: The intuitive declarative API has a significantly lower learning curve than imperative animation libraries like GSAP

| Feature | Framer Motion | react-spring | CSS Animations | GSAP |
|------|--------------|--------------|----------------|------|
| Paradigm | Declarative props | Hook-driven | Keyframes | Imperative |
| Physics Model | Spring (built-in) | Spring (built-in) | None | None (requires plugin) |
| Gesture Support | Native | None | None | None |
| Layout Animation | layoutId | None | None | Flip |
| Exit Animation | AnimatePresence | Manual | Manual | Manual |
| Bundle Size | ~32KB | ~20KB | 0 | ~28KB |
| Role in This Project | UI micro-interactions | Alternative (already imported) | Basic animations | 3D/complex animations |

> Note: The project also imports `@react-spring/web` ^10.0.1 and `gsap` ^3.13.0 — three animation solutions, each with its own focus. Framer Motion is used for component-level micro-interactions, GSAP for complex timeline animations [Inferred], and react-spring as an alternative solution.

## How Is It Used in the Project?

### Use Case 1: ShinyButton Shimmer Animation

The most typical application of Framer Motion in the project is the `ShinyButton` component, which implements a gloss sweep effect:

```tsx
// components/ShinyButton/ShinyButton.tsx
import { motion, type AnimationProps, type TapHandlers } from 'framer-motion'

const animationProps: AnimationProps & TapHandlers = {
  initial: { '--x': '100%', scale: 0.85 },
  animate: { '--x': '-100%', scale: 1 },
  whileTap: { scale: 0.97 },                 // Shrink feedback on tap
  transition: {
    repeat: 1,
    repeatType: 'loop',
    repeatDelay: 2,
    type: 'spring',                            // Spring physics model
    stiffness: 20,                             // Stiffness
    damping: 15,                               // Damping
    mass: 2,                                   // Mass
    scale: {                                   // Independent transition config for scale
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

This component demonstrates core Framer Motion patterns:
- **CSS Variable Animation**: `--x` animates from `100%` to `-100%`, driving mask-image displacement to create the gloss sweep effect
- **Spring Physics**: `stiffness: 20, damping: 15, mass: 2` creates a slow elastic entrance effect
- **Interaction Feedback**: `whileTap: { scale: 0.97 }` provides immediate tap-to-shrink feedback
- **Compound Transitions**: The `scale` property uses an independent spring configuration, with different parameters from the displacement animation

### Use Case 2: Micro-interactions in Education UI [Inferred]

Based on Framer Motion's declarative API, suitable animation scenarios for the education platform include:

```tsx
// Typical pattern: Enter/exit animations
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

// Typical pattern: Staggered list item animations
{items.map((item, i) => (
  <motion.div
    key={item.id}
    initial={{ opacity: 0, x: -20 }}
    animate={{ opacity: 1, x: 0 }}
    transition={{ delay: i * 0.1 }}
  />
))}
```

## Key Concepts

1. **motion Components**: `motion.div`, `motion.button`, etc. are enhanced versions of native HTML elements that support animation props
2. **Spring Physics Parameters**: `stiffness` (the higher, the faster), `damping` (the higher, the less oscillation), `mass` (the higher, the slower)
3. **CSS Variable Animation**: Framer Motion can animate CSS custom properties (`--x`), used to drive gradient, mask, and other pure CSS effects
4. **AnimatePresence**: Manages exit animations for child components — by default in React, unmounting components disappear immediately; AnimatePresence enables transition effects on exit
5. **whileTap / whileHover**: Gesture props that declaratively define interaction state styles without needing event handlers + state management

## Pitfalls & Lessons Learned

1. **Bundle Size Consideration**: Framer Motion is ~32KB (gzipped ~12KB), which is relatively large for projects using only a few animations. The project also imports `gsap` and `react-spring` — consider whether consolidating to a single solution is feasible
2. **Working with Tailwind**: `motion.div`'s `className` works normally with Tailwind classes, but styles in the `animate` prop will override Tailwind properties of the same name
3. **Server Component Compatibility**: Framer Motion requires a client-side runtime; if migrating to a Next.js/RSC architecture in the future, files using motion components will need the `'use client'` directive
4. **Spring vs Tween**: Spring transitions are used by default; for precise duration control (e.g., syncing with audio rhythm), explicitly use `type: 'tween'` + `duration`

## Further Learning

- [Framer Motion Official Documentation](https://www.framer.com/motion/)
- [Spring Physics Animation Principles](https://www.framer.com/motion/transition/#spring)
- [AnimatePresence Explained](https://www.framer.com/motion/animate-presence/)
- [Framer Motion + Tailwind Best Practices](https://www.framer.com/motion/component/#styling)

## Related Technologies
- [React](./react.md) — Framework foundation
- [Material UI](./material-ui.md) — MUI's Transition components complement Framer Motion
