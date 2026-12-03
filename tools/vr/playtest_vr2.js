// Plays one G4 SS VR v2 page (Field Files / Desk Day v2) end to end over http and screenshots each part.
//   node playtest_vr2.js http://127.0.0.1:8765/vr-20.html <width> <outdir>
// Prints one line: errors, steps, timer, badge, help images, game, Field Check (with a Recheck), Copy gate (early, short, open),
// parts 6/6, copied text sections, stamp, sideways, broken images.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [url, width = '1150', outdir = 'out/pt'] = process.argv.slice(2);
  const W = +width; fs.mkdirSync(outdir, { recursive: true });
  const tag = (url.match(/vr-(\d+)/) || ['', 'x'])[1] + '-' + W;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: 900 } });
  try { await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new URL(url).origin }); } catch (e) {}
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error' && !/youtube|net::|Failed to load resource/i.test(m.text())) errors.push(m.text()); });
  await page.goto(url);
  await page.evaluate(() => { try { localStorage.clear(); } catch (e) {} });
  await page.reload();
  const shot = async (name, sel) => {
    const p = path.join(outdir, `${tag}-${name}.png`);
    if (sel) { const el = await page.$(sel); if (el) { await el.screenshot({ path: p }); return; } }
    await page.screenshot({ path: p, fullPage: false });
  };
  await shot('01-top');
  // VR path
  const n = await page.$$eval('.vr-step', s => s.length);
  const models = await page.$$eval('.vr-step[data-step="0"] .vr-model', s => s.length);
  await shot('02-step1', '.vr-step[data-step="0"]');
  let timer = 'none';
  if (await page.$('.vr-timer button')) {
    await page.click('.vr-timer button'); await page.waitForTimeout(2200);
    timer = await page.$eval('.vr-timer .clock', e => e.textContent);
    await page.click('.vr-timer button');
  }
  await shot('03-build', '.vr-step[data-step="2"]');
  for (let i = 0; i < n; i++) await page.click(`.vr-step[data-step="${i}"] .vr-chk`);
  await page.check('#vr-sent');
  const badge = await page.$eval('#vr-badge', e => e.classList.contains('on'));
  await page.click('#vr-help summary');
  await page.$$eval('#vr-help img', ims => ims.forEach(i => i.loading = 'eager'));
  await page.waitForTimeout(800);
  const help = await page.$$eval('#vr-help img', ims => ims.filter(i => i.complete && i.naturalWidth > 0).length + '/' + ims.length);
  const sideVR = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  // Desk Day
  await page.click('.vr-path[data-path="vr-studio"]');
  await page.waitForTimeout(300);
  await shot('04-desk', '#vr-studio .wl-card');
  const type = await page.evaluate(() => window.VR.game.type);
  const lockedAtStart = await page.$eval('#cd-copy', b => b.disabled);
  const checkHiddenAtStart = await page.$eval('#vr-check', e => e.hidden);
  await page.evaluate(() => window.VR_TEST.auto());
  await page.waitForTimeout(400);
  const gameDone = await page.evaluate(() => window.VR_TEST.done());
  await shot('05-game-done', '#vr-game');
  const ckVisible = await page.$eval('#vr-check', e => !e.hidden);
  await shot('06-check', '#vr-check');
  const ck = await page.evaluate(() => window.VR_TEST.check());
  const writeVisible = await page.$eval('#vr-write', e => !e.hidden);
  // short answers keep the Copy button locked
  await page.fill('#cd-notes', 'too short');
  await page.fill('textarea[data-s="0"]', 'Also too short.');
  const lockedShort = await page.$eval('#cd-copy', b => b.disabled);
  await page.fill('#cd-notes', 'I noticed that every card in the game came from a real part of our lesson.');
  await page.focus('#cd-notes');
  await page.click('#vr-write .vr-chips button');   // chip words go into notes (a chip after an end mark would break a sentence)
  await page.fill('textarea[data-s="0"]', 'People in Florida used what their land and water gave them every day.');
  await page.fill('textarea[data-s="1"]', 'A good field historian checks every fact before she tells the story.');
  await page.fill('#cd-ev', 'The lesson says that people traded because each place in Florida had different things.');
  await page.fill('#cd-rf', 'I learned that every part of Florida has its own story, and I want to visit more of those places someday soon.');
  const parts = await page.evaluate(() => window.VR_TEST.parts().filter(Boolean).length + '/' + window.VR_TEST.parts().length);
  const open = await page.$eval('#cd-copy', b => !b.disabled);
  const stamp = await page.$eval('#vr-stamp', e => e.classList.contains('on'));
  await shot('07-write', '#vr-write');
  await page.click('#cd-copy');
  await page.waitForTimeout(500);
  let copied = '';
  try { copied = await page.evaluate(() => navigator.clipboard.readText()); } catch (e) {}
  if (!copied) copied = await page.$eval('#cd-fallback', t => t.value);
  const msg = await page.$eval('#cd-msg', e => e.textContent);
  const sections = ['FIELD CHECK', 'MY NOTES', 'MY 2 SENTENCES', 'MY EVIDENCE', 'MY REFLECTION'].filter(h => copied.includes(h)).length;
  const canvasName = await page.evaluate(() => window.VR.canvas);
  await shot('08-turnin', '.cd-turnin');
  const sideways = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  await page.screenshot({ path: path.join(outdir, `${tag}-09-full.png`), fullPage: true });
  const brokenImgs = await page.$$eval('img', ims => ims.filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src')).length);
  console.log(JSON.stringify({ page: tag, type, errors, steps: n, models, timer, badge, help, game: gameDone, checkHiddenAtStart, ckVisible, check: ck, writeVisible,
    copyGate: { lockedAtStart, lockedShort, open }, parts, copied: copied.startsWith(canvasName) ? 'ok ' + sections + '/5' : 'bad', msg, stamp,
    sideways: sideways || sideVR, brokenImgs }));
  await browser.close();
})();
