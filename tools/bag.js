const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const errs=[];
  for (const [n,w,h] of [['desk',1440,900],['phone',390,780]]) {
    const p = await b.newPage(); await p.setViewport({width:w,height:h,isMobile:w<500,hasTouch:w<500}); p.on('pageerror', e=>errs.push(e.message));
    await p.goto(base, {waitUntil:'networkidle0'}); await wait(1500);
    await p.click('#bagBtn'); await wait(800); await p.screenshot({path:`${out}/${n}-empty.png`}); await p.click('#bagClose'); await wait(600);
    await p.goto(base+'#maree', {waitUntil:'networkidle0'}); await wait(2500); await p.click('#dAdd'); await wait(900);
    await p.click('#bagClose'); await wait(500); await p.click('#dNext'); await wait(1500); await p.click('#dAdd'); await wait(900);
    await p.click('.items li [data-d="1"]'); await wait(300); await p.click('#checkout'); await wait(300);
    await p.screenshot({path:`${out}/${n}-full.png`});
    console.log(n, 'badge', await p.$eval('#bagN', e=>e.textContent)); await p.close();
  }
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
