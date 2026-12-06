const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const p = await b.newPage(); await p.setViewport({width:1440,height:900});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message)); p.on('console', m=>m.type()==='error'&&errs.push(m.text()));
  await p.goto(base, {waitUntil:'networkidle0'}); await wait(2600);
  await p.click('.niche[data-i="0"]'); await wait(4000); await p.screenshot({path:out+'/s1.png'});
  const c = await (await p.$('#gl')).boundingBox(); const cx = c.x+c.width/2, cy = c.y+c.height*0.45;
  await p.mouse.move(cx, cy); await p.mouse.down(); for (let k=0;k<12;k++){ await p.mouse.move(cx-k*14, cy); await wait(16);} await p.mouse.up(); await wait(1500); await p.screenshot({path:out+'/s2.png'});
  for (let k=0;k<8;k++){ await p.mouse.wheel({deltaY:-200}); await wait(40);} await wait(600); await p.screenshot({path:out+'/s3.png'});
  const q = await b.newPage(); await q.setViewport({width:390,height:844,isMobile:true,hasTouch:true});
  await q.goto(base+'#ambre', {waitUntil:'networkidle0'}); await wait(3500); await q.screenshot({path:out+'/s4.png'});
  console.log(errs.join(' | ') || 'no errors'); await b.close();
})();
