# Monorepo Architecture

## Overview

Colleague AI adopts a Monorepo architecture managed by Yarn 4 Workspaces, organizing 8 functional modules (backend, frontend, presentation editor, browser extension, connectors, background processing, AI Agent, and prototype) within a single code repository. Multi-service parallel startup is achieved through `concurrently`, and unified dependency management and build orchestration ensure team development efficiency and code consistency.

## Architecture Design

```mermaid
graph TB
    Root["colleague-core<br/>(Yarn 4 Workspaces)"]

    Root --> BE["colleague-be<br/>Express + Apollo Server<br/>Node.js ≥22"]
    Root --> FE["colleague-fe<br/>React Frontend<br/>Teacher/Admin Portal"]
    Root --> PPTIST["colleague-pptist<br/>Vue.js Presentation Editor"]
    Root --> EXT["colleague-chat-extension<br/>Browser Extension"]
    Root --> CONNECT["colleague-connect<br/>Integration Connectors"]
    Root --> PROC["colleague-processes<br/>Background Processing Service"]
    Root --> AGENT["colleague-agent<br/>AI Agent Service"]
    Root --> PROTO["elc_prototype<br/>Prototype Exploration"]

    BE -->|GraphQL API| FE
    BE -->|GraphQL API| PPTIST
    BE -->|REST API| EXT
    BE -->|WebSocket| FE
    BE -->|WebSocket| PPTIST

    subgraph SharedInfra["Shared Infrastructure"]
        Redis["Redis"]
        ES["Elasticsearch"]
        S3["AWS S3"]
    end

    BE --> SharedInfra
    PROC --> SharedInfra
```

## Technology Components

| Technology | Role | Version |
|------------|------|---------|
| Yarn | Package manager + Workspaces | 4.9.4 / 4.12.0 |
| Node.js | Runtime environment | ≥22.0.0 |
| concurrently | Multi-process parallel startup | ^9.1.2 |
| TypeScript | Type safety | ^5.7.2 |
| tsx | Direct TypeScript execution | ^4.19.4 |

## Implementation Details

### Detail 1: Yarn 4 Workspaces Configuration

The root `package.json` defines script entry points for all modules but does not use the Yarn Workspaces `workspaces` field for automatic linking. Each module manages dependencies independently via `cd` commands.

```json
// package.json (root)
{
  "name": "colleague-core",
  "private": true,
  "scripts": {
    "dev": "concurrently -n \"BE,FE,PPTIST\" -c \"cyan,green,magenta\" \"yarn dev:be\" \"yarn dev:fe\" \"yarn dev:pptist\"",
    "dev:be": "cd colleague-be && yarn dev",
    "dev:fe": "cd colleague-fe && yarn start",
    "dev:pptist": "cd colleague-pptist && npm run dev",
    "install:all": "yarn install && yarn install:be && yarn install:fe && yarn install:pptist && yarn install:extension",
    "build:all": "yarn build:be && yarn build:fe && yarn build:pptist && yarn build:connect && yarn build:extension"
  },
  "packageManager": "yarn@4.9.4"
}
```

### Detail 2: Yarn 4 Linker Configuration

The project uses the traditional `node-modules` linker instead of Yarn 4's default PnP (Plug'n'Play) to ensure compatibility with all dependencies, particularly native modules like sharp.

```yaml
# .yarnrc.yml
nodeLinker: node-modules
```

### Detail 3: Module Responsibility Breakdown

```
colleague-core/
├── colleague-be/          # Express 5 + Apollo Server + Socket.IO
│   ├── src/
│   │   ├── app.ts         # Application entry point
│   │   ├── graphql/       # GraphQL schema + resolvers
│   │   ├── routes/        # REST API routes
│   │   ├── models/        # Elasticsearch data models
│   │   ├── socket/        # Socket.IO real-time communication
│   │   ├── workers/       # BullMQ background tasks
│   │   └── services/      # Business service layer
│   └── package.json       # Yarn 4.12.0
├── colleague-fe/          # React frontend (Teacher/Admin portal)
├── colleague-pptist/      # Vue.js presentation editor (modified PPTist)
├── colleague-chat-extension/ # Chrome/Edge/Firefox browser extension
├── colleague-connect/     # Third-party integration connectors
├── colleague-processes/   # Background batch processing service
├── colleague-agent/       # AI Agent standalone service
├── elc_prototype/         # Experimental prototype
├── assets/                # Shared static resources
├── docs/                  # Project documentation
└── tickets/               # Requirements/ticket documentation
```

