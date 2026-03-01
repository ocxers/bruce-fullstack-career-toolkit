# Ashby Resume SPA v2 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build `html/ashby-resume-v2.html` — an Ashby brand-mirror resume SPA using Ashby's actual design tokens (`#473BCE`, 8px spacing, multi-layer shadows, 8px radius cards), Google Fonts (Inter + Lora), full LinkedIn recommendations, and color PDF export.

**Architecture:** Single self-contained HTML file with inline `<style>` and `<script>`. Google Fonts loaded via `<link>`. All content from v1 (`html/ashby-resume.html`) re-skinned with Ashby's design language per the design doc at `docs/plans/2026-03-01-ashby-resume-v2-design.md`. No build tools or external JS dependencies.

**Tech Stack:** HTML5, CSS3 (custom properties, grid, clamp, @media print), vanilla JS, Google Fonts (Inter 400/500/600/700, Lora 400/400i)

---

### Task 1: Create the v2 smoke test

**Files:**
- Create: `tests/ashby-resume-v2.test.mjs`

**Step 1: Write the failing test**

```javascript
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const repoRoot = process.cwd();
const htmlPath = path.join(repoRoot, 'html', 'ashby-resume-v2.html');

function readHtml() {
  return fs.readFileSync(htmlPath, 'utf8');
}

test('v2 page exists', () => {
  assert.equal(fs.existsSync(htmlPath), true, 'expected html/ashby-resume-v2.html to exist');
});

test('v2 page contains all required sections', () => {
  const html = readHtml();
  assert.match(html, /<h1[^>]*>[\s\S]*Bruce Chi[\s\S]*<\/h1>/);
  assert.match(html, /data-section="why-ashby"/);
  assert.match(html, /data-section="selected-impact"/);
  assert.match(html, /data-section="case-study"/);
  assert.match(html, /data-section="experience"/);
  assert.match(html, /data-section="recommendations"/);
  assert.match(html, /data-section="working-style"/);
  assert.match(html, /id="export-pdf"/);
});

test('v2 page includes full recommendation text', () => {
  const html = readHtml();
  const n = html.replace(/\s+/g, ' ');

  // Cece Lee Arnold
  assert.match(n, /Cece Lee Arnold/);
  assert.match(n, /ShengXing was a great employee and always tried his best to fulfill requirements/);
  assert.match(n, /He also has his own ideas and viewpoints/);
  assert.match(n, /Best of luck!/);

  // Rui Min
  assert.match(n, /Rui Min/);
  assert.match(n, /We worked together on bringing up a new startup company/);
  assert.match(n, /D(?:&amp;|&)D UI into responsive pages/);
  assert.match(n, /I highly recommend him/);

  // Jian (Kevin) He
  assert.match(n, /Jian \(Kevin\) He/);
  assert.match(n, /ShengXing worked for me as a Senior Software Engineer since 2018/);
  assert.match(n, /frontend\/backend development and DevOps \(YES! A fullstack master\)/);
  assert.match(n, /He would be an asset to have on any team\. Highly recommend!/);
});

test('v2 page uses Ashby brand tokens', () => {
  const html = readHtml();
  // Ashby primary purple
  assert.match(html, /#473BCE/i, 'expected Ashby primary purple #473BCE');
  // 8px-based radius
  assert.match(html, /--radius:\s*8px/, 'expected 8px card radius');
  // 980px container
  assert.match(html, /--container:\s*980px/, 'expected 980px container');
  // Google Fonts loaded
  assert.match(html, /fonts\.googleapis\.com/, 'expected Google Fonts link');
  // Lora serif for quotes
  assert.match(html, /Lora/i, 'expected Lora serif font');
});

test('v2 page is print-aware with color export', () => {
  const html = readHtml();
  assert.match(html, /@media print/);
  assert.match(html, /window\.print\(\)/);
  assert.match(html, /data-print-hide/);
  assert.match(html, /print-color-adjust:\s*exact/);
});
```

**Step 2: Run test to verify it fails**

Run: `cd /Users/chi/360/MyWork/bruce-fullstack-career-toolkit && node --test tests/ashby-resume-v2.test.mjs`
Expected: FAIL — `html/ashby-resume-v2.html` does not exist yet.

**Step 3: Commit**

```bash
git add tests/ashby-resume-v2.test.mjs
git commit -m "test: add v2 ashby resume smoke tests with brand token checks"
```

---

### Task 2: Build the complete v2 HTML page

**Files:**
- Create: `html/ashby-resume-v2.html`

**Step 1: Create the full page**

Build `html/ashby-resume-v2.html` as a single self-contained HTML file. Use the v1 at `html/ashby-resume.html` as content reference — the copy/text stays the same, but the entire visual system changes to match Ashby's brand.

Key CSS changes from v1 (all specified in `docs/plans/2026-03-01-ashby-resume-v2-design.md`):

**Design tokens (`:root`):**
```css
:root {
  --primary: #473BCE;
  --primary-dark: #3F34BC;
  --primary-darkest: #0C092A;
  --primary-soft: #EEEDF9;
  --primary-bg: #FCFCFE;
  --accent-pink: hsla(315, 95%, 68%, 1);
  --ink: #141415;
  --body: #717075;
  --muted: #9C9CA0;
  --border: #E8E8EA;
  --surface: #FFFFFF;
  --radius-sm: 6px;
  --radius: 8px;
  --radius-lg: 16px;
  --radius-full: 9999px;
  --container: 980px;
  --shadow-card: 0 1px 3px rgba(0,0,0,0.04), 0 6px 16px rgba(0,0,0,0.06);
  --font-sans: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-serif: "Lora", Georgia, serif;
}
```

