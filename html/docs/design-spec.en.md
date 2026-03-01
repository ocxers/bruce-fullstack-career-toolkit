# Design Spec: EdTech AI Portfolio Showcase SPA (EN)

> This document defines the complete design specification for the Portfolio Showcase single-page application.

---

## 1. Purpose & Positioning

- **Use case**: Technical portfolio showcase for job interviews
- **Audience**: Hiring managers and technical interviewers
- **Core message**: Demonstrate Bruce Chi's full-stack architecture capabilities and technical leadership in an AI education platform
- **Style**: Glassmorphism + Light Minimalist, referencing ashbyhq.com's modern SaaS aesthetic

## 2. Design System

### Color Palette

| Usage | Value | Description |
|-------|-------|-------------|
| Primary | `#6366F1` (Indigo-500) | Main color for titles, links, emphasis |
| Secondary | `#818CF8` (Indigo-400) | Secondary buttons, hover states |
| CTA | `#10B981` (Emerald-500) | Call-to-action buttons, success metrics |
| Background | `#F5F3FF` (Violet-50) | Page background, soft violet tint |
| Text Primary | `#1E1B4B` (Indigo-950) | Main text, high contrast |
| Text Muted | `#475569` (Slate-600) | Secondary text |
| Glass BG | `rgba(255, 255, 255, 0.70)` | Glassmorphism card background |
| Glass Border | `rgba(255, 255, 255, 0.30)` | Glassmorphism border |

### Typography

| Usage | Font | Mood |
|-------|------|------|
| Headings | Space Grotesk (400-700) | Tech, innovative, modern |
| Body | DM Sans (400-700) | Highly readable, professional |

Google Fonts import:
```
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
```

### Border Radius & Shadows

- Cards: `border-radius: 16px`
- Buttons: `border-radius: 12px`
- Modals: `border-radius: 20px`
- Shadow (default): `0 4px 6px -1px rgba(0,0,0,0.07), 0 2px 4px -1px rgba(0,0,0,0.04)`
- Shadow (hover): `0 10px 15px -3px rgba(0,0,0,0.08), 0 4px 6px -2px rgba(0,0,0,0.04)`

### Glassmorphism Effect

```css
.glass-card {
  background: rgba(255, 255, 255, 0.70);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.30);
  border-radius: 16px;
}
```

### Icons

- Icon library: Lucide Icons (SVG inline)
- No emojis as UI icons
- Consistent sizing: 24x24 (w-6 h-6)

## 3. Page Structure

### Section 1: Hero

- Main title: "Full-Stack AI Platform Architecture"
- Subtitle: "A technical showcase by Bruce Chi"
- Tech tag cloud: TypeScript, Node.js, React, GraphQL, AI Orchestration, SSE, Browser Extension
- Scroll indicator arrow animation at bottom

### Section 2: Project Overview

- One-line project description (anonymized)
- 4 glassmorphism stat cards:
  - 7 Modules (monorepo)
  - 4+ AI Providers (orchestration)
  - 10+ LMS Integrations
  - 50% DX Improvement
- 6-item core capabilities icon grid

### Section 3: Architecture Diagram (Interactive)

- Interactive architecture diagram built with HTML/CSS
- 7 module blocks, grouped: Frontend | Backend | AI | Extensions | Async
- CSS connection lines between modules
- Click module → glassmorphism modal with:
  - Module name + responsibility
  - Core tech stack tags
  - Key personal contributions

### Section 4: Technical Deep Dives

3 glassmorphism cards:
1. **SSE Streaming AI Pipeline** — Problem → Solution → Result
2. **Browser Extension DOM Injection** — Problem → Solution → Result
3. **Multi-Provider AI Orchestration** — Problem → Solution → Result

### Section 5: Technology Stack

Categorized grid:
- Backend: Node.js, Express, GraphQL, Redis, Elasticsearch, BullMQ
- Frontend: React, TypeScript, Vite, Apollo Client
- AI: OpenAI, Anthropic, AWS Bedrock, Google GenAI
- Extension: Preact, MutationObserver, Runtime Messaging
- DevOps: Yarn 4, ESLint, Husky, GraphQL Codegen

### Section 6: My Role & Impact

- Role description: "Foundational Technical Owner"
- 3-4 key architecture decisions
- Quantified metrics: TTFB <200ms, 98%+ injection rate, 80% fewer disconnections
- Highlight quote block

### Section 7: Footer

- "Built by Bruce Chi"
- Contact / Links
- Showcase purpose note

## 4. Interaction Behavior

### Scroll-triggered Animations

- IntersectionObserver watches each section
- On enter viewport: `opacity: 0 → 1`, `translateY(20px → 0)`, `300ms ease-out`
- Disabled when `prefers-reduced-motion` is set

### Architecture Diagram Interaction

- Hover: module block slight lift + shadow deepening
- Click: glassmorphism modal opens
- Modal close: ESC key / click overlay
- Overlay: `background: rgba(0, 0, 0, 0.3)`, `backdrop-filter: blur(4px)`

### Navigation

- Floating sticky navbar at top
- `top: 16px`, glass effect
- Auto-highlights current section on scroll
- Click nav items: `scroll-behavior: smooth`

### Responsive Breakpoints

| Breakpoint | Layout |
|------------|--------|
| 375px (Mobile) | Single column, hamburger nav |
| 768px (Tablet) | Two-column grid |
| 1024px (Desktop) | Full layout |
| 1440px (Large) | max-width 1200px centered |

## 5. Technical Implementation

- Single HTML file with inline CSS + JS
- Tailwind CSS CDN
- Google Fonts CDN (Space Grotesk + DM Sans)
- Lucide Icons CDN
- Pure Vanilla JS, no framework dependencies
- Architecture diagram: HTML/CSS (flexbox + CSS lines), no external images

## 6. Anonymization Rules

| Original | Replaced With |
|----------|---------------|
| Colleague / Colleague Core | [EdTech Platform] |
| Hensun Innovation LLC | [Company] |
| Specific LMS names (Canvas, etc.) | "3rd-party LMS platforms" |

## 7. Pre-Delivery Checklist

### Visual
- [ ] No emojis as icons (use SVG)
- [ ] Icons from consistent set (Lucide)
- [ ] Hover states don't cause layout shift
- [ ] Light mode text contrast >= 4.5:1

### Interaction
- [ ] All clickable elements have `cursor-pointer`
- [ ] Transitions 150-300ms
- [ ] Visible keyboard focus states
- [ ] `prefers-reduced-motion` respected

### Layout
- [ ] Floating nav has edge spacing (not flush)
- [ ] Content not hidden behind fixed nav
- [ ] Responsive at all 4 breakpoints
- [ ] No horizontal scroll on mobile
