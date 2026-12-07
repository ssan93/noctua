const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const p = await b.newPage(); await p.setViewport({width:1440,height:900});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto(base+'#maree', {waitUntil:'networkidle0'}); await wait(5000);
  const c = await (await p.$('#gl')).boundingBox(); const cx = c.x+c.width*.5, cy = c.y+c.height*.54;
  await p.mouse.move(cx, cy); for (let k=0;k<7;k++){ await p.mouse.wheel({deltaY:-150}); await wait(30);} await wait(1200);
  await p.screenshot({path:`${out}/a.png`, clip:{x:c.x,y:c.y,width:c.width,height:c.height}});
  await p.mouse.down(); for (let k=0;k<14;k++){ await p.mouse.move(cx-k*12, cy); await wait(16);} await p.mouse.up(); await wait(1500);
  await p.screenshot({path:`${out}/b.png`, clip:{x:c.x,y:c.y,width:c.width,height:c.height}});
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
