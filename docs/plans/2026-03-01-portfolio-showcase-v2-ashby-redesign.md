# Design: Portfolio Showcase V2 — Ashby-Faithful Redesign

> Date: 2026-03-01
> Status: Approved
> Author: Bruce Chi + Claude

## Decision Summary

- **Direction**: Complete redesign to faithfully replicate ashbyhq.com's visual design system
- **Font**: Inter (variable, Google Fonts) — closest free alternative to TTNormsPro
- **Colors**: Ashby purple #473BCE, text #141415, background #FCFCFE
- **Cards**: White + elevation box-shadow, no glassmorphism
- **Animations**: None (no scroll-trigger). Hover transitions only (150-250ms)
- **Modal**: Removed. Architecture modules displayed as always-visible full cards
- **Navbar**: Fixed 60px, solid background, no glass effect

## Design System

### Colors

| Usage | Value | Description |
|-------|-------|-------------|
| Primary | `#473BCE` | Ashby purple |
| Primary Light | `#5246D8` | Hover state |
| Primary Lightest | `#F3F2FF` | Tag backgrounds |
| Background | `#FCFCFE` | Page background (near-white with purple tint) |
| Card BG | `#FFFFFF` | Pure white cards |
| Text Heading | `#141415` | Headlines, bold text |
| Text Body | `#64646B` | Body text |
| Text Muted | `#9D9DA5` | Secondary text, labels |
| Success | `#10B981` | Metrics, results (kept emerald for portfolio impact) |

### Typography

| Usage | Font | Weight | Size | Line Height | Letter Spacing |
|-------|------|--------|------|-------------|----------------|
| H1 | Inter | 575 | 3.25rem (52px) | 1.15 | -0.04em |
| H2 | Inter | 575 | 2.25rem (36px) | 1.15 | -0.025em |
| H3 | Inter | 500 | 1.25rem (20px) | 1.3 | -0.025em |
| Body | Inter | 400 | 1rem (16px) | 1.5 | -0.008em |
| Small | Inter | 400 | 0.875rem (14px) | 1.5 | -0.008em |
| Label | Inter | 500 | 0.75rem (12px) | 1.5 | 0.06em |

### Elevation Shadows

```css
--elevation1: 0 0 1px rgba(20,20,21,0.18), 0 2px 3px -2px rgba(20,20,21,0.3);
--elevation2: 0 0 1px rgba(20,20,21,0.15), 0 4px 8px -4px rgba(20,20,21,0.2);
```

### Border Radius

- Cards: 12px
- Buttons: 6px
- Tags/pills: 6px

### CTA Button

```css
background: linear-gradient(to bottom, hsl(248deg 65% 60%), #473BCE);
color: white;
padding: 0.625rem 1.25rem;
border-radius: 6px;
box-shadow: inset 0 1px 0 rgba(255,255,255,0.15);
```

## Page Structure

### Navbar (Fixed, 60px)
- Fixed `top: 0`, full-width, 60px height
- Background: `#FCFCFE` (matches page)
- No border-bottom, no shadow, no glass
- Logo left, nav links right
- Mobile: hamburger menu

### Section 1: Hero
- Clean, centered layout
- "TECHNICAL PORTFOLIO" label (uppercase, tracked, muted)
- Large H1: "Full-Stack AI Platform Architecture"
- Subtitle with Bruce Chi name
- Tech tags as pills (primary-lightest bg)
- One gradient CTA button: "Explore Architecture"
- NO decorative blobs, NO bounce arrow

### Section 2: Overview
- 4 stat cards (white, elevation1 shadow, 12px radius)
- 6 capability cards in 3-column grid
- Clean spacing, no glassmorphism

### Section 3: Architecture (Always Visible)
- Three layer groups: User-Facing / Core Backend / Workers & Services
- Each module = full card with:
  - Module name + icon
  - Description
  - Tech stack tags
  - "My Contributions" paragraph
- Connected by section labels only (no CSS lines)

### Section 4: Deep Dives
- 3 Challenge→Solution→Result cards
- White background, elevation1 shadow

### Section 5: Tech Stack
- 5 categorized groups with pill tags
- White pill background, subtle border

### Section 6: Impact
- Architecture decisions (left column, cards with check icons)
- Quantified metrics (right column, large numbers)
- Quote block

### Section 7: Footer
- Clean, centered
- Name, role, links
- Purpose note

## Key Differences from V1

1. ~~Glassmorphism~~ → Solid white + elevation shadow
2. ~~Scroll animations~~ → All content immediately visible
3. ~~Modal popup~~ → Architecture modules always expanded
4. ~~Space Grotesk + DM Sans~~ → Inter variable
5. ~~#6366F1 indigo~~ → #473BCE Ashby purple
6. ~~#F5F3FF violet bg~~ → #FCFCFE near-white
7. ~~Floating glass navbar~~ → Fixed solid navbar
8. ~~Decorative blobs~~ → Clean, no decorations
9. ~~Bounce arrow~~ → CTA button instead
