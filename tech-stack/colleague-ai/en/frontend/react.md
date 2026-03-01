# React

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://react.dev |
| Documentation | https://react.dev/reference/react |
| GitHub | https://github.com/facebook/react |
| Version in Project | ^18.3.1 (react), ^18.3.1 (react-dom) |
| Layer | Frontend |
| License | MIT |

## What Is It?

React is a declarative UI library developed by Meta for building component-based user interfaces. Core features:
- **Virtual DOM**: Minimizes real DOM operations through a diff algorithm, improving rendering performance
- **Component-Based Architecture**: UI is split into reusable, independent components, each managing its own state and rendering logic
- **Hooks Paradigm**: React 18 fully embraces functional components + Hooks, replacing the lifecycle patterns of class components

## Why Was It Chosen?

Core reasons Colleague AI's main application chose React:

1. **Ecosystem Maturity**: Key dependencies such as MUI, Plate Editor, and Remotion are all React-first
2. **TypeScript Integration**: React 18 + TS type inference is extremely mature; all 40+ page components use `.tsx`
3. **Team Skill Coverage**: React has the largest hiring pool in the edtech sector
4. **Concurrent Features**: React 18's StrictMode and Concurrent Features prepare for a future upgrade to React 19

| Feature | React | Vue | Angular |
|------|-------|-----|---------|
| Learning Curve | Moderate | Lower | Steeper |
| Ecosystem Size | Largest | Large | Medium |
| TypeScript Support | Native | Native | Built-in |
| Component Libraries | MUI / Ant Design / Radix | Element Plus / Naive UI | Angular Material |
| Usage in This Project | Main App (40+ pages) | Slide Editor (pptist) | Not Used |

> Note: This project uses both React and Vue — React powers the main application, while Vue 3 powers the embedded slide editor (colleague-pptist), integrated via the Qiankun micro-frontend framework.

## How Is It Used in the Project?

### Use Case 1: App Entry Point and Provider Nesting

The application uses the classic Provider pattern, nesting global contexts layer by layer in `App.tsx`:

```tsx
// App.tsx — App Entry Point
const App = () => {
  return (
    <React.StrictMode>
      <ColleagueProvider>
        <ColleagueRouter>
          <Root />
        </ColleagueRouter>
      </ColleagueProvider>
    </React.StrictMode>
  )
}
```

`ColleagueProvider` wraps 8 layers of Providers, from outermost to innermost:
- `ThemeWrapper` — MUI theme
- `Provider store={store}` — Redux global state
- `ApolloProvider` — GraphQL client
- `SnackbarProvider` — Notification system
- `SocketContextProvider` — WebSocket connection
- `GenerationBannerProvider` — AI generation progress
- `MsalProvider` / `GoogleAuthProvider` — SSO authentication
- `LiveAPIProvider` — Real-time API (Google Gemini Live)

### Use Case 2: 40+ Page Components Organized by Feature Domain

```
src/pages/
├── AIChat/            # AI conversation & course generation
├── AiGradingTool/     # AI grading tool
├── Assistant/         # AI assistant
├── Auth/              # Authentication & login
├── Classroom/         # Classroom management
├── CoreDocs/          # Document management
├── Diagram/           # Diagram editing
├── GenerateSlides/    # Slide generation
├── Interactive/       # Interactive activities
├── LessonPlan/        # Lesson plan editing
├── LiveChat/          # Real-time chat
├── Podcast/           # Podcast generation
├── Slides/            # Slide presentation
├── ... (40+ feature modules)
```

### Use Case 3: Route Configuration (React Router 6)

```tsx
// ColleagueRouter.tsx
const ColleagueRouter = ({ children }) => {
  return (
    <Router>
      <DebugProvider>
        <CreditCheckProvider>{children}</CreditCheckProvider>
      </DebugProvider>
    </Router>
  )
}
```

The routing layer additionally injects `DebugProvider` (debug mode) and `CreditCheckProvider` (credit checking).

## Key Concepts

1. **Functional Components + Hooks**: The project uses 100% functional components, with primary Hooks including `useState`, `useCallback`, `useMemo`, `useRef`, `useEffect`
2. **Custom Hooks System**: Under `src/hooks/`, 26 hook directories are organized by domain (agent, editor, classroom, liveChat, etc.), encapsulating business logic for reuse
3. **Context API**: 5 global Contexts (CreditCheck, Debug, GenerationBanner, GoogleAuth, Socket) + LiveChat sub-Context
4. **React.StrictMode**: Strict mode is enabled in the development environment to detect unsafe lifecycles and side effects early
5. **Controlled Component Pattern**: Form inputs (Formik + Yup validation) and editor content all use the controlled component pattern, ensuring a single, predictable data flow

## Pitfalls & Lessons Learned

1. **Provider Hell**: 8-layer nested Providers is a common problem in large React applications. The current project aggregates them via the `ColleagueProvider` component, but Provider merging tools (such as `react-combine-providers`) could be considered in the future
2. **StrictMode Double Rendering**: In development, `React.StrictMode` causes components to mount twice; be mindful of side-effect idempotency when integrating third-party libraries (e.g., Plate Editor)
3. **React 18 + Slate/Plate Compatibility**: `slate-react` ^0.98.3 has known selection flickering issues under React 18 Concurrent Mode, mitigated by version pinning
4. **Numerous RTK Query Middlewares**: The store configuration has 6 API middlewares, requiring `serializableCheck` and `immutableCheck` to be disabled to avoid performance issues

## Further Learning

- [React 18 Concurrent Features Explained](https://react.dev/blog/2022/03/29/react-v18)
- [React Hooks Design Patterns](https://react.dev/learn/reusing-logic-with-custom-hooks)
- [React TypeScript Cheatsheet](https://react-typescript-cheatsheet.netlify.app/)
- [React Router 6 Documentation](https://reactrouter.com/)

## Related Technologies
- [Vite](./vite.md) — Build tool and dev server
- [Material UI](./material-ui.md) — Component library and theme system
- [State Management](./state-management.md) — Redux Toolkit + Zustand
- [Styling](./styling.md) — Tailwind CSS + Emotion
- [Plate Editor](./plate-editor.md) — Rich text editor
- [Framer Motion](./framer-motion.md) — Animation library
- [Vue](./vue.md) — Slide editor sub-application
- [GraphQL](../backend/graphql.md) — Apollo Client data layer
