const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const errs=[];
  for (const [n,w,h] of [['desk',1440,900],['phone',390,780]]) {
    const p = await b.newPage(); await p.setViewport({width:w,height:h,isMobile:w<500,hasTouch:w<500});
    p.on('pageerror', e=>errs.push(e.message));
    await p.goto(base+'#maree', {waitUntil:'networkidle0'}); await wait(3000); await p.screenshot({path:`${out}/${n}1.png`});
    await p.click('#loupe'); await wait(1200); await p.screenshot({path:`${out}/${n}2.png`});
    await p.click('#loupe'); await wait(1500); await p.screenshot({path:`${out}/${n}3.png`}); await p.close();
  }
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
