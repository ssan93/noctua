const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const p = await b.newPage(); await p.setViewport({width:1440,height:900});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message)); p.on('console', m=>m.type()==='error'&&errs.push(m.text()));
  await p.goto(base+'#ambre', {waitUntil:'networkidle0'}); await wait(5000);
  const c = await (await p.$('#gl')).boundingBox(); await p.mouse.move(c.x+c.width*.5, c.y+c.height*.54);
  let n = 0;
  for (const steps of [0, 3, 3, 4, 5]) { for (let k=0;k<steps;k++){ await p.mouse.wheel({deltaY:-150}); await wait(30);} await wait(900); await p.screenshot({path:`${out}/z${n++}.png`, clip:{x:c.x,y:c.y,width:c.width,height:c.height}}); }
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
