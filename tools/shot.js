// Screenshots the site at desktop and phone sizes. Usage: node tools/shot.js <url-or-file> <outdir>
const puppeteer = require('puppeteer-core');
(async () => {
  const [target, out] = process.argv.slice(2);
  const url = target.startsWith('http') ? target : 'file://' + target;
  const b = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new'});
  const views = [
    ['desk', 1440, 900, '', async p => {}],
    ['deskhover', 1440, 900, '', async p => { await p.hover('.niche[data-i="3"]'); }],
    ['detail', 1440, 900, '#maree', async p => {}],
    ['detailmacro', 1440, 900, '#aurore', async p => { await p.click('#v-macro'); }],
    ['phone', 390, 844, '', async p => {}],
    ['phoneswipe', 390, 844, '', async p => { await p.evaluate(() => document.getElementById('row').scrollTo({left: 2 * 390})); }],
    ['phonedetail', 390, 844, '#opera', async p => {}],
  ];
  for (const [name, w, h, hash, act] of views) {
    const p = await b.newPage(); await p.setViewport({width: w, height: h, deviceScaleFactor: 1, isMobile: w < 500, hasTouch: w < 500});
    const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    await p.goto(url + hash, {waitUntil: 'networkidle0'}); await new Promise(r => setTimeout(r, 2600));
    await act(p); await new Promise(r => setTimeout(r, 1300));
    await p.screenshot({path: `${out}/${name}.png`}); console.log(name, errs.join(' | ') || 'ok'); await p.close();
  }
  await b.close();
})();
