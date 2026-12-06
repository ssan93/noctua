const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const p = await b.newPage(); await p.setViewport({width:390,height:700,isMobile:true,hasTouch:true});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto(base, {waitUntil:'domcontentloaded'}); await wait(1700); await p.screenshot({path:out+'/g1.png'});
  await wait(1100); await p.screenshot({path:out+'/g2.png'});
  await wait(2500); await p.screenshot({path:out+'/g3.png'});
  await p.evaluate(()=>document.getElementById('gallery').scrollTo({top:500})); await wait(600); await p.screenshot({path:out+'/g4.png'});
  await p.tap('.niche[data-i="4"]'); await wait(450); await p.screenshot({path:out+'/g5.png'}); await wait(3000); await p.screenshot({path:out+'/g6.png'});
  await p.tap('#dBack'); await wait(1500); await p.screenshot({path:out+'/g7.png'});
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
