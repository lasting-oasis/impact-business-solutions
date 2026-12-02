// One look at the rendered page: phone and desktop, at rest and with a search applied.
// Usage: node shot.js <url> <out_dir>
const { chromium } = require('/opt/npm-tools/node_modules/playwright');

(async () => {
  const [url, out] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });

  async function open(viewport, mobile) {
    const ctx = await browser.newContext({
      viewport, deviceScaleFactor: 2, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce',
    });
    const page = await ctx.newPage();
    page.on('console', (m) => { if (m.type() === 'error') console.log('console error:', m.text()); });
    page.on('pageerror', (e) => console.log('page error:', e.message));
    await page.goto(url, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    return page;
  }

  async function jump(page, hash) {
    await page.evaluate((h) => { location.hash = h; }, hash);
    await page.waitForTimeout(350);
  }

  // Phone
  const m = await open({ width: 390, height: 780 }, true);
  console.log('font loaded:', await m.evaluate(() => document.fonts.check('800 20px "Bricolage Grotesque"')));
  console.log('phone page height:', await m.evaluate(() => document.documentElement.scrollHeight));
  console.log('phone sideways overflow:', await m.evaluate(() => document.documentElement.scrollWidth - innerWidth));
  await m.screenshot({ path: `${out}/m1.png` });
  for (const [name, hash] of [['m2', '#bundles'], ['m3', '#website'], ['m4', '#monthly'], ['m5', '#how-it-works'], ['m6', '#contact']]) {
    await jump(m, hash);
    await m.screenshot({ path: `${out}/${name}.png` });
  }
  await jump(m, '#top');
  await m.fill('#q', 'missed calls');
  await m.evaluate(() => window.scrollTo(0, document.getElementById('list').getBoundingClientRect().top + window.pageYOffset));
  await m.waitForTimeout(200);
  console.log('search count:', await m.textContent('#q-count'));
  await m.screenshot({ path: `${out}/m7.png` });
  await m.fill('#q', 'zzz');
  await m.waitForTimeout(100);
  await m.screenshot({ path: `${out}/m8.png` });
  await m.fill('#q', '');
  await m.tap('.chip[data-q="reviews"]');
  await m.waitForTimeout(300);
  console.log('chip count:', await m.textContent('#q-count'));
  await m.screenshot({ path: `${out}/m9.png` });

  // Desktop
  const d = await open({ width: 1280, height: 800 }, false);
  console.log('desktop sideways overflow:', await d.evaluate(() => document.documentElement.scrollWidth - innerWidth));
  await d.screenshot({ path: `${out}/d1.png` });
  for (const [name, hash] of [['d2', '#bundles'], ['d3', '#website'], ['d4', '#how-it-works']]) {
    await jump(d, hash);
    await d.screenshot({ path: `${out}/${name}.png` });
  }
  await browser.close();
})();
