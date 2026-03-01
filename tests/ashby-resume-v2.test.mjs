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

  assert.match(n, /Cece Lee Arnold/);
  assert.match(n, /ShengXing was a great employee and always tried his best to fulfill requirements/);
  assert.match(n, /He also has his own ideas and viewpoints/);
  assert.match(n, /Best of luck!/);

  assert.match(n, /Rui Min/);
  assert.match(n, /We worked together on bringing up a new startup company/);
  assert.match(n, /D(?:&amp;|&)D UI into responsive pages/);
  assert.match(n, /I highly recommend him/);

  assert.match(n, /Jian \(Kevin\) He/);
  assert.match(n, /ShengXing worked for me as a Senior Software Engineer since 2018/);
  assert.match(n, /frontend\/backend development and DevOps \(YES! A fullstack master\)/);
  assert.match(n, /He would be an asset to have on any team\. Highly recommend!/);
});

test('v2 page uses Ashby brand tokens', () => {
  const html = readHtml();
  assert.match(html, /#473BCE/i, 'expected Ashby primary purple #473BCE');
  assert.match(html, /--radius:\s*8px/, 'expected 8px card radius');
  assert.match(html, /--container:\s*980px/, 'expected 980px container');
  assert.match(html, /fonts\.googleapis\.com/, 'expected Google Fonts link');
  assert.match(html, /Lora/i, 'expected Lora serif font');
});

test('v2 page is print-aware with color export', () => {
  const html = readHtml();
  assert.match(html, /@media print/);
  assert.match(html, /window\.print\(\)/);
  assert.match(html, /data-print-hide/);
  assert.match(html, /print-color-adjust:\s*exact/);
});
