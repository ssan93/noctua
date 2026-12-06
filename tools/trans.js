const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out, w, h] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const p = await b.newPage(); await p.setViewport({width:+w,height:+h,isMobile:+w<500,hasTouch:+w<500});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto(base, {waitUntil:'networkidle0'}); await wait(+w<500 ? 4500 : 2600);
  await (+w<500 ? p.tap('.niche[data-i="1"]') : p.click('.niche[data-i="1"]'));
  const t0 = Date.now();
  for (const t of [300, 700, 1000, 1300, 1700, 2200, 2700]) { await wait(t - (Date.now()-t0)); await p.screenshot({path:`${out}/t${t}.png`}); }
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
