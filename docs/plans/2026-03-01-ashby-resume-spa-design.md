# Design: Ashby Resume SPA

> Date: 2026-03-01
> Status: Approved
> Author: Bruce Chi + Codex

## Decision Summary

- **Direction**: Screen-first Resume SPA with dedicated PDF export behavior
- **Language**: English
- **Audience**: Ashby hiring manager and Product Engineer interviewers
- **Visual Style**: Modern minimal, Ashby-inspired, light theme, restrained purple accents
- **Implementation**: Self-contained HTML/CSS/JS with no external runtime dependencies
- **Recommendations**: Include the full text of all three LinkedIn recommendations from the supplied image
- **PDF Strategy**: Same content source, print-optimized layout and export flow, not pixel-identical to SPA

## Goals

1. Present Bruce Chi as a product-minded full-stack engineer who matches the Ashby Product Engineer role.
2. Emphasize ownership, ambiguity handling, customer-problem framing, and long-term technical leverage.
3. Showcase Colleague AI as the flagship case study, with KYC experience as an additional proof point.
4. Provide a polished single-page experience that is strong enough to share as a link.
5. Support export to a refined color PDF that reads like a professional resume rather than a raw webpage print.

## Content Strategy

The page will not mimic a traditional chronology-first resume. It will use a narrative structure closer to Ashby's product and careers writing:

1. **Hero**
   Clear positioning statement tied to the JD: full-stack, product-minded, typed systems, end-to-end ownership.

2. **Why Me For Ashby**
   Short proof cards for:
   - End-to-end ownership
   - Ambiguous product work
   - Full-stack execution
   - Leverage through abstractions and tooling

3. **Selected Impact**
   Quantified outcomes from KYC and Colleague AI.

4. **Flagship Case Study: Colleague AI**
   Problem -> design decisions -> system design -> outcomes.

5. **Experience**
   Compressed timeline with only the most relevant details.

6. **Recommendations**
   Three testimonial blocks with full recommendation text, attribution, and role context.

7. **Core Stack / Working Style / Contact**
   Closing summary for both screen viewing and PDF export.

## Visual System

### Tone

- Calm, high-trust, product-company aesthetic
- Minimal decoration
- Clear hierarchy through type scale, spacing, and contrast
- White and warm-neutral surfaces with purple as accent only

### Colors

- Background: `#fcfcfe`
- Card background: `#ffffff`
- Heading text: `#16161a`
- Body text: `#5f6370`
- Muted text: `#878c98`
- Accent purple: `#4f46e5`
- Accent purple soft: `#eef0ff`
- Border: `#e7e9ee`
- Success green: `#0f9f6e`

### Typography

- Use a local/system sans stack to avoid network dependency during export
- Large hero headline with tight tracking
- Comfortable paragraph width for narrative sections
- Small uppercase section labels for wayfinding

## Layout Rules

- Desktop: centered container with wide margins and generous spacing
- Mobile: single-column stack with consistent rhythm
- Navigation: compact sticky top bar with section anchors and export action
- Cards: subtle border + low elevation only
- Animations: minimal and optional; must respect reduced-motion preferences

## Recommendations Handling

Recommendations will appear as a dedicated proof section after experience. Each recommendation card will include:

- Recommender name
- Role/company
- Relationship note
- Full recommendation text from the image

The copy will be preserved in full rather than excerpted.

## PDF Export Strategy

- Hide navigation, interactive affordances, and screen-only decorations in print
- Tighten spacing, reduce card padding, and normalize typography for multi-page reading
- Preserve color accents for headings, pills, and key metrics
- Keep background colors and borders printer-friendly
- Export button in SPA triggers a scriptable print/PDF workflow

## Accessibility and Quality Bar

- Semantic headings and landmarks
- Visible keyboard focus states
- Sufficient text contrast
- No dependency on remote CSS or fonts
- Print CSS must avoid clipped cards and orphaned headings

## Deliverables

1. SPA page at `html/ashby-resume.html`
2. Browser-level smoke test(s)
3. PDF export script or documented command path
4. Generated PDF artifact in the repository output area
