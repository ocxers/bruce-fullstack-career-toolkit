# Portfolio Showcase SPA — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a single-file interactive SPA that showcases Bruce Chi's full-stack AI platform architecture as a portfolio piece for the Ashby interview.

**Architecture:** Single HTML file with inline Tailwind CSS (CDN) + Vanilla JS. Glassmorphism light theme. 7 scroll-driven sections with an interactive architecture diagram. No framework dependencies.

**Tech Stack:** HTML5, Tailwind CSS (CDN v3), Google Fonts (Space Grotesk + DM Sans), Lucide Icons (CDN), Vanilla JavaScript (IntersectionObserver, ES6 modules).

**Design Spec:** See `html/docs/design-spec.en.md` for full design system (colors, typography, glassmorphism effects, interaction behaviors).

---

## Task 1: HTML Scaffold + Design System Setup

**Files:**
- Create: `html/index.html`

**Step 1: Create the base HTML file with CDN imports and CSS custom properties**

Create `html/index.html` with:
- DOCTYPE, lang="en", viewport meta
- Google Fonts: Space Grotesk + DM Sans
- Tailwind CSS CDN (v3)
- Lucide Icons CDN (`unpkg.com/lucide@latest`)
- `<style>` block with:
  - CSS custom properties for design system colors
  - `.glass-card` class: `bg-white/70 backdrop-blur-[16px] border border-white/30 rounded-2xl`
  - `.glass-nav` class: same but with higher opacity
  - Smooth scroll on `html`
  - `@media (prefers-reduced-motion: reduce)` to disable animations
  - Font-family assignments: headings = Space Grotesk, body = DM Sans
- 7 empty `<section>` elements with IDs: `hero`, `overview`, `architecture`, `deep-dives`, `tech-stack`, `impact`, `footer`
- Background: `bg-[#F5F3FF]` (Violet-50)
- Tailwind config script to extend theme with custom colors (indigo-primary, emerald-cta)

**Step 2: Open in browser to verify blank page loads with correct background color**

