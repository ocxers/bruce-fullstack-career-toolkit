# State Management

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://redux-toolkit.js.org / https://zustand.docs.pmnd.rs |
| Documentation | https://redux-toolkit.js.org/introduction/getting-started |
| GitHub | https://github.com/reduxjs/redux-toolkit / https://github.com/pmndrs/zustand |
| Version in Project | ^1.9.5 (@reduxjs/toolkit), ^8.1.2 (react-redux), ^5.0.8 (zustand) |
| Layer | Frontend |
| License | MIT |

## What Is It?

The project uses **Redux Toolkit (RTK)** as the primary global state management solution, with **Zustand** introduced as a supplement.

- **Redux Toolkit**: The officially recommended toolset for Redux that simplifies Redux boilerplate code. Includes core APIs like `createSlice`, `configureStore`, and RTK Query
- **Zustand**: A lightweight state management library based on the publish-subscribe pattern that requires no Provider wrapping and has an extremely minimal API

## Why Was It Chosen?

State management challenges faced by the project: 40+ pages, 36+ state slices, 6 RTK Query APIs, and multiple conversation modes.

1. **Redux Toolkit for Global State**: User authentication, lesson plans, editor, classroom, various AI conversations, and other cross-page shared state
2. **RTK Query for Server State**: Data fetching, caching, and invalidation strategies for GraphQL + REST APIs
3. **Zustand for Use in Dependent Libraries**: Zustand ^5.0.8 has been added to the dependencies [Inferred], likely used for local state in new feature modules

| Feature | Redux Toolkit | Zustand | MobX | Recoil |
|------|--------------|---------|------|--------|
| Learning Curve | Moderate | Low | Moderate | Moderate |
| Boilerplate | Low (createSlice) | Very Low | Low | Low |
| DevTools | Built-in | Middleware | Limited | Experimental |
| Middleware Ecosystem | Rich | Flexible | N/A | N/A |
| Server State | RTK Query | Requires Pairing | N/A | N/A |
| Bundle Size | ~11KB | ~1KB | ~16KB | ~20KB |
| Role in This Project | Primary Solution (36 slices) | Supplementary Solution | Not Used | Not Used |

## How Is It Used in the Project?

### Use Case 1: Redux Store Global Architecture

The project configures a large Redux store in `store.ts`:

```typescript
// store.ts — 36+ reducers + 6 API middlewares
export const store = configureStore({
  reducer: {
    // Core Business
    app: appSlice.reducer,
    user: userSlice.reducer,
    editor: editorSlice.reducer,
    plan: planSlice.reducer,
    lessonPlan: lessonPlanSlice.reducer,

    // AI Features
    chat: chatSlice.reducer,
    assistant: assistantSlice.reducer,
    aiGrading: aiGradingSlice.reducer,
    aiGenerateImage: aiGenerateImage.reducer,
    aiGeneratePodcast: aiGeneratePodcast.reducer,
    aiGenerateDiagram: aiGenerateDiagram.reducer,
    aiGenerateInteractive: aiGenerateInteractive.reducer,

    // Conversation System (7 conversation types)
    lessonPlanConversation: lessonPlanConversationSlice.reducer,
    agentNew: agentNewConversationSlice.reducer,
    assignmentConversation: assignmentConversationSlice.reducer,
    generateRubricConversation: generateRubricConversationSlice.reducer,
    discussionConversation: discussionConversationSlice.reducer,
    aiTutorConversation: aiTutorConversationSlice.reducer,
    aiGradingConversation: aiGradingConversationSlice.reducer,
    // ... more

    // RTK Query APIs
    [graphqlRoute.reducerPath]: graphqlRoute.reducer,
    [apiRoute.reducerPath]: apiRoute.reducer,
    [agentsGraphqlRoute.reducerPath]: agentsGraphqlRoute.reducer,
    [insightBaseRoute.reducerPath]: insightBaseRoute.reducer,
    [usageCheckRoute.reducerPath]: usageCheckRoute.reducer,
    [publicGraphqlRoute.reducerPath]: publicGraphqlRoute.reducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      immutableCheck: false,       // Disabled for performance
      serializableCheck: false     // Disabled for non-serializable data compatibility
    })
      .concat(responseHandler)
      .concat(errorHandler)
      .concat(graphqlRoute.middleware)
      // ... 6 API middlewares
})
```

