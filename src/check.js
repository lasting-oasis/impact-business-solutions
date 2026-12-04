// Behavior checks plus one look at every page, on a phone and on a desktop.
// Usage: node check.js <url> <out_dir>
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');

(async () => {
  const [url, out] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({
    executablePath: '/usr/bin/google-chrome',
    args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });

  let fails = 0;
  const asked = []; let refuseAsk = false, refusedAsk = false;   // refusedAsk: the 429 below is the check's own
  const errors = [];
  const ok = (name, cond, extra) => {
    if (!cond) fails++;
    console.log((cond ? 'PASS  ' : 'FAIL  ') + name + (extra !== undefined ? '   [' + extra + ']' : ''));
  };

  async function open(viewport, mobile, motion, hash) {
    const ctx = await browser.newContext({
      viewport, deviceScaleFactor: mobile ? 2 : 1, isMobile: mobile, hasTouch: mobile, reducedMotion: motion,
    });
    await ctx.route('**/inquiry', (r) => {          // the relay is never called from a check
      asked.push(JSON.parse(r.request().postData()));
      r.fulfill(refuseAsk ? { status: 429, contentType: 'application/json', body: '{"ok":false,"error":"Too many messages from here. Try again in an hour."}' }
        : { status: 200, contentType: 'application/json', body: '{"ok":true,"id":"INQ-TEST01"}' });
    });
    const page = await ctx.newPage();
    page.on('console', (m) => { if (m.type() === 'error' && !(refusedAsk && /status of 429/.test(m.text()))) errors.push('console: ' + m.text()); });
    page.on('pageerror', (e) => errors.push('page: ' + e.message));
    await page.goto(url + (hash || ''), { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    return page;
  }
  const settle = async (page) => {
    let last = -1;
    for (let i = 0; i < 20; i++) {
      const y = await page.evaluate(() => Math.round(window.pageYOffset));
      if (y === last) return;
      last = y;
      await page.waitForTimeout(120);
    }
  };
  const go = async (page, hash) => {
    await page.evaluate((h) => { location.hash = h; }, hash);
    await page.waitForTimeout(250);
    await settle(page);
  };
  const viewOn = (page) => page.evaluate(() => [...document.querySelectorAll('[data-view]')]
    .filter((v) => getComputedStyle(v).display !== 'none').map((v) => v.id).join(','));
  const overflow = (page) => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  const shown = (page, sel) => page.evaluate((s) => {
    const el = document.querySelector(s);
    return !!el && !el.hidden && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
  }, sel);
  const box = (page, sel) => page.evaluate((s) => {
    const r = document.querySelector(s).getBoundingClientRect();
    return { top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right) };
  }, sel);
  const stickBottom = (page) => page.evaluate(() => {
    const h = document.querySelector('.head-in').getBoundingClientRect().bottom;
    const i = document.getElementById('index');
    const on = getComputedStyle(document.getElementById('services')).display !== 'none';
    return Math.round(on ? Math.max(h, Math.min(i.getBoundingClientRect().bottom, h + i.offsetHeight)) : h);
  });
  const tap = (page, sel) => page.evaluate((s) => document.querySelector(s).click(), sel);
  const txt = async (page, sel) => ((await page.textContent(sel)) || '').replace(/\s+/g, ' ').trim();
  const shot = async (page, name) => { await page.screenshot({ path: `${out}/${name}.png` }); };
  const scrollShots = async (page, prefix, max) => {
    const total = await page.evaluate(() => document.documentElement.scrollHeight);
    const vh = page.viewportSize().height;
    const step = vh - 70;
    let n = 0;
    for (let y = 0; y < total - 80 && n < max; y += step, n++) {
      await page.evaluate((to) => window.scrollTo(0, to), y);
      await page.waitForTimeout(140);
      await shot(page, `${prefix}${n + 1}`);
    }
    await page.evaluate(() => window.scrollTo(0, 0));
    return { total, n };
  };

  // ---------------- Phone, motion on ----------------
  const m = await open({ width: 390, height: 780 }, true, 'no-preference');
  ok('phone: font loaded', await m.evaluate(() => document.fonts.check('800 20px "Bricolage Grotesque"')));
  ok('phone: opens on Home', (await viewOn(m)) === 'home', await viewOn(m));
  ok('hero: canvas is live', await m.evaluate(() => !!document.querySelector('#field.is-live canvas')));
  await m.waitForTimeout(1300);
  const paint = await m.evaluate(() => new Promise((res) => requestAnimationFrame(() => {
    const c = document.querySelector('#field canvas');
    if (!c) { res({ painted: 0, blue: 0 }); return; }
    const t = document.createElement('canvas'); t.width = 200; t.height = 120;
    const x = t.getContext('2d'); x.drawImage(c, 0, 0, 200, 120);
    const d = x.getImageData(0, 0, 200, 120).data; let n = 0; let blue = 0;
    for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 128) { n++; if (d[i + 2] > d[i] + 40) blue++; } }
    res({ painted: n, blue });
  })));
  ok('hero: dots are drawn', paint.painted > 800, JSON.stringify(paint));
  ok('hero: blue (ball or crest) is drawn', paint.blue > 20, paint.blue);
  const f1 = await m.evaluate(() => new Promise((res) => requestAnimationFrame((a) => requestAnimationFrame((b) => res(b - a)))));
  ok('hero: animating', f1 > 0 && f1 < 200, Math.round(f1) + 'ms a frame');
  ok('phone home: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  const homeInfo = await scrollShots(m, 'm-home-', 9);
  console.log('      phone home height', homeInfo.total, 'shots', homeInfo.n);
  ok('chart: dots stack in once it has been seen', await m.evaluate(() => document.querySelector('.histo').classList.contains('is-in')));

  // Tap the dots: a drop starts where you tap
  await m.evaluate(() => window.scrollTo(0, 0));
  const fb = await box(m, '#field');
  await m.mouse.click(Math.round((fb.left + fb.right) / 2) + 60, Math.round(fb.top + (fb.bottom - fb.top) * 0.62));
  await m.waitForTimeout(900);
  await shot(m, 'm-hero-tap');

  // Menu
  await m.click('#menu-btn');
  ok('menu: opens', await shown(m, '#menu'));
  ok('menu: button says expanded', (await m.getAttribute('#menu-btn', 'aria-expanded')) === 'true');
  await shot(m, 'm-menu');
  await m.click('#menu a[href="#bundles"]');
  await m.waitForTimeout(300);
  ok('menu: link goes to Bundles', (await viewOn(m)) === 'bundles', await viewOn(m));
  ok('menu: closes after choosing', !(await shown(m, '#menu')));
  ok('menu: marks the current page', (await m.getAttribute('#menu a[href="#bundles"]', 'aria-current')) === 'page');
  ok('page change: starts at the top', (await m.evaluate(() => window.pageYOffset)) === 0);
  ok('phone bundles: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  await scrollShots(m, 'm-bundles-', 4);

  // Search from the home page
  await go(m, '#home');
  ok('back to Home', (await viewOn(m)) === 'home');
  await m.fill('#find-q', 'invoice');
  await m.press('#find-q', 'Enter');
  await m.waitForTimeout(300);
  ok('home search: lands on Services', (await viewOn(m)) === 'services', await viewOn(m));
  ok('home search: carries the words over', (await m.inputValue('#q')) === 'invoice');
  const c1 = await m.textContent('#q-count');
  // what is shown: listings on the Services page, plus links to matches on the AI systems page
  const vis1 = await m.evaluate(() => document.querySelectorAll('#services .listing:not([hidden])').length + document.querySelectorAll('#hits a[href^="#s"]').length);
  ok('search: count matches what is shown', /^\d+ of 90/.test(c1) && parseInt(c1, 10) === vis1 && vis1 > 0 && vis1 < 90, `${c1} / ${vis1} visible`);
  ok('search: empty areas are hidden', await m.evaluate(() => [...document.querySelectorAll('[data-group]')]
    .every((g) => g.hidden === !g.querySelector('.listing:not([hidden])'))));
  await shot(m, 'm-search');
  await m.fill('#q', 'zzz');
  await m.waitForTimeout(120);
  ok('search: says when nothing matches', await shown(m, '#none'), await m.textContent('#q-count'));
  await shot(m, 'm-none');
  await m.click('#none-clear');
  ok('search: clearing shows all 90', (await m.evaluate(() => document.querySelectorAll('.listing:not([hidden])').length)) === 90);
  ok('search: clearing empties the box', (await m.inputValue('#q')) === '');

  // The hero answers in place: a starter chip, typing, and the dot picture
  await go(m, '#home');
  if (await shown(m, '#ans-clear')) await m.click('#ans-clear');
  await m.evaluate(() => document.querySelector('.chip[data-q="missed calls"]').scrollIntoView({ block: 'center' }));
  await m.waitForTimeout(200);
  await m.click('.chip[data-q="missed calls"]');
  await m.waitForTimeout(1900); await settle(m);
  ok('chip: answers in the hero, starters step aside', (await viewOn(m)) === 'home' && (await shown(m, '#answers')) && !(await shown(m, '#starts'))
    && (await m.evaluate(() => document.querySelectorAll('#ans a').length)) === 1, await txt(m, '#ans-h'));
  ok('chip: the answer names the service and its price', /Missed-call text-back/.test(await txt(m, '#ans')) && /\$100–\$200/.test(await txt(m, '#ans')), await txt(m, '#ans'));
  const hs = await m.evaluate(() => window.__ibsHero && window.__ibsHero.state());
  ok('chip: the dots draw the Sales picture from overhead', !!hs && hs.key === 'sales' && hs.mix === 1, JSON.stringify(hs));
  const fb2 = await box(m, '#field'); const ab = await box(m, '#answers');
  ok('chip: the field and the answer are on screen together', fb2.top >= 50 && fb2.top < 220 && ab.bottom <= 780, `field top ${fb2.top}, answers bottom ${ab.bottom}`);
  await shot(m, 'm-answer');
  await m.click('#ans a');
  await m.waitForTimeout(300); await settle(m);
  ok('answer link: opens that service', (await viewOn(m)) === 'services' && (await m.evaluate(() => document.getElementById('s36').classList.contains('is-target'))));
  await go(m, '#home');
  await m.fill('#find-q', 'website');
  await m.waitForTimeout(450);
  ok('typing: shows the first three and offers the rest', (await m.evaluate(() => document.querySelectorAll('#ans a').length)) === 3 && (await shown(m, '#ans-all'))
    && (await m.evaluate(() => window.__ibsPicture)) === 'website', await txt(m, '#ans-all'));
  await m.click('#ans-all');
  await m.waitForTimeout(300);
  ok('see all: carries the words to Services', (await viewOn(m)) === 'services' && (await m.inputValue('#q')) === 'website');
  await go(m, '#home');
  await m.fill('#find-q', 'zzz');
  await m.waitForTimeout(450);
  ok('typing nonsense: says nothing matches, picture off', /Nothing matches/.test(await txt(m, '#ans-h')) && (await m.evaluate(() => window.__ibsPicture)) === null);
  await m.click('#ans-clear');
  await m.waitForTimeout(1300);
  const hs2 = await m.evaluate(() => window.__ibsHero.state());
  ok('clear: starters return and the camera comes back down', (await shown(m, '#starts')) && !(await shown(m, '#answers')) && hs2.key === null && hs2.mix === 0, JSON.stringify(hs2));
  await go(m, '#services');

  // Bundles that match, and the links between pages
  await m.fill('#q', 'website');
  await m.waitForTimeout(120);
  ok('search: offers matching bundles', await shown(m, '#hits a[href="#b2"]'), await m.textContent('#hits'));
  await m.click('#hits a[href="#b2"]');
  await m.waitForTimeout(300); await settle(m);
  let b = await box(m, '#b2');
  ok('bundle link: opens Bundles at B2', (await viewOn(m)) === 'bundles' && b.top >= 40 && b.top < 500, JSON.stringify(b));
  ok('bundle link: B2 is marked', await m.evaluate(() => document.getElementById('b2').classList.contains('is-target')));
  await shot(m, 'm-b2-target');
  await m.click('#b2 .parts a[href="#s1"]');
  await m.waitForTimeout(300); await settle(m);
  b = await box(m, '#s1');
  let sb = await stickBottom(m);
  ok('part link: opens Services at 1', (await viewOn(m)) === 'services' && b.top >= sb && b.top < 600, `top ${b.top}, sticky ${sb}`);
  await shot(m, 'm-s1-target');
  await m.fill('#q', 'invoice');
  await go(m, '#s3');
  b = await box(m, '#s3');
  sb = await stickBottom(m);
  ok('deep link: clears a search that hides the target', (await m.inputValue('#q')) === '' && (await shown(m, '#s3')) && b.top >= sb - 2 && b.top < 600, `top ${b.top}`);
  await m.fill('#q', 'zzz');
  ok('search: area index hides when nothing matches', !(await shown(m, '#index')));
  await m.fill('#q', 'invoice');
  ok('search: area index returns', await shown(m, '#index'));

  // Area tile, with the old search still typed in
  await go(m, '#home');
  await m.evaluate(() => document.querySelector('.area[href="#books"]').scrollIntoView({ block: 'center' }));
  await m.click('.area[href="#books"]');
  await m.waitForTimeout(300); await settle(m);
  b = await box(m, '#books .sec-head');
  sb = await stickBottom(m);
  ok('area tile: opens Services at Books', (await viewOn(m)) === 'services' && b.top >= sb - 2 && b.top < sb + 80, `head top ${b.top}, sticky ${sb}`);
  const booksShown = await m.evaluate(() => document.querySelectorAll('#books .listing:not([hidden])').length);
  ok('area tile: shows the whole area, not an old search', booksShown === 9 && (await m.inputValue('#q')) === '', `${booksShown} of 9 shown`);
  await m.waitForTimeout(400);
  ok('area index: marks Books', (await m.getAttribute('#tabs a[href="#books"]', 'aria-current')) === 'location');
  await shot(m, 'm-books');
  await go(m, '#monthly');
  await shot(m, 'm-monthly');
  await go(m, '#services');
  await m.waitForTimeout(400);
  ok('nav to Services: goes to the top and resets the area index', (await m.evaluate(() => window.pageYOffset)) === 0
    && (await m.evaluate(() => !document.querySelector('#tabs a[aria-current]') && document.getElementById('tabs').scrollLeft === 0)));
  await shot(m, 'm-services-top');
  await go(m, '#website');
  await shot(m, 'm-website');
  ok('phone services: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  await go(m, '#nope');
  ok('unknown address: falls back to Home', (await viewOn(m)) === 'home');

  // ---------------- AI systems: a page of its own ----------------
  await m.click('#menu-btn');
  await m.click('#menu a[href="#ai"]');
  await m.waitForTimeout(300); await settle(m);
  ok('menu: AI systems opens its own page', (await viewOn(m)) === 'ai' && (await m.getAttribute('#menu a[href="#ai"]', 'aria-current')) === 'page', await viewOn(m));
  ok('AI page: services 72 to 78, in order, all shown', (await m.evaluate(() => [...document.querySelectorAll('#ai .listing:not([hidden])')].map((l) => l.id).join(' '))) === 's72 s73 s74 s75 s76 s77 s78');
  ok('AI page: none of them is also listed on Services', (await m.evaluate(() => document.querySelectorAll('#services [data-key="72"], #services [data-key="78"]').length)) === 0);
  ok('phone AI page: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  await scrollShots(m, 'm-ai-', 6);
  // the Home tile and the Services tab lead to the page, at its top
  await go(m, '#home');
  await m.evaluate(() => document.querySelector('.area[href="#ai"]').scrollIntoView({ block: 'center' }));
  await m.click('.area[href="#ai"]');
  await m.waitForTimeout(300); await settle(m);
  ok('area tile: AI systems opens its page at the top', (await viewOn(m)) === 'ai' && (await m.evaluate(() => window.pageYOffset)) === 0, await viewOn(m));
  await go(m, '#services');
  await tap(m, '#tabs a[href="#ai"]');
  await m.waitForTimeout(300); await settle(m);
  ok('area index: the AI systems tab opens its page', (await viewOn(m)) === 'ai', await viewOn(m));
  // searching on Services finds AI services too, linked to their page
  await go(m, '#services');
  await m.fill('#q', 'agents');
  await m.waitForTimeout(150);
  const c2 = (await m.textContent('#q-count')) || '';
  const ai2 = await m.evaluate(() => [...document.querySelectorAll('#hits a[href^="#s"]')].map((a) => a.getAttribute('href')));
  const here2 = await m.evaluate(() => document.querySelectorAll('#services .listing:not([hidden])').length);
  ok('search: AI matches are linked to their page and counted', ai2.includes('#s76') && !(await shown(m, '#none')) && (await shown(m, '#hits')) && parseInt(c2, 10) === here2 + ai2.length, `${c2} · here ${here2} · ${ai2.join(' ')}`);
  ok('search: the AI tab stays while AI services match', await shown(m, '#tabs a[href="#ai"]'));
  await shot(m, 'm-search-ai');
  await m.click('#hits a[href="#s76"]');
  await m.waitForTimeout(300); await settle(m);
  b = await box(m, '#s76');
  ok('AI link: opens the AI page at 76 and marks it', (await viewOn(m)) === 'ai' && b.top >= 40 && b.top < 600 && (await m.evaluate(() => document.getElementById('s76').classList.contains('is-target'))), `top ${b.top}`);
  await go(m, '#services');
  await m.fill('#q', 'invoice');
  await m.waitForTimeout(150);
  ok('search: the AI tab hides when no AI service matches', !(await shown(m, '#tabs a[href="#ai"]')));
  await m.fill('#q', '');
  // the hero answers with the AI picture
  await go(m, '#home');
  await m.fill('#find-q', 'agents');
  await m.waitForTimeout(500);
  ok('typing: an AI answer marks its price indicative', /Indicative \$250–\$500 · in development/.test(await txt(m, '#ans')), await txt(m, '#ans'));
  ok('typing: an AI answer draws the AI picture', (await m.evaluate(() => window.__ibsPicture)) === 'ai-systems' && /AI agent development/.test(await txt(m, '#ans')), await txt(m, '#ans'));
  await m.click('#ans-clear');
  ok('no minimum order is stated anywhere on the page', !/smallest one-time order|minimum order/i.test(await m.evaluate(() => document.documentElement.outerHTML)));
  // AI services are in development, so they can't be added to the cart
  await go(m, '#s72');
  ok('AI cart: 72 has no add button', (await m.evaluate(() => document.querySelectorAll('#s72 [data-pick]').length)) === 0);

  // How it works
  await go(m, '#how-it-works');
  ok('phone how-it-works: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  await scrollShots(m, 'm-how-', 3);

  // Request a call or ask a question: sent to the relay's /inquiry, never an order or a booking.
  // The relay is never called from a check: every request is caught here and answered by the check.
  await go(m, '#book');
  ok('request: shows the page and the calendar', (await viewOn(m)) === 'book' && /Request a call/.test(await txt(m, '#book h1')) && (await m.textContent('#cal-title')).length > 5);
  const days = await m.evaluate(() => document.querySelectorAll('#cal-grid button[data-date]').length);
  ok('request: open days this month', days > 0, days);
  const slots = await m.evaluate(() => [document.querySelectorAll('#slots button').length, document.querySelectorAll('#slots button:disabled').length]);
  ok('request: 16 times, some taken', slots[0] === 16 && slots[1] > 0 && slots[1] < 16, slots.join(' / '));
  ok('phone request: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  ok('request: no demo note when a relay is set', !(await shown(m, '#bk-demo')));
  await shot(m, 'm-book-1');
  await m.click('#bk-form button[type="submit"]');
  ok('request: asks for a name', (await shown(m, '#bk-name-err')) && (await m.evaluate(() => document.activeElement.id)) === 'bk-name');
  await m.fill('#bk-name', 'Maria Lopez');
  await m.fill('#bk-email', 'maria');
  await m.click('#bk-form button[type="submit"]');
  ok('request: asks for a real email', (await shown(m, '#bk-email-err')) && (await m.evaluate(() => document.activeElement.id)) === 'bk-email');
  await m.fill('#bk-email', 'maria@example.com');
  await m.fill('#bk-biz', 'Lopez Landscaping');
  await m.fill('#bk-note', 'Quotes take days. @everyone');
  await m.click('#bk-form button[type="submit"]');
  ok('request: a call needs a suggested time', (await shown(m, '#bk-time-err')) && !(await shown(m, '#bk-done')));
  const slotText = await m.evaluate(() => { const s = document.querySelector('#slots button[data-min]:not(:disabled)'); s.click(); return s.textContent; });
  ok('request: choosing a time shows it', (await m.textContent('#bk-picked')).endsWith(slotText), await m.textContent('#bk-picked'));
  asked.length = 0;
  await m.click('#bk-form button[type="submit"]');
  await m.waitForTimeout(300); await settle(m);
  const a1 = asked[0] || {};
  ok('request: sent once, as a call request with the suggested time', asked.length === 1 && a1.kind === 'call' && a1.times.includes(slotText) && a1.email === 'maria@example.com' && /Lopez Landscaping/.test(a1.message), JSON.stringify(a1).slice(0, 160));
  ok('request: nothing order-like is sent', !('items' in a1) && !('price' in a1) && !('token' in a1));
  ok('request: confirms it is not an order or an appointment', (await shown(m, '#bk-done')) && /isn’t an order or a confirmed appointment/.test(await txt(m, '#bk-done')) && (await txt(m, '#bk-ref')) === 'INQ-TEST01');
  ok('request: nothing personal kept in the browser', await m.evaluate(() => !Object.keys(localStorage).some((k) => (localStorage.getItem(k) || '').includes('maria@example.com'))));
  await shot(m, 'm-book-done');
  await m.click('#bk-cancel');
  ok('request: send another brings the form back', (await shown(m, '#bk-form')) && (await shown(m, '#bk-pick')) && !(await shown(m, '#bk-done')));
  // a question: no time needed, a phone number is enough
  await m.check('input[name="bk-kind"][value="question"]');
  ok('question: hides the calendar', !(await shown(m, '#bk-pick')));
  await m.fill('#bk-name', 'Sam'); await m.fill('#bk-email', ''); await m.fill('#bk-phone', '704 555 0100'); await m.fill('#bk-note', 'Do you work with salons?');
  asked.length = 0;
  await m.click('#bk-form button[type="submit"]');
  await m.waitForTimeout(300);
  ok('question: sent with a phone only and no time', asked.length === 1 && asked[0].kind === 'question' && asked[0].times === '' && asked[0].phone === '704 555 0100', JSON.stringify(asked[0] || {}).slice(0, 120));
  await m.click('#bk-cancel');
  // a service in development: the listing offers a question, not a cart button
  await go(m, '#ai');
  ok('in development: asks instead of adding to the cart', (await m.$('#ai [data-key="72"] [data-pick]')) === null && (await m.$('#ai [data-ask="72"]')) !== null);
  await m.click('#ai [data-ask="72"]');
  await m.waitForTimeout(300); await settle(m);
  ok('ask about 72: opens the request as interest in 72', (await viewOn(m)) === 'book' && (await m.isChecked('input[name="bk-kind"][value="interest"]')) && /^About: 72 /.test(await txt(m, '#bk-about')), await txt(m, '#bk-about'));
  await m.fill('#bk-name', 'Ana'); await m.fill('#bk-email', 'ana@example.com'); await m.fill('#bk-phone', '');
  asked.length = 0;
  await m.click('#bk-form button[type="submit"]');
  await m.waitForTimeout(300);
  ok('ask about 72: sent as interest in 72, not as an order', asked.length === 1 && asked[0].kind === 'interest' && JSON.stringify(asked[0].services) === '["72"]', JSON.stringify(asked[0] || {}).slice(0, 120));
  await m.click('#bk-cancel');
  // the relay refuses: the page says why and keeps what was typed
  refuseAsk = true; refusedAsk = true;
  await m.check('input[name="bk-kind"][value="question"]');
  await m.fill('#bk-name', 'Ana'); await m.fill('#bk-email', 'ana@example.com');
  await m.click('#bk-form button[type="submit"]');
  await m.waitForTimeout(300);
  ok('request refused: says why and keeps the form', (await shown(m, '#bk-err')) && /Too many/.test(await txt(m, '#bk-err')) && (await m.inputValue('#bk-name')) === 'Ana');
  refuseAsk = false;

  // ---------------- My list: the quote builder ----------------
  await go(m, '#s1');
  await tap(m, '#s1 [data-pick]');
  ok('list: adding marks the button and brings up the bar', (await m.getAttribute('#s1 [data-pick]', 'aria-pressed')) === 'true' && /In your cart/.test(await txt(m, '#s1 [data-pick]'))
    && (await shown(m, '#bar')) && /^1 service in your cart/.test(await txt(m, '#bar-n')) && (await txt(m, '#bar-p')) === '$250–$500', await txt(m, '#bar'));
  await tap(m, '#s1 .tog');
  ok('details: opens what you bring', (await shown(m, '#d-s1')) && /You bring/.test(await txt(m, '#d-s1')) && /business phone number/.test(await txt(m, '#d-s1')) && (await m.getAttribute('#s1 .tog', 'aria-expanded')) === 'true');
  await m.waitForTimeout(250);
  await shot(m, 'm-details');
  await tap(m, '#s1 .tog');
  ok('details: closes again', !(await shown(m, '#d-s1')));
  for (const sel of ['#s23 [data-pick]', '#s25 [data-pick]', '#m10 [data-pick]']) await tap(m, sel);
  ok('list: a complete bundle is priced as the bundle', /^4 services in your cart/.test(await txt(m, '#bar-n')) && (await txt(m, '#bar-p')) === '$400–$750 and $150–$400 a month', await txt(m, '#bar-p'));
  ok('list: nav shows the count', (await m.evaluate(() => document.querySelector('#menu [data-count]').textContent)) === '4');
  await tap(m, '#bar a');
  await m.waitForTimeout(350);
  ok('list page: opens, and the bar steps aside', (await viewOn(m)) === 'my-list' && !(await shown(m, '#bar')));
  ok('list page: shows the bundle with its three parts', /Get Found bundle/.test(await txt(m, '#ml-rows')) && (await m.evaluate(() => document.querySelectorAll('#ml-rows .ml-row.in').length)) === 3, await txt(m, '#ml-count'));
  ok('list page: totals and savings', /One-time\s*\$400–\$750/.test(await txt(m, '#ml-tot')) && /Monthly\s*\$150–\$400/.test(await txt(m, '#ml-tot')) && /\$50–\$150$/.test(await txt(m, '#ml-tot .cut')), await txt(m, '#ml-tot'));
  ok('list page: tip to finish Back Office', /M11 Financial review call/.test(await txt(m, '#ml-tips')) && /\$200–\$450 instead of \$225–\$550 a month/.test(await txt(m, '#ml-tips')), await txt(m, '#ml-tips'));
  ok('phone list: no sideways overflow', (await overflow(m)) <= 0, await overflow(m));
  await shot(m, 'm-list-1');
  await tap(m, '#ml-tips [data-pick="M11"]');
  ok('list page: taking the tip applies the monthly bundle', /Monthly\s*\$200–\$450/.test(await txt(m, '#ml-tot')) && /\$50–\$150 and \$25–\$100 a month$/.test(await txt(m, '#ml-tot .cut'))
    && (await m.evaluate(() => document.querySelectorAll('#ml-tips li').length)) === 0, await txt(m, '#ml-tot'));
  await tap(m, '[data-drop="25"]');
  ok('list page: removing a part drops the bundle price and offers it back', /One-time\s*\$350–\$700/.test(await txt(m, '#ml-tot')) && /Add 25 Review system/.test(await txt(m, '#ml-tips')), await txt(m, '#ml-tot'));
  await m.evaluate(() => window.scrollTo(0, 330));
  await m.waitForTimeout(150);
  await shot(m, 'm-list-2');
  await m.reload({ waitUntil: 'load' });
  await m.waitForTimeout(400);
  ok('list: kept after a reload', (await viewOn(m)) === 'my-list' && (await m.evaluate(() => document.querySelectorAll('#ml-rows .rm').length)) === 4);
  await go(m, '#book');
  ok('book: says the list comes along', (await shown(m, '#bk-list')) && /4 services, \$350–\$700 and \$200–\$450 a month/.test(await txt(m, '#bk-list')), await txt(m, '#bk-list'));
  await m.fill('#bk-name', 'Maria Lopez');
  await m.fill('#bk-email', 'maria@example.com');
  await tap(m, '#slots button[data-min]');
  await tap(m, '#bk-form button[type="submit"]');
  await m.waitForTimeout(300);
  ok('book: the confirmation carries the list', /Your cart/.test(await txt(m, '#bk-facts')) && /B7 Back Office bundle \(M10, M11\): \$200–\$450 a month/.test(await txt(m, '#bk-facts')), (await txt(m, '#bk-facts')).slice(-150));
  await tap(m, '#bk-cancel');
  await go(m, '#bundles');
  await tap(m, '#b3 [data-bundle]');
  ok('bundle button: adds every part', /^7 services in your cart/.test(await txt(m, '#bar-n')) && (await m.getAttribute('#b3 [data-bundle]', 'aria-pressed')) === 'true', await txt(m, '#bar'));
  await m.evaluate(() => document.getElementById('b3').scrollIntoView({ block: 'center' }));
  await m.waitForTimeout(250);
  await shot(m, 'm-bundle-added');
  const cmp = await m.evaluate(() => [...document.querySelectorAll('#b3 .cmp > *')].map((r) => [...r.children].map((x) => x.textContent.replace(/\s+/g, ' ').trim()).join(' ')));
  ok('bundles: the price reads as three labelled lines', cmp.length === 3 && /^Separately \$[\d,]+–\$[\d,]+$/.test(cmp[0]) && /^As a bundle \$[\d,]+–\$[\d,]+$/.test(cmp[1]) && /^You save \$[\d,]+–\$[\d,]+$/.test(cmp[2]), JSON.stringify(cmp));
  ok('bundles: no unlabelled bars are left', (await m.evaluate(() => document.querySelectorAll('.sv, .save').length)) === 0);
  await tap(m, '#b3 [data-bundle]');
  ok('bundle button: a second tap takes them off', /^4 services in your cart/.test(await txt(m, '#bar-n')));
  await go(m, '#my-list');
  await tap(m, '#ml-clear');
  ok('list: clearing empties it', (await shown(m, '#ml-empty')) && !(await shown(m, '#ml')) && (await m.evaluate(() => localStorage.getItem('ibs-list'))) === '[]'
    && (await m.evaluate(() => document.querySelectorAll('[data-pick][aria-pressed="true"]').length)) === 0);

  // Deep link on a fresh load
  const dl = await open({ width: 390, height: 780 }, true, 'reduce', '#m10');
  b = await box(dl, '#m10');
  sb = await stickBottom(dl);
  ok('fresh load on a service link: opens it', (await viewOn(dl)) === 'services' && b.top >= sb - 2 && b.top < 600 && (await dl.evaluate(() => document.getElementById('m10').classList.contains('is-target'))), `top ${b.top}, sticky ${sb}`);
  await dl.context().close();

  // ---------------- Other widths: nothing runs off the side ----------------
  for (const w of [320, 344, 360, 768, 1024]) {
    const p = await open({ width: w, height: 800 }, w < 700, 'reduce');
    const res = [];
    for (const h of ['#home', '#services', '#ai', '#bundles', '#how-it-works', '#my-list', '#book']) {
      await go(p, h);
      res.push(await overflow(p));
    }
    ok(`${w}px: no sideways overflow on any page`, res.every((v) => v <= 0), res.join(','));
    await go(p, '#home');
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.waitForTimeout(150);
    await shot(p, `w${w}-home`);
    if (w === 1024) {
      const g = await p.evaluate(() => {
        const h = document.querySelector('.hero h1').getBoundingClientRect();
        const f = document.querySelector('.finder').getBoundingClientRect();
        const fs = parseFloat(getComputedStyle(document.querySelector('.hero h1')).fontSize);
        return { lines: Math.round(h.height / (fs * 0.9)), beside: f.left > h.left + 300 && f.top < h.bottom, right: Math.round(window.innerWidth - f.right) };
      });
      ok('1024px hero: headline on two lines with the search beside it', g.lines === 2 && g.beside, JSON.stringify(g));
    }
    await p.context().close();
  }

  // The header: below the width where every link fits on one line, the menu button stands in for the nav
  for (const w of [880, 1000, 1024, 1100]) {
    const hw = await open({ width: w, height: 700 }, false, 'reduce');
    const fit = await hw.evaluate(() => ({ over: document.documentElement.scrollWidth - window.innerWidth,
      nav: getComputedStyle(document.querySelector('.nav')).display !== 'none', menuBtn: getComputedStyle(document.getElementById('menu-btn')).display !== 'none',
      navH: Math.round(document.querySelector('.nav').getBoundingClientRect().height), headH: Math.round(document.querySelector('.head-in').getBoundingClientRect().height) }));
    const good = fit.over <= 0 && fit.headH <= 64 && (w >= 1024 ? fit.nav && !fit.menuBtn && fit.navH <= 40 : !fit.nav && fit.menuBtn);
    ok(`${w}px: header on one line, ${w >= 1024 ? 'every nav link fits' : 'menu button instead of the nav'}`, good, JSON.stringify(fit));
    await shot(hw, `w${w}-head`);
    await hw.context().close();
  }

  // ---------------- Desktop, reduced motion ----------------
  const d = await open({ width: 1280, height: 800 }, false, 'reduce');
  ok('desktop: nav is shown, menu button is not', (await shown(d, '.nav')) && !(await shown(d, '#menu-btn')));
  ok('desktop hero: still frame is live', await d.evaluate(() => !!document.querySelector('#field.is-live canvas')));
  const hg = await d.evaluate(() => {
    const h = document.querySelector('.hero h1').getBoundingClientRect();
    const f = document.querySelector('.finder').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(document.querySelector('.hero h1')).fontSize);
    const fld = document.getElementById('field').getBoundingClientRect();
    return { lines: Math.round(h.height / (fs * 0.9)), beside: f.left > h.left + 300 && f.top < h.bottom, fieldTop: Math.round(fld.top), fieldBottom: Math.round(fld.bottom) };
  });
  ok('desktop hero: headline on two lines with the search beside it', hg.lines === 2 && hg.beside, JSON.stringify(hg));
  ok('desktop home: no sideways overflow', (await overflow(d)) <= 0, await overflow(d));
  const dh = await scrollShots(d, 'd-home-', 6);
  console.log('      desktop home height', dh.total, 'shots', dh.n);
  await d.click('.nav a[href="#services"]');
  await d.waitForTimeout(300);
  ok('desktop nav: opens Services and marks it', (await viewOn(d)) === 'services' && (await d.getAttribute('.nav a[href="#services"]', 'aria-current')) === 'page');
  await go(d, '#monthly');
  await d.click('.nav a[href="#services"]');
  await d.waitForTimeout(300); await settle(d);
  ok('desktop nav: Services from deep in the list returns to the top', (await d.evaluate(() => window.pageYOffset)) === 0);
  await shot(d, 'd-services-1');
  await go(d, '#local-visibility');
  await shot(d, 'd-services-2');
  ok('desktop services: no sideways overflow', (await overflow(d)) <= 0, await overflow(d));
  await d.click('.nav a[href="#ai"]');
  await d.waitForTimeout(300); await settle(d);
  ok('desktop nav: opens AI systems and marks it', (await viewOn(d)) === 'ai' && (await d.getAttribute('.nav a[href="#ai"]', 'aria-current')) === 'page', await viewOn(d));
  ok('desktop AI page: no sideways overflow', (await overflow(d)) <= 0, await overflow(d));
  await shot(d, 'd-ai-1');
  await d.evaluate(() => window.scrollTo(0, 640));
  await d.waitForTimeout(120);
  await shot(d, 'd-ai-2');
  await go(d, '#bundles');
  await shot(d, 'd-bundles-1');
  await d.evaluate(() => window.scrollTo(0, 620));
  await d.waitForTimeout(120);
  await shot(d, 'd-bundles-2');
  await go(d, '#how-it-works');
  await shot(d, 'd-how-1');
  await d.evaluate(() => window.scrollTo(0, 640));
  await d.waitForTimeout(120);
  await shot(d, 'd-how-2');
  await go(d, '#book');
  await shot(d, 'd-book-1');
  await d.fill('#bk-name', 'Maria Lopez');
  await d.fill('#bk-email', 'maria@example.com');
  await d.evaluate(() => document.querySelector('#slots button[data-min]').click());
  await d.click('#bk-form button[type="submit"]');
  await d.waitForTimeout(300);
  ok('desktop book: confirms', await shown(d, '#bk-done'));
  await shot(d, 'd-book-2');

  // Desktop: the hero answering (still picture under reduced motion), and the list
  await tap(d, '#bk-cancel');
  await go(d, '#home');
  await d.fill('#find-q', 'reviews');
  await d.waitForTimeout(500);
  const ds = await d.evaluate(() => window.__ibsHero.state());
  ok('desktop, reduced motion: the picture appears without a camera move', ds.key === 'local-visibility' && ds.mix === 1 && (await shown(d, '#answers')), JSON.stringify(ds));
  await shot(d, 'd-answer');
  await d.click('#ans-clear');
  await go(d, '#services');
  for (const sel of ['#s5 [data-pick]', '#s1 [data-pick]', '#s17 [data-pick]', '#s23 [data-pick]', '#s27 [data-pick]', '#s36 [data-pick]', '#m1 [data-pick]', '#m3 [data-pick]']) await tap(d, sel);
  await go(d, '#website');
  await shot(d, 'd-services-picked');
  await go(d, '#my-list');
  ok('desktop list: Launch Kit applied, tip for Monthly Growth', /Launch Kit bundle/.test(await txt(d, '#ml-rows')) && /One-time\s*\$650–\$1,400/.test(await txt(d, '#ml-tot')) && /M4 Social media lite/.test(await txt(d, '#ml-tips')), await txt(d, '#ml-tot'));
  ok('desktop list: no sideways overflow', (await overflow(d)) <= 0, await overflow(d));
  await shot(d, 'd-list');
  await tap(d, '#ml-clear');

  // Desktop with motion: the live hero, then the picture
  const dm = await open({ width: 1280, height: 800 }, false, 'no-preference');
  await dm.waitForTimeout(1500);
  await shot(dm, 'd-hero-live');
  await dm.click('.chip[data-q="receipts"]');
  await dm.waitForTimeout(650);
  await shot(dm, 'd-picture-mid');
  await dm.waitForTimeout(1300);
  await shot(dm, 'd-picture-live');
  await dm.context().close();

  // Services in development are shown but can't be ordered, from the page or from a cart saved earlier
  const dv = await open({ width: 1280, height: 800 }, false, 'reduce');
  let sent = null;                                     // the relay is never called from a check
  await dv.route('**/order', (r) => { sent = JSON.parse(r.request().postData()); r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true,"id":"TEST-1","token":"t"}' }); });
  await go(dv, '#ai');
  const dev = await dv.evaluate(() => [...document.querySelectorAll('#ai .listing')].map((l) => ({
    st: l.getAttribute('data-status'), label: (l.querySelector('.st-dev') || {}).textContent || '',
    picks: l.querySelectorAll('[data-pick]').length, det: l.querySelector('.det').textContent })));
  ok('in development: 72 to 78 each say so and have no order or interest button', dev.length === 7 && dev.every((x) => x.st === 'in_development' && x.label === 'In development' && x.picks === 0), JSON.stringify(dev.map((x) => x.picks)));
  ok('in development: each says it can’t be ordered yet, its price is indicative and it has no date', dev.every((x) => /can’t be ordered yet/.test(x.det) && /indicative range, not an offer or a quote/.test(x.det) && /no delivery date/.test(x.det)));
  ok('in development: each listed price is marked indicative', await dv.evaluate(() => [...document.querySelectorAll('#ai .listing .price')].every((p) => /^Indicative/.test(p.textContent.trim()))));
  ok('in development: no other service is marked', (await dv.evaluate(() => document.querySelectorAll('.listing[data-status]').length)) === 7);
  ok('in development: nothing on the page offers interest', !/interested|interest list/i.test(await dv.evaluate(() => document.querySelector('main').innerText)));
  await shot(dv, 'd-ai-in-development');
  await go(dv, '#bundles');
  ok('in development: Turnkey prices are indicative', /Indicative\s*\$8,280/.test(await txt(dv, '#b1')) && /indicative ranges, not an offer/.test(await txt(dv, '#b1')), (await txt(dv, '#b1')).slice(0, 300));
  ok('in development: Turnkey says so, can’t be ordered and points nowhere else', /In development/.test(await txt(dv, '#b1')) && /can’t be ordered yet/.test(await txt(dv, '#b1')) && (await dv.evaluate(() => document.querySelectorAll('#b1 button, #b1 .dev-note a').length)) === 0);
  await dv.evaluate(() => document.querySelector('#b1').scrollIntoView());
  await shot(dv, 'd-turnkey-in-development');
  await dv.evaluate(() => { localStorage.setItem('ibs-list', JSON.stringify(['72', '1', '78'])); });
  await dv.reload(); await dv.waitForTimeout(400);
  await go(dv, '#my-list');
  ok('old cart: services in development saved earlier are dropped when it is read back', (await dv.evaluate(() => JSON.parse(localStorage.getItem('ibs-list')).join())) === '1' && !/AI assistant|AI security/.test(await txt(dv, '#ml-rows')), await txt(dv, '#ml-rows'));
  await dv.fill('#od-name', 'Maria Lopez'); await dv.fill('#od-email', 'maria@example.com');
  await dv.click('#od-go'); await dv.waitForTimeout(400);
  ok('old cart: what is sent holds only orderable services', sent && sent.items.join() === '1', JSON.stringify(sent && sent.items));
  await shot(dv, 'd-cart-after-old-list');
  await dv.context().close();

  ok('no errors in the console', errors.length === 0, errors.slice(0, 5).join(' | '));
  console.log(fails ? `\n${fails} CHECK(S) FAILED` : '\nALL CHECKS PASSED');
  await browser.close();
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error('SCRIPT ERROR', e); process.exit(2); });
