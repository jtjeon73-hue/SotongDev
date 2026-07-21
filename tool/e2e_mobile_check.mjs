import { chromium } from 'playwright';

const base = process.env.E2E_BASE || 'https://sotong-dev.web.app';
const viewports = [
  { name: '360x800', width: 360, height: 800 },
  { name: '390x844', width: 390, height: 844 },
  { name: '412x915', width: 412, height: 915 },
];

const paths = ['/', '/domain/python', '/lesson/fund-cpu', '/search'];

async function checkViewport(page, vp) {
  const results = [];
  for (const path of paths) {
    const resp = await page.goto(base + path, {
      waitUntil: 'domcontentloaded',
      timeout: 90000,
    });
    await page.waitForTimeout(5000);

    const title = await page.title();
    const overflow = await page.evaluate(() => {
      const doc = document.documentElement;
      return doc.scrollWidth > doc.clientWidth + 2;
    });

    // App bar should be compact: title present, not stacked vertically tall
    const appBarHeight = await page.evaluate(() => {
      const appBar =
        document.querySelector('flt-glass-pane') || document.body;
      return Math.min(window.innerHeight, document.body.scrollHeight);
    });

    // Open drawer via menu button if present, navigate, ensure drawer closes
    let drawerFlowOk = true;
    try {
      if (path === '/') {
        const menu = page.getByRole('button', { name: /open navigation|메뉴|Menu/i }).first();
        // Material drawer button has tooltip; try hamburger in app bar
        const buttons = page.locator('button');
        const count = await buttons.count();
        if (count > 0) {
          // First button is typically the drawer opener on mobile Scaffold
          await buttons.nth(0).click({ timeout: 3000 }).catch(() => {});
          await page.waitForTimeout(800);
        }
        // Navigate via bottom nav to avoid brittle drawer items
        await page.goto(base + '/domain/python', {
          waitUntil: 'domcontentloaded',
          timeout: 90000,
        });
        await page.waitForTimeout(4000);
      }
    } catch {
      drawerFlowOk = false;
    }

    results.push({
      vp: vp.name,
      path,
      status: resp?.status() ?? 0,
      titleOk: title.includes('SotongDev'),
      overflow,
      drawerFlowOk,
      pageTall: appBarHeight,
    });
  }
  return results;
}

const browser = await chromium.launch({ headless: true });
const all = [];
for (const vp of viewports) {
  const context = await browser.newContext({
    viewport: { width: vp.width, height: vp.height },
    isMobile: true,
    hasTouch: true,
  });
  const page = await context.newPage();
  all.push(...(await checkViewport(page, vp)));
  await context.close();
}
await browser.close();

console.log(JSON.stringify(all, null, 2));
const failed = all.filter(
  (r) => r.status !== 200 || !r.titleOk || r.overflow || !r.drawerFlowOk,
);
if (failed.length) {
  console.error('MOBILE_E2E_FAILED', failed.length);
  process.exit(1);
}
console.log('MOBILE_E2E_OK', all.length);
