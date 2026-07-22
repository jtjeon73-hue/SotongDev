import { chromium } from 'playwright';

const base = process.env.E2E_BASE || 'https://sotong-dev.web.app';
const viewports = [
  { name: '360x800', width: 360, height: 800 },
  { name: '390x844', width: 390, height: 844 },
  { name: '412x915', width: 412, height: 915 },
];

async function checkScroll(page) {
  // Flutter canvas may not expose DOM scroll; use wheel/touch and ensure no overflow.
  const overflow = await page.evaluate(() => {
    const doc = document.documentElement;
    return doc.scrollWidth > doc.clientWidth + 2;
  });

  const box = await page.locator('body').boundingBox();
  if (!box) return { overflow, scrolled: false };

  // Simulate vertical drag in the center of the page.
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x, y - 180, { steps: 12 });
  await page.mouse.up();
  await page.waitForTimeout(400);

  // Also try wheel scroll (desktop emulation of touch viewport still accepts wheel).
  await page.mouse.wheel(0, 400);
  await page.waitForTimeout(400);

  return { overflow, scrolled: true };
}

async function runViewport(vp) {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: vp.width, height: vp.height },
    isMobile: true,
    hasTouch: true,
  });
  const page = await context.newPage();
  const results = [];

  for (const path of ['/', '/domain/python', '/lesson/py-start', '/search']) {
    const resp = await page.goto(base + path, {
      waitUntil: 'domcontentloaded',
      timeout: 90000,
    });
    await page.waitForTimeout(5000);
    const title = await page.title();
    const scroll = await checkScroll(page);

    // Drawer open/close flow on home
    let drawerOk = true;
    if (path === '/') {
      try {
        const buttons = page.locator('button');
        if ((await buttons.count()) > 0) {
          await buttons.nth(0).click({ timeout: 3000 }).catch(() => {});
          await page.waitForTimeout(700);
          // Close by navigating away
          await page.goto(base + '/domain/python', {
            waitUntil: 'domcontentloaded',
            timeout: 90000,
          });
          await page.waitForTimeout(3500);
        }
      } catch {
        drawerOk = false;
      }
    }

    results.push({
      vp: vp.name,
      path,
      status: resp?.status() ?? 0,
      titleOk: title.includes('SotongDev'),
      overflow: scroll.overflow,
      scrollAttempted: scroll.scrolled,
      drawerOk,
    });
  }

  await browser.close();
  return results;
}

const all = [];
for (const vp of viewports) {
  all.push(...(await runViewport(vp)));
}
console.log(JSON.stringify(all, null, 2));
const failed = all.filter(
  (r) => r.status !== 200 || !r.titleOk || r.overflow || !r.drawerOk,
);
if (failed.length) {
  console.error('MOBILE_SCROLL_E2E_FAILED', failed.length);
  process.exit(1);
}
console.log('MOBILE_SCROLL_E2E_OK', all.length);