### Detail 4: Parallel Development Startup

`concurrently` assigns named labels and colors to each service for easy differentiation of service output in the terminal.

```json
{
  "dev": "concurrently -n \"BE,FE,PPTIST\" -c \"cyan,green,magenta\" \"yarn dev:be\" \"yarn dev:fe\" \"yarn dev:pptist\"",
  "dev:all": "concurrently -n \"BE,FE,PPTIST\" -c \"cyan,green,magenta\" \"yarn dev:be\" \"yarn dev:fe\" \"yarn dev:pptist\""
}
```

The backend development mode uses `tsx watch` for hot reloading, while `npm-watch` monitors GraphQL typeDefs changes to automatically regenerate types:

```json
{
  "dev": "PATH=$PATH:./node_modules/.bin concurrently -n server,typings \"yarn run dev:server\" \"yarn run npm-watch\"",
  "dev:server": "tsx watch src/app.ts"
}
```

## Key Concepts

1. **Independent Dependency Management**: Each module maintains its own `package.json` and `node_modules`, avoiding dependency conflicts. The root directory only installs `concurrently` as an orchestration tool
2. **Mixed Package Managers**: The backend and frontend use Yarn 4, while `colleague-pptist` and `colleague-connect` use npm, reflecting a progressive migration strategy
3. **Sequential Build Orchestration**: `build:all` uses `&&` for serial execution, ensuring the backend is built first (the frontend may depend on types generated by the backend)
4. **Node.js 22+ Requirement**: The `engines` field requires Node.js >=22.0.0, leveraging its native ESM support and performance improvements

## Monorepo Solution Comparison

| Feature | Yarn Workspaces | Nx | Turborepo | Lerna |
|---------|----------------|-----|-----------|-------|
| Dependency hoisting | Supported | Supported | Supported | Supported |
| Incremental builds | None [Inferred] | Strong | Strong | Weak |
| Task orchestration | Basic | Advanced | Advanced | Basic |
| Caching | None | Local + Remote | Local + Remote | None |
| Learning curve | Low | High | Medium | Low |
| Configuration complexity | Very low | High | Medium | Medium |
| **Colleague AI choice** | **Current approach** | - | - | - |

**Selection Rationale** [Inferred]: Colleague AI likely chose Yarn Workspaces for the following reasons: minimal configuration (only a single line in `.yarnrc.yml`), significant technology stack differences across modules (React / Vue / Chrome Extension / Node.js) making tightly constrained build tools less suitable, and a moderately sized team that does not require Nx/Turborepo's advanced features like remote caching.

## Pitfalls & Lessons Learned

- **Sharp Native Module Issues**: `sharp` contains C++ native bindings that are prone to issues across different architectures. The backend `package.json` includes a dedicated `postinstall` script `node scripts/fix-sharp-deps.js` to fix dependencies, and explicitly installs `@img/sharp-libvips-darwin-arm64` for Apple Silicon support
- **PnP vs node-modules**: The team ultimately chose `nodeLinker: node-modules` over PnP because several native dependencies (sharp, bcryptjs) and some legacy packages are incompatible with PnP's virtual file system
- **Mixed Package Manager Coexistence**: Some modules use npm rather than Yarn, requiring separate handling in `install:all`, which increases script complexity
- **GraphQL Type Generation**: The backend uses `graphql-codegen` to generate TypeScript types from typeDefs, with `npm-watch` automatically re-generating them on changes during development

## Further Learning

- [Yarn 4 Workspaces Documentation](https://yarnpkg.com/features/workspaces)
- [Monorepo Tool Comparison](https://monorepo.tools/)
- [Nx vs Turborepo Comparison](https://nx.dev/concepts/turbo-and-nx)
- [concurrently Documentation](https://github.com/open-cli-tools/concurrently)

## Related Technologies

- [React Frontend](../frontend/react.md) - colleague-fe main frontend module
- [Vue.js Frontend](../frontend/vue.md) - colleague-pptist presentation module
- [Express Backend](../backend/express.md) - colleague-be core backend module
