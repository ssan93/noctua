const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  const p = await b.newPage(); await p.setViewport({width:390,height:780,isMobile:true,hasTouch:true,deviceScaleFactor:2});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto(base+'#sauge', {waitUntil:'networkidle0'}); await wait(5000);
  const c = await (await p.$('#gl')).boundingBox(); const cx = c.x+c.width/2, cy = c.y+c.height*.54;
  const cdp = await p.target().createCDPSession();
  const touch = (type, pts) => cdp.send('Input.dispatchTouchEvent', {type, touchPoints: pts.map(([x,y],id)=>({x,y,id}))});
  // pinch out from 40px apart to 220px apart
  await touch('touchStart', [[cx-20,cy],[cx+20,cy]]);
  const t0 = Date.now();
  for (let k=1;k<=24;k++){ const d = 20 + k*4; await touch('touchMove', [[cx-d,cy],[cx+d,cy]]); await wait(16); }
  await touch('touchEnd', []);
  const pinchMs = Date.now() - t0; await wait(800);
  await p.screenshot({path:`${out}/p1.png`, clip:c});
  // one-finger drag afterwards: the watch should turn, zoomed
  await touch('touchStart', [[cx,cy]]); for (let k=1;k<=12;k++){ await touch('touchMove', [[cx-k*10,cy]]); await wait(16);} await touch('touchEnd', []); await wait(1200);
  await p.screenshot({path:`${out}/p2.png`, clip:c});
  const fps = await p.evaluate(() => new Promise(r => { let n=0; const t=performance.now(); const f=()=>{ n++; if (performance.now()-t<1000) requestAnimationFrame(f); else r(n); }; requestAnimationFrame(f); }));
  console.log('pinch took', pinchMs, 'ms for 24 moves; fps after', fps, errs.join(' | ') || 'no errors'); await b.close();
})();
