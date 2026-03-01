# Colleague AI — Tech Stack Documentation Design

## Date: 2026-03-01

## Goal
Generate bilingual (CN/EN) tech stack deep dive documentation for the colleague-core monorepo, following the rules defined in `tech-stack/rules.md`.

## Source Codebase
`/Users/chi/360/elance/Kevin/colleague/colleague-core/`

## Documentation Structure

```
tech-stack/colleague-ai/
├── cn/                              # Chinese version
│   ├── README.md                    # Tech panorama + index
│   ├── frontend/
│   │   ├── react.md
│   │   ├── vue.md
│   │   ├── material-ui.md
│   │   ├── tailwindcss.md
│   │   └── vite.md
│   ├── backend/
│   │   ├── nodejs.md
│   │   ├── graphql.md
│   │   ├── elasticsearch.md
│   │   └── redis.md
│   ├── ai-integration/
│   │   ├── anthropic-claude.md
│   │   ├── openai.md
│   │   ├── google-gemini.md
│   │   └── agent-architecture.md
│   ├── devops/
│   │   ├── docker.md
│   │   └── aws.md
│   ├── testing/
│   │   └── vitest-playwright.md
│   └── architecture/
│       ├── monorepo.md
│       ├── authentication.md
│       ├── realtime.md
│       └── chrome-extension.md
└── en/                              # English version (mirror)
    └── (identical structure)
```

## Decisions
- Aggregate by technology domain, not by subproject
- Full translation parity between CN and EN
- Real code snippets from actual codebase
- Versions extracted from package.json / lock files
