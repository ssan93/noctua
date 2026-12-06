const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new', args:['--use-angle=metal','--ignore-gpu-blocklist']});
  const run = async (name, w, h, fn) => {
    const p = await b.newPage(); await p.setViewport({width:w, height:h, isMobile:w<500, hasTouch:w<500});
    const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type()==='error' && errs.push(m.text()));
    await p.goto(base, {waitUntil:'networkidle0'}); await new Promise(r=>setTimeout(r,2600));
    await fn(p); console.log(name, errs.join(' | ') || 'ok'); await p.close();
  };
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  await run('zoom', 1440, 900, async p => { await p.click('.niche[data-i="3"]'); await wait(480); await p.screenshot({path:`${out}/z1.png`}); await wait(2600); await p.screenshot({path:`${out}/z2.png`}); await wait(4000); await p.screenshot({path:`${out}/z3.png`});
    const c = await p.$('#gl'); const bb = await c.boundingBox(); await p.mouse.move(bb.x+bb.width/2, bb.y+bb.height*0.45);
    for (let k=0;k<10;k++){ await p.mouse.wheel({deltaY:-240}); await wait(60); } await wait(1500); await p.screenshot({path:`${out}/z4.png`}); });
  await run('phone', 390, 844, async p => { await p.tap('.niche[data-i="0"]'); await wait(5500); await p.screenshot({path:`${out}/p1.png`}); });
  await b.close();
})();
