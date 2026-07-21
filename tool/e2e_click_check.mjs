import { chromium } from 'playwright';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';
import path from 'path';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const prodBase = process.env.E2E_BASE || 'https://sotong-dev.web.app';
const localBase = process.env.E2E_LOCAL || 'http://localhost:8080';
const useLocal = process.argv.includes('--local');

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

async function runClickFlow(page, base, vp) {
  const errors = [];
  const steps = [];

  const go = async (path, label) => {
    const resp = await page.goto(base + path, {
      waitUntil: 'domcontentloaded',
      timeout: 90000,
    });
    await page.waitForTimeout(2500);
    steps.push({ label, status: resp?.status() ?? 0 });
    return resp;
  };

  try {
    await go('/', '1. 사이트 접속');

    // Sidebar group expand (desktop)
    if (vp.width >= 768) {
      const pythonGroup = page.getByText('Python', { exact: false }).first();
      if (await pythonGroup.isVisible().catch(() => false)) {
        await pythonGroup.click();
        steps.push({ label: '2. Python 그룹 펼치기', status: 200 });
      }
    }

    await go('/domain/python', '3. Python 과정');
    await go('/lesson/py-start', '4. 강의 상세');

    // Copy code button
    const copyBtn = page.locator('[aria-label="복사"], button[title="복사"]').first();
    if (await copyBtn.isVisible().catch(() => false)) {
      await copyBtn.click();
      steps.push({ label: '5. 코드 복사', status: 200 });
    }

    // Bookmark + complete (if buttons exist)
    const bookmarkBtn = page.getByRole('button', { name: /북마크|즐겨찾기/ }).first();
    if (await bookmarkBtn.isVisible().catch(() => false)) {
      await bookmarkBtn.click();
      steps.push({ label: '6. 북마크', status: 200 });
    }
    const completeBtn = page.getByRole('button', { name: /완료|학습 완료/ }).first();
    if (await completeBtn.isVisible().catch(() => false)) {
      await completeBtn.click();
      steps.push({ label: '7. 학습 완료', status: 200 });
    }

    await go('/quizzes', '8. 퀴즈 목록');
    const firstQuiz = page.locator('a[href*="/quiz/"], [role="button"]').filter({ hasText: /퀴즈|문제/ }).first();
    const quizLink = page.locator('a[href*="/quiz/"]').first();
    if (await quizLink.isVisible().catch(() => false)) {
      await quizLink.click();
      await page.waitForTimeout(2000);
      steps.push({ label: '9. 퀴즈 열기', status: 200 });
      const choice = page.locator('input[type="radio"], [role="radio"]').first();
      if (await choice.isVisible().catch(() => false)) {
        await choice.click();
        steps.push({ label: '10. 답안 선택', status: 200 });
      }
      const submit = page.getByRole('button', { name: /제출|확인/ }).first();
      if (await submit.isVisible().catch(() => false)) {
        await submit.click();
        steps.push({ label: '11. 답 제출', status: 200 });
      }
    }

    await go('/search?q=async', '12. 검색');
    await go('/roadmap', '13. 로드맵');

    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(2000);
    steps.push({ label: '14. 새로고침', status: 200 });

    // Mobile drawer
    if (vp.width < 768) {
      const menuBtn = page.locator('button').filter({ has: page.locator('svg') }).first();
      if (await menuBtn.isVisible().catch(() => false)) {
        await menuBtn.click();
        await page.waitForTimeout(500);
        steps.push({ label: '15. 모바일 드로어', status: 200 });
      }
    }
  } catch (e) {
    errors.push(String(e));
  }

  return { steps, errors };
}

async function main() {
  let serverProc = null;
  const base = useLocal ? localBase : prodBase;

  if (useLocal) {
    serverProc = spawn('python', ['-m', 'http.server', '8080'], {
      cwd: path.join(__dirname, '..', 'build', 'web'),
      shell: true,
      stdio: 'ignore',
    });
    await new Promise((r) => setTimeout(r, 2000));
  }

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

    for (const p of paths) {
      const url = base + p;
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
    const bodyText = await page.locator('body').innerText().catch(() => '');
    const hasSotong =
      bodyText.includes('SotongDev') ||
      bodyText.includes('학습') ||
      bodyText.includes('개발');
      const overflow = await page.evaluate(() => {
        const doc = document.documentElement;
        return doc.scrollWidth > doc.clientWidth + 4;
      });
      results.push({
        vp: vp.name,
        path: p,
        status: resp ? resp.status() : 0,
        hasSotong,
        overflow,
        errors: consoleErrors
          .filter(
            (e) =>
              !e.includes('favicon') && !e.includes('Download the Flutter'),
          )
          .slice(-3),
      });
      consoleErrors.length = 0;
    }

    const click = await runClickFlow(page, base, vp);
    results.push({
      vp: vp.name,
      path: 'CLICK_FLOW',
      clickSteps: click.steps.length,
      clickErrors: click.errors,
    });

    await context.close();
  }

  await browser.close();
  if (serverProc) serverProc.kill();

  console.log(JSON.stringify(results, null, 2));
  const failed = results.filter(
    (r) =>
      (r.path !== 'CLICK_FLOW' &&
        (r.status !== 200 || !r.hasSotong || r.overflow)) ||
      (r.path === 'CLICK_FLOW' && r.clickErrors?.length > 0),
  );
  if (failed.length) {
    console.error('FAILED', failed.length);
    process.exit(1);
  }
  console.log('E2E_OK', results.length);
}

main();
