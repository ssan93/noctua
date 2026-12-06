const puppeteer = require('puppeteer-core');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const wait = ms => new Promise(r=>setTimeout(r,ms));
  // the user's phone in a browser: 460 x 690 visible (bars take the rest), and a small 375 x 600 one
  for (const [n,w,h] of [['big',460,690],['small',375,600],['tall',390,780]]) {
    const p = await b.newPage(); await p.setViewport({width:w,height:h,isMobile:true,hasTouch:true,deviceScaleFactor:1});
    await p.goto(base, {waitUntil:'networkidle0'}); await wait(2600); await p.screenshot({path:`${out}/${n}-g.png`});
    await p.goto(base+'#ambre', {waitUntil:'networkidle0'}); await wait(3000); await p.screenshot({path:`${out}/${n}-d.png`}); await p.close();
  }
  await b.close();
})();
