const puppeteer = require('puppeteer-core');
(async () => {
  const out = process.argv[2];
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const p = await b.newPage(); await p.setViewport({width:1440,height:900});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto('http://localhost:8777/', {waitUntil:'networkidle0'}); await new Promise(r=>setTimeout(r,2600));
  await p.click('.niche[data-i="1"]'); await new Promise(r=>setTimeout(r,3500));
  await p.click('#dBack'); await new Promise(r=>setTimeout(r,380)); await p.screenshot({path:out+'/c1.png'});
  await new Promise(r=>setTimeout(r,1500)); await p.screenshot({path:out+'/c2.png'});
  await p.click('.niche[data-i="4"]'); await new Promise(r=>setTimeout(r,3500)); await p.click('#dNext'); await new Promise(r=>setTimeout(r,3000)); await p.screenshot({path:out+'/c3.png'});
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