Run: `open html/index.html` (macOS)
Expected: Blank page with soft violet (#F5F3FF) background, no console errors.

**Step 3: Commit**

```bash
git add html/index.html
git commit -m "feat: scaffold portfolio SPA with design system CDN imports"
```

---

## Task 2: Floating Glass Navigation Bar

**Files:**
- Modify: `html/index.html`

**Step 1: Add the sticky floating navbar**

Inside `<body>`, before the sections, add a `<nav>` element:
- Position: `fixed top-4 left-4 right-4 z-50`
- Glass effect: `glass-nav` class
- Padding: `px-6 py-3`
- Content: logo/name "Bruce Chi" on left, nav links on right
- Nav links: Overview, Architecture, Deep Dives, Tech Stack, Impact
- Each link: `<a href="#section-id">` with `cursor-pointer text-slate-600 hover:text-indigo-500 transition-colors duration-200`
- Mobile: hamburger button (hidden md:flex for links, flex md:hidden for hamburger)
- Add `scroll-padding-top: 80px` to `<html>` so sections aren't hidden behind nav

**Step 2: Add nav highlight JS**

In `<script>` at bottom:
- IntersectionObserver watching all sections with `rootMargin: '-80px 0px -60% 0px'`
- On intersect: add `text-indigo-500 font-semibold` to matching nav link, remove from others
- Mobile hamburger toggle: click toggles `hidden` class on nav links container

**Step 3: Verify in browser**

Expected: Floating glass navbar visible, links scroll smoothly, active link highlights on scroll, hamburger works on narrow viewport.

**Step 4: Commit**

```bash
git add html/index.html
git commit -m "feat: add floating glassmorphism navbar with scroll tracking"
```

---

## Task 3: Hero Section

**Files:**
- Modify: `html/index.html`

**Step 1: Build the hero section**

In `#hero` section:
- Full viewport height: `min-h-screen flex flex-col items-center justify-center text-center px-4`
- Decorative background: two large gradient circles (absolute, blur-3xl, opacity-20) for visual depth
- Main title: `<h1>` "Full-Stack AI Platform Architecture" — `text-5xl md:text-7xl font-bold text-[#1E1B4B]` font-family Space Grotesk
- Subtitle: `<p>` "A technical showcase by Bruce Chi" — `text-xl text-slate-600 mt-4`
- Tech tag cloud: flex wrap of pill badges — `bg-indigo-100 text-indigo-700 px-4 py-1.5 rounded-full text-sm font-medium`
  - Tags: TypeScript, Node.js, React, GraphQL, AI Orchestration, SSE, Browser Extensions, Monorepo
- Scroll indicator: animated bouncing chevron-down arrow at bottom — CSS `@keyframes bounce`

**Step 2: Verify in browser**

Expected: Centered hero with title, subtitle, tag pills, and bouncing arrow. Gradient blobs visible in background.

**Step 3: Commit**

```bash
git add html/index.html
git commit -m "feat: add hero section with tech tags and scroll indicator"
```

---

## Task 4: Project Overview Section

**Files:**
- Modify: `html/index.html`

**Step 1: Build the overview section**

In `#overview` section:
- Container: `max-w-6xl mx-auto px-4 py-24`
- Section title: "Project Overview" — `text-3xl md:text-4xl font-bold text-center mb-4`
- One-liner: "An AI-powered education platform built from the ground up — integrating lesson planning, content generation, real-time collaboration, and AI assessment into a unified monorepo ecosystem."
- Add `section-animate` class (will be animated in Task 8)

**Step 2: Add 4 stat cards**

Grid: `grid grid-cols-2 md:grid-cols-4 gap-6 mt-12`
Each card: `glass-card p-6 text-center cursor-default hover:-translate-y-1 transition-all duration-300`
Cards data:
1. Icon: `layers` (Lucide), Number: "7", Label: "Monorepo Modules"
2. Icon: `brain`, Number: "4+", Label: "AI Providers"
3. Icon: `plug`, Number: "10+", Label: "LMS Integrations"
4. Icon: `zap`, Number: "50%", Label: "DX Improvement"

**Step 3: Add 6 capability cards**

Grid: `grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-12`
Each card: `glass-card p-6 hover:-translate-y-1 transition-all duration-300`
Cards:
1. Icon: `book-open` — "Lesson Plan Management" — "Create, edit, and share rich-text lesson plans"
2. Icon: `sparkles` — "AI Content Generation" — "Generate slides, diagrams, images, and podcasts"
3. Icon: `graduation-cap` — "Classroom Management" — "Manage enrollments, assignments, and discussions"
4. Icon: `message-circle` — "AI Chat & Tutoring" — "Real-time subject-specific AI assistance"
5. Icon: `clipboard-check` — "Assessment & Grading" — "AI-powered rubric-based grading"
6. Icon: `link` — "LMS Integration" — "LTI 1.3, Google Classroom, Teams, ClassLink"

**Step 4: Verify in browser**

Expected: Stats row with 4 glass cards, capabilities grid with 6 cards, hover effects work.

**Step 5: Commit**

```bash
git add html/index.html
git commit -m "feat: add project overview with stat cards and capabilities grid"
```

---

## Task 5: Interactive Architecture Diagram

**Files:**
- Modify: `html/index.html`

**Step 1: Build the architecture diagram section**

In `#architecture` section:
- Container: `max-w-6xl mx-auto px-4 py-24`
- Title: "System Architecture" + subtitle "Click any module to explore details"
- Diagram container: `relative` div

**Step 2: Create module blocks**

Layout the 7 modules in a grid-like arrangement using flexbox:

Row 1 (User-facing): `colleague-fe` (Frontend) | `colleague-pptist` (Slide Editor) | `colleague-chat-extension` (Browser Extension)
Row 2 (Core): `colleague-be` (Backend API)
Row 3 (Workers): `colleague-agent` (AI Agent) | `colleague-processes` (Batch Processing) | `colleague-connect` (Data Sync)

Each module block:
- `glass-card p-4 cursor-pointer hover:-translate-y-1 hover:shadow-lg transition-all duration-300`
- `border-2 border-transparent hover:border-indigo-300`
- Contains: Lucide icon + module name + short role label
- `data-module="module-key"` attribute for JS click handling

Color coding by group:
- Frontend layer: border-left `border-l-4 border-l-indigo-400`
- Backend: `border-l-4 border-l-emerald-400`
- AI/Async: `border-l-4 border-l-amber-400`

**Step 3: Add connection lines**

Use CSS pseudo-elements or absolute-positioned thin divs to draw vertical/horizontal connection lines between rows (light gray, 2px, dashed).

**Step 4: Create modal component**

Add a hidden modal overlay to the page:
- Overlay: `fixed inset-0 z-[100] bg-black/30 backdrop-blur-sm hidden` with id `arch-modal-overlay`
- Modal: `glass-card max-w-lg mx-auto mt-[15vh] p-8` with id `arch-modal`
- Modal content areas: `#modal-title`, `#modal-desc`, `#modal-tech` (tags), `#modal-contrib`
- Close button: X icon top-right

**Step 5: Add modal data and JS**

In `<script>`, define a `MODULE_DATA` object with keys matching `data-module` values:

```javascript
const MODULE_DATA = {
  'colleague-fe': {
    title: 'Frontend Application',
    desc: 'React 18 + TypeScript SPA with 210+ components, 60+ route pages, Apollo GraphQL, Redux Toolkit, and Socket.IO real-time updates.',
    tech: ['React 18', 'TypeScript', 'Vite', 'Apollo Client', 'Redux Toolkit', 'MUI', 'Socket.IO'],
    contrib: 'Built the complete frontend from scratch (2022-08). Designed state management architecture (dual RTK + Zustand), integrated 7 auth providers, implemented rich-text editing with Plate.js.'
  },
  'colleague-be': {
    title: 'Backend API Server',
    desc: 'Node.js + TypeScript backend exposing GraphQL (primary), REST, SSE streaming, and Socket.IO. Handles auth, AI orchestration, file processing, and real-time messaging.',
    tech: ['Node.js 22+', 'Express 5', 'Apollo Server', 'GraphQL', 'SSE', 'Socket.IO', 'Redis', 'Elasticsearch', 'BullMQ'],
    contrib: 'Initialized backend (2023-02). Designed the AI orchestration layer, SSE streaming pipeline, multi-provider routing, and the real-time socket infrastructure.'
  },
  'colleague-agent': {
    title: 'AI Agent Worker',
    desc: 'Claude-powered autonomous agent service handling complex multi-step AI tasks with tool calling, memory, and conversation management.',
    tech: ['Claude Agent SDK', 'Anthropic SDK', 'BullMQ', 'Tool Calling', 'Streaming'],
    contrib: 'Architected the agent message queue system and tool registration framework. Integrated Claude Agent SDK with custom tool definitions.'
  },
  'colleague-chat-extension': {
    title: 'Browser Extension',
    desc: 'Chrome extension injecting AI capabilities into 3rd-party LMS pages. Handles DOM injection, content extraction, streaming AI responses, and runtime messaging.',
    tech: ['Preact', 'webextension-polyfill', 'MutationObserver', 'Content Scripts', 'Shadow DOM', 'SSE Parsing'],
    contrib: 'Built the injection engine with FSM lifecycle management. Achieved 98%+ mount success rate across 10+ platforms using multi-anchor feature extraction.'
  },
  'colleague-connect': {
    title: 'Education Data Sync',
    desc: 'OneRoster and Clever data synchronization service. Pulls student, class, and enrollment data from School Information Systems.',
    tech: ['OneRoster API', 'Clever API', 'OAuth 2.0', 'Batch Processing'],
    contrib: 'Implemented the data sync pipeline and conflict resolution logic for multi-source enrollment data.'
  },
  'colleague-processes': {
    title: 'Batch Processing Pipeline',
    desc: 'Background service handling AI content generation, slide creation, podcast generation, and bulk operations via BullMQ job queues.',
    tech: ['BullMQ', 'Puppeteer', 'node-cron', 'Elasticsearch', 'Redis'],
    contrib: 'Designed the job queue architecture. Built workers for AI slide generation, PDF processing, and scheduled analytics aggregation.'
  },
  'colleague-pptist': {
    title: 'Slide Editor',
    desc: 'Vue 3-based presentation editor (forked from PPTist) with AI-powered slide generation, animations, and export capabilities.',
    tech: ['Vue 3', 'TypeScript', 'Canvas API', 'AI Generation'],
    contrib: 'Integrated AI slide generation pipeline. Connected with backend for template management and export workflows.'
  }
};
```

JS click handler:
- On module block click: populate modal content, show overlay
- On overlay click or ESC key: hide overlay
- On close button click: hide overlay

**Step 6: Verify in browser**

Expected: Architecture diagram with 7 clickable modules. Click opens glassmorphism modal with details. ESC closes.

**Step 7: Commit**

```bash
git add html/index.html
git commit -m "feat: add interactive architecture diagram with clickable module modals"
```

---

## Task 6: Technical Deep Dives Section

**Files:**
- Modify: `html/index.html`

**Step 1: Build 3 deep-dive cards**

In `#deep-dives` section:
- Container: `max-w-6xl mx-auto px-4 py-24`
- Title: "Technical Deep Dives"
- Grid: `grid grid-cols-1 lg:grid-cols-3 gap-8 mt-12`

Card 1 — SSE Streaming AI Pipeline:
- Icon: `radio` (Lucide)
- Problem: "WebSocket-based AI responses suffered frequent disconnections in unstable school networks, causing replies to disappear mid-stream."
- Solution: "Migrated to SSE with backend flow control, heartbeat keepalive, and a client-side FSM chunk aggregator managing Connecting → Streaming → Done/Error states."
- Result: "80% fewer disconnections, TTFB < 200ms, 99%+ connection success rate."

Card 2 — Browser Extension DOM Injection:
- Icon: `puzzle` (Lucide)
- Problem: "3rd-party LMS pages (SPAs) with frequent DOM changes caused extension UI to disappear or mount incorrectly."
- Solution: "Built MutationObserver-based injection with multi-anchor feature extraction and FSM lifecycle (Searching → Injecting → Mounted → Validating)."
- Result: "98%+ mount success rate across 10+ platforms, < 300ms render latency."

Card 3 — Multi-Provider AI Orchestration:
- Icon: `git-branch` (Lucide)
- Problem: "Single-provider dependency created SPOF risk, uncontrollable costs, and inability to leverage different model strengths."
- Solution: "Designed a Provider-agnostic adapter layer with dynamic routing based on task type, user context, and real-time load. Built fallback chains with circuit breakers."
- Result: "Zero downtime during provider outages, optimized cost via intelligent model selection."

Each card layout:
- `glass-card p-8 hover:-translate-y-1 transition-all duration-300`
- Icon + Title at top
- Three sub-sections with labels: "Challenge", "Solution", "Result"
- Result in green accent text (`text-emerald-600`)

**Step 2: Verify in browser**

Expected: 3 cards side-by-side on desktop, stacked on mobile, with clear problem/solution/result structure.

**Step 3: Commit**

```bash
git add html/index.html
git commit -m "feat: add technical deep dives section with 3 challenge cards"
```

---

## Task 7: Technology Stack + Role & Impact + Footer

**Files:**
- Modify: `html/index.html`

**Step 1: Build tech stack section**

In `#tech-stack` section:
- Container: `max-w-6xl mx-auto px-4 py-24`
- Title: "Technology Stack"
- 5 category groups, each with a label and a flex-wrap row of tech pills

Categories and items:
- **Backend**: Node.js, Express 5, GraphQL, Apollo Server, Redis, Elasticsearch, BullMQ, Socket.IO, SSE
- **Frontend**: React 18, TypeScript, Vite, Apollo Client, Redux Toolkit, MUI, Tailwind CSS, Plate.js
- **AI**: OpenAI, Anthropic Claude, AWS Bedrock, Google GenAI, Tool Calling, Streaming
- **Extension**: Preact, webextension-polyfill, MutationObserver, Shadow DOM, Runtime Messaging, PDF.js
- **DevOps**: Yarn 4 Monorepo, ESLint, Prettier, Husky, GraphQL Codegen, Docker, Jenkins

Each tech pill: `bg-white/50 backdrop-blur px-3 py-1.5 rounded-lg text-sm font-medium text-slate-700 border border-slate-200`
Category label: `text-indigo-500 font-semibold text-sm uppercase tracking-wider mb-3`

**Step 2: Build role & impact section**

In `#impact` section:
- Container: `max-w-6xl mx-auto px-4 py-24`
- Title: "My Role & Impact"
- Role badge: "Foundational Technical Owner / Hands-on Technical Lead"

Left column (decisions list):
- "Designed multi-module monorepo with shared TypeScript types and unified tooling"
- "Architected Provider-agnostic AI orchestration layer supporting 4+ providers"
- "Chose SSE over WebSocket for AI streaming — lighter, native reconnection, HTTP-compatible"
- "Built browser extension injection engine for hostile 3rd-party environments"

Right column (metrics):
- 3 metric cards in a vertical stack:
  - `< 200ms` — "First-token latency (TTFB)"
  - `98%+` — "Extension injection success rate"
  - `80%` — "Reduction in streaming disconnections"

Quote block at bottom:
- `glass-card p-6 border-l-4 border-l-indigo-400 italic`
- "I don't just add features inside an existing system. I turn complicated problems into systems, systems into products, and products into something that can keep evolving."

**Step 3: Build footer**

In `#footer` section:
- Compact footer: `py-12 text-center`
- "Built by Bruce Chi" — `text-slate-500`
- Purpose note: "Designed as a technical portfolio showcase"
- Optional: small links row (GitHub, LinkedIn, Email) — just text placeholders

**Step 4: Verify in browser**

Expected: Tech stack pills render correctly, impact section has balanced 2-column layout, metrics stand out, footer is clean.

**Step 5: Commit**

```bash
git add html/index.html
git commit -m "feat: add tech stack, impact section, and footer"
```

---

## Task 8: Scroll Animations + Polish

**Files:**
- Modify: `html/index.html`

**Step 1: Add scroll-triggered fade-in animations**

In `<style>`:
```css
.section-animate {
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 0.6s ease-out, transform 0.6s ease-out;
}
.section-animate.visible {
  opacity: 1;
  transform: translateY(0);
}
@media (prefers-reduced-motion: reduce) {
  .section-animate {
    opacity: 1;
    transform: none;
    transition: none;
  }
}
```

In `<script>`:
```javascript
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('.section-animate').forEach(el => observer.observe(el));
```

Add `section-animate` class to the inner content container of each section (NOT the section itself, to avoid hiding scroll targets).

**Step 2: Add staggered animation for cards**

For card grids, add `transition-delay` via inline style:
- Card 1: `transition-delay: 0ms`
- Card 2: `transition-delay: 100ms`
- Card 3: `transition-delay: 200ms`
- etc.

**Step 3: Polish hover states**

Verify all interactive elements have:
- `cursor-pointer` where clickable
- `transition-all duration-300` for smooth transitions
- No layout shift on hover (only transform/shadow/color changes)

**Step 4: Test responsive breakpoints**

Open in browser, test at:
- 375px (mobile) — single column, hamburger nav
- 768px (tablet) — 2-col grids
- 1024px (desktop) — full layout
- 1440px (large) — centered max-width

**Step 5: Run pre-delivery checklist**

Verify per design spec Section 7:
- [ ] No emojis as icons
- [ ] All icons from Lucide
- [ ] cursor-pointer on clickable elements
- [ ] Transitions 150-300ms
- [ ] Text contrast >= 4.5:1
- [ ] prefers-reduced-motion respected
- [ ] No horizontal scroll on mobile
- [ ] Nav not hiding content

**Step 6: Commit**

```bash
git add html/index.html
git commit -m "feat: add scroll animations, responsive polish, and accessibility checks"
```

---

## Task 9: Final Review + Screenshot Verification

**Files:**
- No new files

**Step 1: Full page walkthrough**

Open `html/index.html` in browser. Scroll through entire page verifying:
1. Hero renders centered with tags and bouncing arrow
2. Overview stats and capabilities load with fade-in
3. Architecture diagram modules are clickable, modals work, ESC closes
4. Deep dives show 3 cards with clear problem/solution/result
5. Tech stack pills render in categorized groups
6. Impact section shows decisions + metrics + quote
7. Footer is clean and minimal

**Step 2: Cross-check against design spec**

Compare rendered page against `html/docs/design-spec.en.md` section by section. Fix any deviations.

**Step 3: Final commit**

```bash
git add -A html/
git commit -m "feat: complete portfolio showcase SPA - ready for review"
```

---

## Summary

| Task | Description | Estimated Complexity |
|------|-------------|---------------------|
| 1 | HTML scaffold + design system | Low |
| 2 | Floating glass navbar | Medium |
| 3 | Hero section | Low |
| 4 | Project overview (stats + capabilities) | Medium |
| 5 | Interactive architecture diagram + modals | High |
| 6 | Technical deep dives (3 cards) | Medium |
| 7 | Tech stack + impact + footer | Medium |
| 8 | Scroll animations + responsive polish | Medium |
| 9 | Final review + verification | Low |