### Use Case 2: Redux Slices Organized by Feature Domain

The 36 slices under `src/state/` are organized by feature domain:

```
src/state/
├── app/                          # Global app state (loading, version)
├── user/                         # User info & authentication
├── editor/                       # Rich text editor state
├── lessonPlan/                   # Lesson plan CRUD
├── classroom/                    # Classroom management
├── chat/                         # AI chat
├── assistant/                    # AI assistant
├── aiGrading/                    # AI grading
├── aiGradingTabs/                # AI grading tabs
├── aiGenerateImage/              # AI image generation
├── aiGeneratePodcast/            # AI podcast generation
├── aiGenerateDiagram/            # AI diagram generation
├── aiGenerateInteractive/        # AI interactive activity generation
├── slides/                       # Slide state
├── speak/                        # Speech features
├── liveChat/                     # Real-time chat
├── simulate/                     # Classroom simulation
│   ├── lessonPlanSimulateSlice
│   ├── generateLessonSimulateSlice
│   └── generatePodcastSlice
├── *Conversation/ (7 total)      # Various AI conversation states
├── wizard/                       # Wizard flow
├── draggableSplitContainer/      # Split container layout
├── previewPanel/                 # Preview panel
├── teamsContext/                  # Microsoft Teams integration
└── interactiveState/             # Interactive activity runtime
```

### Use Case 3: Context API Supplement

In addition to Redux, the project uses 5 React Contexts to manage localized concerns:

```
src/contexts/
├── CreditCheckContext.tsx        # Usage/credit checking
├── DebugContext.tsx               # Debug mode toggle
├── GenerationBannerContext.tsx    # AI generation progress bar
├── GoogleAuthContext.tsx          # Google login
├── SocketContext.tsx              # WebSocket connection
└── liveChat/                     # Real-time chat context
    └── LiveAPIContext.tsx         # Gemini Live API
```

## Key Concepts

1. **Redux Slice Pattern**: Each feature domain has a `slice.ts` file containing actions and reducers, with `createSlice` automatically generating action creators
2. **RTK Query**: 6 API routes (graphqlRoute, apiRoute, agentsGraphqlRoute, insightBaseRoute, usageCheckRoute, publicGraphqlRoute) manage server-side data fetching and caching
3. **Custom Hooks Encapsulation**: `src/hooks/common/useDispatch.ts` and `useSelector.ts` encapsulate type-safe Redux Hooks
4. **Conversation State Pattern**: 7 AI conversation types (lessonPlan, assignment, rubric, discussion, aiTutor, studentGrowth, aiGrading) share a similar slice structure
5. **store2 Local Persistence**: Uses the `store2` library (not Zustand) to implement a `useStoredState` Hook that persists certain state to localStorage

## Pitfalls & Lessons Learned

1. **Store Size Bloat**: 36+ slices + 6 API middlewares result in a lengthy store configuration file. Consider splitting into multiple store config files by feature domain, or using the `combineSlices` API in the future
2. **serializableCheck Disabled**: RTK's serializable check was disabled for performance reasons, meaning non-serializable values (like Date, Map) could accidentally enter the store — team discipline is required
3. **Conversation Slice Duplication**: The 7 `*Conversation` slices have similar structures with significant code duplication. Consider creating a generic `createConversationSlice` factory function
4. **RTK Query vs Apollo Client**: The project uses both RTK Query and Apollo Client for GraphQL requests, with responsibilities divided as follows: Apollo handles subscriptions and complex caching, while RTK Query handles simple queries/mutations

## Further Learning

- [Redux Toolkit Official Tutorial](https://redux-toolkit.js.org/tutorials/overview)
- [RTK Query Advanced Usage](https://redux-toolkit.js.org/rtk-query/overview)
- [Zustand Getting Started Guide](https://zustand.docs.pmnd.rs/getting-started/introduction)
- [React State Management Comparison (2024)](https://react.dev/learn/managing-state)

## Related Technologies
- [React](./react.md) — Framework foundation, Hooks and Context API
