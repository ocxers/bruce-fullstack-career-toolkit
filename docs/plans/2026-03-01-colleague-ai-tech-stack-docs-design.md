# Colleague AI Tech Stack Documentation — Design Document

**Date**: 2026-03-01
**Scope**: Full tech stack deep-dive documentation for colleague-core codebase
**Source Codebase**: `/Users/chi/360/elance/Kevin/colleague/colleague-core`
**Output Location**: `tech-stack/colleague-ai/{cn,en}/`

---

## Goal

Generate comprehensive bilingual (Chinese & English) tech stack documentation for the Colleague AI educational platform, following the template and quality standards defined in `tech-stack/rules.md`.

## Execution Order

1. **Chinese (cn/) first** — complete all cn/ docs
2. **English (en/) second** — translate and adapt all en/ docs

## Documentation Scope

### Total: 34 technology docs + 2 README files = 70 files

### Frontend (8)

| # | Technology | File | Description |
|---|-----------|------|-------------|
| 1 | React 18.3.1 | `frontend/react.md` | Primary frontend framework |
| 2 | Vite 7.3.1 | `frontend/vite.md` | Build tool |
| 3 | Material-UI 6.4.12 | `frontend/material-ui.md` | Core UI component library |
| 4 | Redux Toolkit + Zustand | `frontend/state-management.md` | State management solutions |
| 5 | Vue 3.4.34 + Pinia | `frontend/vue.md` | Presentation editor framework |
| 6 | Plate Editor (Slate) | `frontend/plate-editor.md` | Rich text editor |
| 7 | Tailwind CSS + Emotion | `frontend/styling.md` | Styling solutions |
| 8 | Framer Motion | `frontend/framer-motion.md` | Animation library |

### Backend (7)

| # | Technology | File | Description |
|---|-----------|------|-------------|
| 9 | Express 5.1.0 | `backend/express.md` | Web server framework |
| 10 | Apollo Server + GraphQL | `backend/graphql.md` | API layer |
| 11 | Elasticsearch 8.4.0 | `backend/elasticsearch.md` | Primary data store & search |
| 12 | Redis 4.6+ | `backend/redis.md` | Cache & pub/sub |
| 13 | BullMQ 5.56+ | `backend/bullmq.md` | Job queue |
| 14 | Socket.IO 4.8.1 | `backend/socket-io.md` | Real-time WebSocket |
| 15 | Stripe 14.17+ | `backend/stripe.md` | Payment integration |

### AI Integration (5)

| # | Technology | File | Description |
|---|-----------|------|-------------|
| 16 | Anthropic Claude SDK | `ai-integration/anthropic-claude.md` | Primary AI provider |
| 17 | OpenAI SDK | `ai-integration/openai.md` | GPT model integration |
| 18 | Google Gemini | `ai-integration/google-gemini.md` | Google AI integration |
| 19 | AWS Bedrock | `ai-integration/aws-bedrock.md` | Multi-model gateway |
| 20 | Claude Agent SDK | `ai-integration/claude-agent-sdk.md` | Autonomous agent system |

### DevOps (5)

| # | Technology | File | Description |
|---|-----------|------|-------------|
| 21 | Docker | `devops/docker.md` | Containerization |
| 22 | Kubernetes | `devops/kubernetes.md` | Container orchestration |
| 23 | Jenkins | `devops/jenkins.md` | CI/CD pipeline |
| 24 | Nginx | `devops/nginx.md` | Reverse proxy |
| 25 | AWS Services (S3/SES) | `devops/aws-services.md` | Cloud services |

### Testing (2)

| # | Technology | File | Description |
|---|-----------|------|-------------|
| 26 | Vitest | `testing/vitest.md` | Frontend unit testing |
| 27 | Playwright | `testing/playwright.md` | E2E testing |

### Architecture (7)

| # | Topic | File | Description |
|---|-------|------|-------------|
| 28 | Authentication | `architecture/authentication.md` | JWT/OAuth/LTI multi-mode auth |
| 29 | Monorepo Architecture | `architecture/monorepo-architecture.md` | Yarn Workspaces + modules |
| 30 | LTI Integration | `architecture/lti-integration.md` | Canvas/Schoology/Blackboard |
| 31 | File Processing | `architecture/file-processing.md` | DOCX/PPTX/PDF pipeline |
| 32 | Real-time Architecture | `architecture/real-time.md` | WebSocket + Redis Pub/Sub |
| 33 | AI Provider Orchestration | `architecture/ai-provider-orchestration.md` | Multi-provider strategy |
| 34 | Data Flow | `architecture/data-flow.md` | End-to-end data flow |

## Directory Structure

```
tech-stack/colleague-ai/
├── cn/
│   ├── README.md
│   ├── frontend/ (8 files)
│   ├── backend/ (7 files)
│   ├── ai-integration/ (5 files)
│   ├── devops/ (5 files)
│   ├── testing/ (2 files)
│   └── architecture/ (7 files)
└── en/
    ├── README.md
    ├── frontend/ (8 files)
    ├── backend/ (7 files)
    ├── ai-integration/ (5 files)
    ├── devops/ (5 files)
    ├── testing/ (2 files)
    └── architecture/ (7 files)
```

## Quality Standards (from rules.md)

- All descriptions based on actual code review
- Accurate version numbers from lock/dependency files
- Valid official documentation links
- Real code snippets from project source
- Selection rationale marked with `[推断]` when inferred
- 100-200 lines per tech doc
- Cross-references between related technologies
- Mermaid architecture diagram in README
- kebab-case file naming

## Template Structure (per tech doc)

Each document follows this structure:
1. Basic Info table (website, docs, GitHub, version, tier, license)
2. What is it? (one-line definition + 2-3 key features)
3. Why was it chosen? (rationale + comparison table)
4. How is it used in the project? (scenarios + code snippets)
5. Key Concepts (3-5 concepts)
6. Pitfalls & Experience
7. Further Learning (links)
8. Related Technologies (cross-links)

## Implementation Strategy

### Phase 1: CN README + Core Backend (high-value first)
- cn/README.md with Mermaid diagram and full index
- cn/backend/ (7 files) — most technically dense

### Phase 2: CN AI Integration + Frontend
- cn/ai-integration/ (5 files) — unique differentiator
- cn/frontend/ (8 files)

### Phase 3: CN DevOps + Testing + Architecture
- cn/devops/ (5 files)
- cn/testing/ (2 files)
- cn/architecture/ (7 files)

### Phase 4: EN Translation
- en/README.md
- en/ all subdirectories (mirror cn/ structure)

### Parallelization Opportunities
- Within each phase, independent tech docs can be written in parallel
- README should be written first as it provides the index structure
- Architecture docs may reference other tech docs, so write last within cn/
