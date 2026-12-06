const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const p = await b.newPage(); await p.setViewport({width:390,height:844,isMobile:true,hasTouch:true});
  await p.goto('file://'+process.argv[2]); await new Promise(r=>setTimeout(r,1500));
  console.log(await p.evaluate(()=>{const r=document.getElementById('row'); r.scrollTo({left:2*r.clientWidth}); return [r.clientWidth, r.scrollWidth, r.scrollLeft, getComputedStyle(r).overflowX];}));
  await new Promise(r=>setTimeout(r,800));
  console.log(await p.evaluate(()=>document.getElementById('row').scrollLeft));
  await b.close();
})();
