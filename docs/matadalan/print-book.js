// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
// Print the HTML of the handbook to PDF with Chromium (Playwright).
//   node print-book.js body.html body.pdf body|cover
// The size of the pages, their margins and the foot with the page number
// come from the @page rules of the HTML (margin boxes, Chromium 131 and
// later), so the foot is set in the fonts of the book.
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [, , input, output] = process.argv;
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(input), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  // Every picture is loaded before printing.
  await page.evaluate(async () => {
    await Promise.all(Array.from(document.images).map((img) => img.complete ? null
      : new Promise((ok) => { img.onload = ok; img.onerror = ok; })));
  });
  await page.pdf({ path: output, printBackground: true, preferCSSPageSize: true });
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
