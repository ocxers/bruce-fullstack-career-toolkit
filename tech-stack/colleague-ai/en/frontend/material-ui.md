# Material UI (MUI)

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://mui.com |
| Documentation | https://mui.com/material-ui/getting-started/ |
| GitHub | https://github.com/mui/material-ui |
| Version in Project | ^6.4.12 (@mui/material), ^6.0.1-beta.35 (@mui/lab), ^7.29.4 (@mui/x-date-pickers), ^7.29.1 (@mui/x-tree-view) |
| Layer | Frontend |
| License | MIT |

## What Is It?

Material UI is a React component library based on Google's Material Design specification. MUI 6 is the latest major version. Core features:
- **Ready-to-Use Components**: 60+ production-grade components including Button, Dialog, DataGrid, DatePicker, etc.
- **Theme System**: Global style customization through `createTheme`, with Light/Dark mode support
- **Emotion Engine**: MUI 6 uses Emotion as its default CSS-in-JS engine, supporting `styled()` and the `sx` prop

## Why Was It Chosen?

1. **Component Completeness**: The education platform requires numerous forms, dialogs, tables, date pickers, and other complex UI elements — MUI provides these out of the box
2. **Enterprise-Grade Stability**: MUI is the most widely used component library in the React ecosystem, with comprehensive documentation and community support
3. **Deep Theme Customization**: Supports component-level style overrides to meet the branding needs of education products

| Feature | MUI 6 | Ant Design 5 | Chakra UI |
|------|-------|--------------|-----------|
| Design Language | Material Design 3 | Ant Design | Custom |
| Styling Engine | Emotion (default) | CSS-in-JS (antd-style) | Emotion |
| Advanced Components | DataGrid, DatePicker, TreeView | Table, DatePicker, TreeSelect | Primarily Basic |
| TypeScript | Full | Full | Full |
| Bundle Size | Larger (tree-shakable) | Larger | Smaller |
| Integration in This Project | Primary Component Library | Not Used | Not Used |

## How Is It Used in the Project?

### Use Case 1: Global Theme Customization

The project injects the MUI theme at the application's top level via the `ThemeWrapper` component:

```tsx
// ThemeWrapper.tsx
const ThemeWrapper: FC<IProps> = ({ children }) => {
  return <ThemeProvider theme={getTheme()}>{children}</ThemeProvider>
}
```

The theme configuration deeply customizes the visual style for the education product:

```typescript
// theming/index.ts — Key override examples
export const getTheme = (): Theme => {
  return createTheme(defaultTheme, {
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: '8px',       // Unified 8px border radius
            boxShadow: 'none',         // Remove default shadow
            textTransform: 'none',     // Disable uppercase transformation
          }
        }
      },
      MuiOutlinedInput: {
        styleOverrides: {
          root: { borderRadius: '12px' }  // 12px border radius for inputs
        }
      }
    },
    typography: {
      fontFamily: 'Hanken Grotesk, Inter, sans-serif'  // Education brand font
    },
    palette: {
      mode: 'light',
      text: { primary: '#101828', secondary: '#667085' }
    }
  })
}
```

### Use Case 2: Emotion Styled Components

MUI's `styled` API is deeply integrated with Emotion, used to create reusable layout components:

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

### Use Case 3: MUI X Advanced Components

The project uses paid/free advanced components from the MUI X suite:
- `@mui/x-date-pickers` ^7.29.4 — Date/time pickers (course scheduling)
- `@mui/x-tree-view` ^7.29.1 — Tree view (course directory structure)
- `@mui/lab` ^6.0.1-beta.35 — Experimental components (LoadingButton, TabContext, etc.)

## Key Concepts

1. **sx Prop**: MUI's shorthand styling API with responsive and theme-aware support, e.g., `<Box sx={{ p: 2, bgcolor: 'background.paper' }}>`
2. **Component-Level Style Overrides**: Uniformly modify component default styles at the theme level via `components.MuiXxx.styleOverrides`
3. **Emotion Engine**: MUI 6 internally uses `@emotion/react` ^11.14.0 and `@emotion/styled` ^11.14.0, running in parallel with Tailwind CSS
4. **Custom Color System**: The project defines `selfDefinedColors.ts`, containing four semantic color palettes: base, gray, primary, and success
5. **Coexistence with Radix UI**: The project uses both MUI and Radix UI primitives (dialog, popover, tooltip, etc.); Radix is used for the Plate Editor's UI layer

## Pitfalls & Lessons Learned

1. **MUI + Tailwind Conflicts**: CSS specificity conflicts can occur between the two. The project resolves this by having MUI manage component-level styles and Tailwind manage layout/spacing
2. **styled shouldForwardProp**: When creating custom components with `styled`, non-DOM attributes must be filtered via `shouldForwardProp`, otherwise React will log console warnings
3. **serializableCheck Disabled**: The Redux store configuration disables `serializableCheck`, partly because the MUI theme object contains non-serializable values
4. **Font Loading Strategy**: `Hanken Grotesk` as the primary font needs to be declared consistently in both the MUI theme and Tailwind configuration

## Further Learning

- [MUI 6 Migration Guide](https://mui.com/material-ui/migration/migration-v5/)
- [MUI Theme Customization In-Depth Tutorial](https://mui.com/material-ui/customization/theming/)
- [MUI X DataGrid Advanced Usage](https://mui.com/x/react-data-grid/)
- [Emotion + MUI Best Practices](https://mui.com/material-ui/integrations/interoperability/)

## Related Technologies
- [React](./react.md) — Framework foundation
- [Styling](./styling.md) — Tailwind CSS + Emotion dual styling system
