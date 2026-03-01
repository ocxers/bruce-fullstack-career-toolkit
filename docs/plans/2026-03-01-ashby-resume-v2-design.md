# Design: Ashby Resume SPA v2 — Brand Mirror

> Date: 2026-03-01
> Status: Approved
> Author: Bruce Chi + Claude

## Decision Summary

- **Direction**: Ashby brand-mirror SPA that looks like a natural extension of ashbyhq.com
- **File**: `html/ashby-resume-v2.html`
- **Language**: English
- **Audience**: Ashby hiring manager and Product Engineer interviewers
- **Visual Style**: Ashby design token system — purple `#473BCE`, 8px spacing, multi-layer shadows
- **Implementation**: Self-contained HTML/CSS/JS, Google Fonts for Inter + Lora
- **Recommendations**: Full text of all three LinkedIn recommendations
- **PDF Strategy**: `window.print()` with print-aware CSS, color-preserved

## Design Tokens

| Token | Value | Ashby Reference |
|-------|-------|-----------------|
| `--primary` | `#473BCE` | Primary 10 |
| `--primary-dark` | `#3F34BC` | Primary 11 |
| `--primary-darkest` | `#0C092A` | Primary 13 |
| `--primary-soft` | `#EEEDF9` | Primary 3 |
| `--primary-bg` | `#FCFCFE` | Primary 1 |
| `--accent-pink` | `hsla(315, 95%, 68%, 1)` | Pink 9 |
| `--ink` | `#141415` | Gray 12 |
| `--body` | `#717075` | text-default |
| `--muted` | `#9C9CA0` | text-muted |
| `--border` | `#E8E8EA` | Gray 6 |
| `--surface` | `#FFFFFF` | White |
| `--radius-sm` | `6px` | Buttons |
| `--radius` | `8px` | Cards |
| `--radius-lg` | `16px` | Large panels |
| `--radius-full` | `9999px` | Pills |
| `--container` | `980px` | Normal container |
| `--space-unit` | `8px` | Base spacing |

## Typography

```
--font-sans: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
--font-serif: "Lora", "Georgia", serif;
```

- Sans (Inter): all body, headings, navigation — approximates TTNormsPro
- Serif (Lora): recommendation quotes only — approximates Signifier
- Loaded via Google Fonts `<link>` with system fallback

### Type Scale

| Element | Size | Weight | Line-height | Tracking |
|---------|------|--------|-------------|----------|
| H1 | clamp(40px, 5.5vw, 64px) | 575 | 1.1 | -0.04em |
| H2 | clamp(26px, 3.5vw, 38px) | 575 | 1.15 | -0.03em |
| H3 | 20px | 575 | 1.2 | -0.02em |
| Body | 16px | 400 | 1.6 | normal |
| Lead | clamp(18px, 2vw, 22px) | 400 | 1.5 | normal |
| Label | 12px | 700 | 1 | 0.1em |
| Quote | 18px (serif) | 400 | 1.75 | normal |

## Layout

### Structure
```
Fixed Header (60px)
Hero (2-column: copy 1.3fr + sidebar panel 0.7fr)
Why Ashby (4-column card grid)
Impact (4-column metric cards)
Case Study (2-column: story + sidebar)
Experience (stacked timeline cards)
Recommendations (stacked quote cards)
Stack & Style (3-column cards)
Footer (contact card)
```

### Container: 980px centered
### Breakpoints: 1024px (tablet), 720px (mobile)

## Key Visual Elements

### Buttons
- **Primary**: Purple-to-pink gradient with inset highlight shadow, 6px radius
- **Secondary**: Ghost style — transparent bg, 1px border, 6px radius

### Cards
- White background, 1px border `--border`, 8px radius
- Shadow: `0 1px 3px rgba(0,0,0,0.04), 0 6px 16px rgba(0,0,0,0.06)`

### Metric Cards
- Large number in `--primary` color (not `--ink`)
- 575 weight, tight tracking

### Recommendation Cards
- Avatar circle with initials (purple-soft bg)
- Name + role + relationship in sans
- Quote text in Lora serif, 18px, with decorative left border accent

### Navigation
- 60px fixed header with backdrop blur
- Section anchor links + Export PDF button (primary gradient)

## Content Sections

### 1. Hero
- Eyebrow: "Product Engineer Application"
- H1: Clear positioning tied to Ashby JD
- Lead paragraph + sub-copy
- CTA buttons: "Read the flagship case study" + "View experience"
- Pill row: React, TypeScript, Node.js, GraphQL, Applied AI, SSE, Product ownership

### 2. Why Me For Ashby
- 4 cards: End-to-end ownership, Comfort with ambiguity, Full-stack range, Leverage through systems

### 3. Selected Impact
- 4 metric cards: 97% faster dev startup, 80% fewer disconnects, <200ms TTFB, 50% faster onboarding

### 4. Case Study: Colleague AI
- Problem statement, what I owned (bulleted), architecture decisions, outcomes, core tech tags

### 5. Experience
- KYC (Jul 2022 - Present), Colleague AI (2022-2026), Trendalytics (2018-2020), Earlier career (2007-2017)

### 6. Recommendations (full text)

**Cece Lee Arnold** — GTM @ chord | former CEO @ Trendalytics (Acquired)
> August 9, 2022 · Cece managed Chi directly

ShengXing was a great employee and always tried his best to fulfill requirements and understand the business use case he was working on. He also has his own ideas and viewpoints, which is a great trait for someone who wants input and not just execution. :)

Best of luck!

**Rui Min** — Principal Machine Learning Engineer, Comcast
> June 24, 2020 · Rui managed Chi directly

We worked together on bringing up a new startup company. Chi is very talented, knowledgeable and hard-working; always willing to put in the extra hours to meet deadlines when the situation demanded it. He was a pleasure to work with and got along well with everyone in the team. He also took on the challenge to build a system that can convert D&D UI into responsive pages and the results were amazing.

I highly recommend him.

**Jian (Kevin) He** — Co-Founder at Colleague AI
> June 16, 2020 · Jian (Kevin) managed Chi directly

ShengXing worked for me as a Senior Software Engineer since 2018. His responsibilities included frontend/backend development and DevOps (YES! A fullstack master). ShengXing proved himself to be an invaluable team member with his solid problem solving and technical skills. Rest of team was always impressed by his ability to not only complete the task ahead of schedule but also offer better alternative solutions and work seamless with business team to refine the requirements. ShengXing takes his work very seriously and keep learning latest technologies. He would be an asset to have on any team. Highly recommend!

### 7. Core Stack & Working Style
- 3 cards: Build, Integrate, Operate — each with tech tags

### 8. Footer
- Name, tagline, email, LinkedIn

## PDF Export

- `window.print()` triggered by Export PDF button
- `@media print`: hide nav, tighten spacing, remove shadows, preserve colors
- `print-color-adjust: exact` for color output
- `@page { size: A4; margin: 12mm; }`
- Cards: `break-inside: avoid; page-break-inside: avoid;`

## Accessibility

- Semantic HTML5 landmarks and headings
- `aria-label` on navigation and sections
- Visible focus states (3px primary outline)
- Sufficient contrast ratios
- `prefers-reduced-motion` respected

## Deliverables

1. `html/ashby-resume-v2.html` — self-contained SPA
2. Browser smoke tests
3. PDF export via browser print
