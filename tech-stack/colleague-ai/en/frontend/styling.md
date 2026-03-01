# Styling

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://tailwindcss.com / https://emotion.sh |
| Documentation | https://tailwindcss.com/docs / https://emotion.sh/docs/introduction |
| GitHub | https://github.com/tailwindlabs/tailwindcss / https://github.com/emotion-js/emotion |
| Version in Project | ^3.3.3 (tailwindcss), ^11.14.0 (@emotion/react), ^11.14.0 (@emotion/styled), ^0.7.1 (class-variance-authority) |
| Layer | Frontend |
| License | MIT |

## What Is It?

The project uses a **Tailwind CSS + Emotion** dual styling system, combined with the MUI theme system to form a three-layer styling architecture:

- **Tailwind CSS**: An atomic CSS utility class framework that writes styles directly in JSX via `className`, eliminating the need for separate CSS files
- **Emotion**: A CSS-in-JS library that writes styles in JavaScript via `styled()` and `css` functions, supporting dynamic theming and component-level encapsulation
- **Class Variance Authority (CVA)**: A utility library for managing component variants, combining with Tailwind to achieve type-safe style variants

## Why Was It Chosen?

The education platform frontend has two distinctly different styling needs:

1. **Layout and Spacing**: Numerous page-level layouts require rapid development — Tailwind CSS's atomic classes are the most efficient
2. **Component-Level Styles**: MUI component customization requires CSS-in-JS — Emotion integrates natively with MUI
3. **Variant Management**: Buttons, cards, and other components have multiple variants — CVA provides a type-safe variant API

| Feature | Tailwind CSS | Emotion (styled) | CSS Modules | styled-components |
|------|-------------|------------------|-------------|-------------------|
| Writing Approach | className atomic classes | JS objects/templates | .module.css files | JS templates |
| Runtime Overhead | Zero (compile-time) | Yes (runtime injection) | Zero (compile-time) | Yes (runtime injection) |
| Dynamic Styles | Limited (variants) | Full support | Limited | Full support |
| Theme Integration | CSS variables | Native Context | Manual | Native Context |
| MUI Compatibility | Coexistence | Native engine | Coexistence | Requires configuration |
| Role in This Project | Layout/spacing/editor UI | MUI customization/layout components | Not Used | Not Used |

## How Is It Used in the Project?

### Use Case 1: Tailwind CSS Configuration and CSS Variable System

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
        // CSS variable-driven semantic color system (shadcn/ui style)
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
        // Custom brand colors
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
  plugins: [require('tailwindcss-animate')]  // Animation plugin
}
```

Key design: A CSS variable (`hsl(var(--xxx))`) driven color system, consistent with the shadcn/ui style, facilitating theme switching.

### Use Case 2: Tailwind in Editor UI

The Plate Editor's UI layer makes extensive use of Tailwind + CVA:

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

The `cn()` utility function (based on `clsx` + `tailwind-merge`) handles conditional class name merging and Tailwind class name conflicts.

### Use Case 3: Emotion Styled Components with MUI Integration

Deep customization of MUI components is achieved through Emotion `styled()`:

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

### Use Case 4: MUI Global Theme Style Overrides

```typescript
// theming/index.ts — Component-level global overrides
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

## Key Concepts

1. **Three-Layer Styling Architecture**: Tailwind (atomic classes) -> Emotion (component encapsulation) -> MUI Theme (global overrides), with specificity increasing from bottom to top
2. **cn() Utility Function**: `clsx` ^2.0.0 + `tailwind-merge` ^1.14.0 combination that resolves Tailwind class name conflicts (e.g., `p-2` and `p-4` — only the latter is kept)
3. **CVA Variant Pattern**: `class-variance-authority` ^0.7.1 defines type-safe variants for components, e.g., `button({ variant: 'primary', size: 'lg' })`
4. **CSS Variables + HSL**: Colors are defined as CSS variables in HSL format, supporting runtime theme switching without recompiling Tailwind
5. **tailwindcss-animate**: The animation plugin provides `animate-in`, `animate-out`, and other transition animation classes for accordion, dialog, and similar components

## Pitfalls & Lessons Learned

1. **Tailwind + MUI Specificity Conflicts**: Styles injected by MUI through Emotion may be overridden by Tailwind's `!important`. Solution: use `sx` prop or `styled()` for MUI components, and Tailwind for layout
2. **Purge Scope**: `content: ['src/**/*.{tsx,jsx}']` ensures Tailwind scans all TSX/JSX files. If class names are dynamically generated (e.g., `bg-${color}-500`), they must be declared in the safelist
3. **Emotion SSR Not Relevant**: This project is a pure SPA (Vite + React) with no SSR requirements, so Emotion's server-side extraction configuration is unnecessary
4. **Font Consistency**: `Hanken Grotesk` must be declared in three places in sync — Tailwind's `fontFamily`, MUI Theme's `typography.fontFamily`, and CSS `@font-face`

## Further Learning

- [Tailwind CSS 3 Documentation](https://tailwindcss.com/docs)
- [Emotion Styled Components Guide](https://emotion.sh/docs/styled)
- [MUI + Tailwind Integration Guide](https://mui.com/material-ui/integrations/interoperability/#tailwind-css)
- [Class Variance Authority Documentation](https://cva.style/docs)
- [shadcn/ui CSS Variable Approach](https://ui.shadcn.com/docs/theming)

## Related Technologies
- [React](./react.md) — Framework foundation
- [Material UI](./material-ui.md) — MUI Theme + Emotion engine
