import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const repoRoot = process.cwd();
const htmlPath = path.join(repoRoot, 'html', 'ashby-resume.html');
const exportScriptPath = path.join(repoRoot, 'scripts', 'export-ashby-resume-pdf.py');

function readResumeHtml() {
  return fs.readFileSync(htmlPath, 'utf8');
}

test('ashby resume page exists', () => {
  assert.equal(fs.existsSync(htmlPath), true, 'expected html/ashby-resume.html to exist');
});

test('ashby resume page contains the required sections', () => {
  const html = readResumeHtml();

  assert.match(html, /<h1[^>]*>[\s\S]*Bruce Chi[\s\S]*<\/h1>/);
  assert.match(html, /data-section="why-ashby"/);
  assert.match(html, /data-section="selected-impact"/);
  assert.match(html, /data-section="case-study"/);
  assert.match(html, /data-section="experience"/);
  assert.match(html, /data-section="recommendations"/);
  assert.match(html, /id="export-pdf"/);
});

test('ashby resume page includes the full recommendation set', () => {
  const html = readResumeHtml();
  const normalized = html.replace(/\s+/g, ' ');

  assert.match(normalized, /Cece Lee Arnold/);
  assert.match(
    normalized,
    /ShengXing was a great employee and always tried his best to fulfill requirements and understand the business use case he was working on\./,
  );
  assert.match(
    normalized,
    /He also has his own ideas and viewpoints, which is a great trait for someone who wants input and not just execution\./,
  );
  assert.match(normalized, /Best of luck!/);

  assert.match(normalized, /Rui Min/);
  assert.match(
    normalized,
    /We worked together on bringing up a new startup company\./,
  );
  assert.match(
    normalized,
    /He also took on the challenge to build a system that can convert D(?:&amp;|&)D UI into responsive pages and the results were amazing\./,
  );
  assert.match(normalized, /I highly recommend him\./);

  assert.match(normalized, /Jian \(Kevin\) He/);
  assert.match(
    normalized,
    /ShengXing worked for me as a Senior Software Engineer since 2018\./,
  );
  assert.match(
    normalized,
    /frontend\/backend development and DevOps \(YES! A fullstack master\)\./,
  );
  assert.match(
    normalized,
    /He would be an asset to have on any team\. Highly recommend!/,
  );
});

test('ashby resume page is offline-safe and print-aware', () => {
  const html = readResumeHtml();

  assert.doesNotMatch(html, /cdn\.tailwindcss\.com/);
  assert.doesNotMatch(html, /fonts\.googleapis\.com/);
  assert.match(html, /@media print/);
  assert.match(html, /window\.print\(\)/);
  assert.match(html, /data-print-hide/);
});

test('pdf export script exists', () => {
  assert.equal(fs.existsSync(exportScriptPath), true, 'expected scripts/export-ashby-resume-pdf.py to exist');
});