**Typography:**
- H1: `clamp(40px, 5.5vw, 64px)`, weight 600 (Inter doesn't have 575, closest is 600), line-height 1.1, tracking -0.04em
- H2: `clamp(26px, 3.5vw, 38px)`, weight 600, line-height 1.15, tracking -0.03em
- H3: 20px, weight 600, line-height 1.2, tracking -0.02em
- Body: 16px, weight 400, line-height 1.6
- `.quote` (recommendation text): `font-family: var(--font-serif)`, 18px, line-height 1.75

**Buttons:**
- Primary (`.btn-primary`): `background: linear-gradient(180deg, #5a4fd4 0%, #473BCE 50%, #6E59E8 100%)`, `box-shadow: inset 0 1px 0 rgba(255,255,255,0.2), 0 1px 2px rgba(71,59,206,0.3)`, `border-radius: var(--radius-sm)`, color white, font-weight 500, padding 10px 20px
- Secondary (`.btn-secondary`): transparent bg, `border: 1px solid var(--border)`, `border-radius: var(--radius-sm)`, color `--ink`

**Cards:**
- background: `var(--surface)`, border: `1px solid var(--border)`, border-radius: `var(--radius)` (8px), box-shadow: `var(--shadow-card)`

**Metric numbers:**
- color: `var(--primary)` instead of v1's `var(--ink)`, weight 700

**Recommendation cards:**
- Left border accent: `border-left: 3px solid var(--primary)`
- Quote font: `var(--font-serif)`

**Navigation:**
- Height: 60px (not v1's 72px)
- Export button uses `.btn-primary` gradient style

**Container:** 980px (not v1's 1180px)

**Background:** Single subtle purple tint: `radial-gradient(circle at top left, rgba(71, 59, 206, 0.06), transparent 40%)`

**Pills:** `border-radius: var(--radius-full)` (same as v1)

**Google Fonts `<link>` in `<head>`:**
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:ital,wght@0,400;1,400&display=swap" rel="stylesheet">
```

**HTML structure stays identical to v1** — same sections, same `data-section` attributes, same `id` values, same content text, same recommendations. Only CSS classes and values change.

**Step 2: Run test to verify it passes**

Run: `cd /Users/chi/360/MyWork/bruce-fullstack-career-toolkit && node --test tests/ashby-resume-v2.test.mjs`
Expected: All 5 tests PASS.

**Step 3: Commit**

```bash
git add html/ashby-resume-v2.html
git commit -m "feat: build ashby brand-mirror resume spa v2"
```

---

### Task 3: Visual verification and print test

**Files:**
- Verify: `html/ashby-resume-v2.html`

**Step 1: Start a local server and open in browser**

Run: `cd /Users/chi/360/MyWork/bruce-fullstack-career-toolkit && python3 -m http.server 4174 &`
Then use Playwright MCP to navigate to `http://127.0.0.1:4174/html/ashby-resume-v2.html`

**Step 2: Take a screenshot to verify visual output**

Use Playwright `browser_take_screenshot` to capture the rendered page. Verify:
- Ashby purple (`#473BCE`) is visible in buttons, accents, metric numbers
- Cards have 8px radius (noticeably less rounded than v1's 20px)
- Container is narrower than v1 (980px vs 1180px)
- Recommendations use serif font (Lora)
- Navigation is 60px height

**Step 3: Verify PDF export button works**

Click the "Export PDF" button via Playwright and verify `window.print()` is triggered. Also verify the `@media print` styles are present by checking the page source.

**Step 4: Stop the local server**

Run: `kill %1` or `pkill -f "python3 -m http.server 4174"`

**Step 5: Commit any fixes**

If visual issues are found, fix them and commit:
```bash
git add html/ashby-resume-v2.html
git commit -m "fix: polish ashby resume v2 visual details"
```

---

### Task 4: Final verification

**Files:**
- Verify: `html/ashby-resume-v2.html`
- Verify: `tests/ashby-resume-v2.test.mjs`

**Step 1: Run the full test suite**

Run: `cd /Users/chi/360/MyWork/bruce-fullstack-career-toolkit && node --test tests/ashby-resume-v2.test.mjs`
Expected: All tests PASS.

**Step 2: Run the v1 tests to ensure no regression**

Run: `cd /Users/chi/360/MyWork/bruce-fullstack-career-toolkit && node --test tests/ashby-resume.test.mjs`
Expected: All tests PASS (v1 untouched).

**Step 3: Requirements checklist**

Confirm all design doc requirements:
- [ ] Ashby primary purple `#473BCE` used throughout
- [ ] 8px card radius (not v1's 20px)
- [ ] 980px container (not v1's 1180px)
- [ ] 60px nav height (not v1's 72px)
- [ ] Multi-layer card shadows
- [ ] Google Fonts: Inter + Lora loaded
- [ ] Lora serif used for recommendation quotes
- [ ] Purple gradient buttons with inset shadow
- [ ] All three full recommendation texts present
- [ ] `@media print` with `print-color-adjust: exact`
- [ ] Export PDF button triggers `window.print()`
- [ ] Responsive at 1024px and 720px breakpoints
- [ ] `prefers-reduced-motion` respected

**Step 4: Commit**

```bash
git add -A
git commit -m "feat: deliver ashby resume spa v2 with brand-mirror design"
```
