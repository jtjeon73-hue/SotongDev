import { chromium } from 'playwright';

const base = 'https://sotong-dev.web.app';
const viewports = [
  { name: '1440x900', width: 1440, height: 900 },
  { name: '1024x768', width: 1024, height: 768 },
  { name: '768x1024', width: 768, height: 1024 },
  { name: '390x844', width: 390, height: 844 },
  { name: '360x800', width: 360, height: 800 },
];
const paths = [
  '/',
  '/domain/python',
  '/domain/flutter',
  '/lesson/fund-cpu',
  '/quizzes',
  '/roadmap',
  '/search',
  '/glossary',
];

const browser = await chromium.launch({ headless: true });
const results = [];

for (const vp of viewports) {
  const context = await browser.newContext({
    viewport: { width: vp.width, height: vp.height },
  });
  const page = await context.newPage();
  const consoleErrors = [];
  page.on('pageerror', (e) => consoleErrors.push(String(e)));
  page.on('console', (msg) => {
    if (msg.type() === 'error') consoleErrors.push(msg.text());
  });

  for (const path of paths) {
    const url = base + path;
    const resp = await page.goto(url, {
      waitUntil: 'domcontentloaded',
      timeout: 90000,
    });
    await page.waitForTimeout(2500);
    await page.waitForFunction(
      () => {
        const t = document.body?.innerText || '';
        return (
          t.includes('SotongDev') ||
          t.includes('학습') ||
          t.includes('Python') ||
          t.includes('개발')
        );
      },
      { timeout: 60000 },
    ).catch(() => {});
    const title = await page.title();
    const bodyText = await page.locator('body').innerText().catch(() => '');
    const hasSotong =
      bodyText.includes('SotongDev') ||
      title.includes('SotongDev') ||
      bodyText.includes('학습') ||
      bodyText.includes('개발');
    const overflow = await page.evaluate(() => {
      const doc = document.documentElement;
      return doc.scrollWidth > doc.clientWidth + 4;
    });
    results.push({
      vp: vp.name,
      path,
      status: resp ? resp.status() : 0,
      hasSotong,
      overflow,
      errors: consoleErrors.filter(
        (e) => !e.includes(' favicon ') && !e.includes('Download the Flutter'),
      ).slice(-5),
    });
    consoleErrors.length = 0;
  }
  await context.close();
}

await browser.close();
console.log(JSON.stringify(results, null, 2));
const failed = results.filter(
  (r) => r.status !== 200 || !r.hasSotong || r.overflow,
);
if (failed.length) {
  console.error('FAILED', failed.length);
  process.exit(1);
}
console.log('E2E_OK', results.length);
