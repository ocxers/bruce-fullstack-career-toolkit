# Ashby Resume SPA Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an Ashby-inspired English resume SPA for Bruce Chi, include full recommendations, and support polished color PDF export.

**Architecture:** The implementation uses a self-contained HTML/CSS/JS page under `html/` so it can render offline and export reliably. The page will be verified with a browser-level smoke test and paired with a local export script for PDF generation.

**Tech Stack:** HTML, CSS, vanilla JavaScript, Node.js built-in test runner, Playwright via global install path or fallback local export command

---

### Task 1: Create the failing browser smoke test

**Files:**
- Create: `tests/ashby-resume.test.mjs`
- Create: `tests/helpers/static-server.mjs`

**Step 1: Write the failing test**

```javascript
test('ashby resume page exposes the core sections and full recommendations', async () => {
  const page = await openPage('/html/ashby-resume.html');
  await expect(page.locator('h1')).toContainText('Bruce Chi');
  await expect(page.locator('[data-section=\"recommendations\"]')).toContainText('Cece Lee Arnold');
  await expect(page.locator('[data-section=\"recommendations\"]')).toContainText('Rui Min');
  await expect(page.locator('[data-section=\"recommendations\"]')).toContainText('Jian (Kevin) He');
});
```

**Step 2: Run test to verify it fails**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: FAIL because `html/ashby-resume.html` does not exist yet.

**Step 3: Write minimal implementation**

Create the page file and minimal structure needed for the test to load.

**Step 4: Run test to verify it passes**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: PASS for the initial smoke test.

**Step 5: Commit**

```bash
git add tests/ashby-resume.test.mjs tests/helpers/static-server.mjs html/ashby-resume.html
git commit -m "test: add ashby resume smoke test"
```

### Task 2: Build the SPA content and styling

**Files:**
- Modify: `html/ashby-resume.html`
- Test: `tests/ashby-resume.test.mjs`

**Step 1: Write the failing test**

Add assertions for:
- hero positioning copy
- Ashby-fit proof cards
- flagship Colleague AI case study section
- experience section
- export PDF control

**Step 2: Run test to verify it fails**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: FAIL on missing sections or controls.

**Step 3: Write minimal implementation**

Implement the full SPA layout with offline-safe CSS, semantic sections, and anchored navigation.

**Step 4: Run test to verify it passes**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: PASS with all required sections present.

**Step 5: Commit**

```bash
git add html/ashby-resume.html tests/ashby-resume.test.mjs
git commit -m "feat: build ashby-inspired resume spa"
```

### Task 3: Add print layout and PDF export script

**Files:**
- Modify: `html/ashby-resume.html`
- Create: `scripts/export-ashby-resume-pdf.mjs`
- Test: `tests/ashby-resume.test.mjs`

**Step 1: Write the failing test**

Add assertions that:
- the page exposes an `Export PDF` control
- the document includes print-specific markers such as `@media print`
- screen-only navigation is marked for hiding in print

**Step 2: Run test to verify it fails**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: FAIL because print/export support is incomplete.

**Step 3: Write minimal implementation**

Add print CSS to the page and implement a local export script that renders the HTML and writes a PDF artifact.

**Step 4: Run test to verify it passes**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: PASS for the export-related checks.

**Step 5: Commit**

```bash
git add html/ashby-resume.html scripts/export-ashby-resume-pdf.mjs tests/ashby-resume.test.mjs
git commit -m "feat: add ashby resume pdf export flow"
```

### Task 4: Generate and verify the PDF artifact

**Files:**
- Create: `output/ashby-resume.pdf`
- Modify: `scripts/export-ashby-resume-pdf.mjs` if needed

**Step 1: Write the failing test**

Add a verification step outside the unit test that the export command creates a non-empty PDF file.

**Step 2: Run export to verify it fails or is blocked**

Run: `node scripts/export-ashby-resume-pdf.mjs`
Expected: Either a missing-browser error or no output PDF yet.

**Step 3: Write minimal implementation**

Resolve the export path with the locally available browser/runtime and generate the PDF.

**Step 4: Run export to verify it passes**

Run: `node scripts/export-ashby-resume-pdf.mjs`
Expected: `output/ashby-resume.pdf` exists and has non-zero size.

**Step 5: Commit**

```bash
git add scripts/export-ashby-resume-pdf.mjs output/ashby-resume.pdf
git commit -m "build: generate ashby resume pdf artifact"
```

### Task 5: Final verification

**Files:**
- Verify: `html/ashby-resume.html`
- Verify: `tests/ashby-resume.test.mjs`
- Verify: `scripts/export-ashby-resume-pdf.mjs`
- Verify: `output/ashby-resume.pdf`

**Step 1: Run the targeted test suite**

Run: `node --test tests/ashby-resume.test.mjs`
Expected: PASS

**Step 2: Run the export command**

Run: `node scripts/export-ashby-resume-pdf.mjs`
Expected: PDF generated successfully

**Step 3: Manually inspect rendered output if browser tooling is available**

Run: `python3 -m http.server 4173`
Then open `http://127.0.0.1:4173/html/ashby-resume.html`

**Step 4: Review requirements checklist**

Confirm:
- English only
- Ashby-inspired modern minimal style
- JD-aligned positioning
- Full recommendation text included
- Export-to-PDF support implemented

**Step 5: Commit**

```bash
git add html/ashby-resume.html tests/ashby-resume.test.mjs scripts/export-ashby-resume-pdf.mjs output/ashby-resume.pdf
git commit -m "feat: deliver ashby resume spa and pdf export"
```
