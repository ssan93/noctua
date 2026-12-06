const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const p = await b.newPage(); await p.setViewport({width:1440,height:900,deviceScaleFactor:2});
  await p.goto('https://noctua-plum.vercel.app/', {waitUntil:'networkidle0'}); await new Promise(r=>setTimeout(r,3200));
  await p.addStyleTag({content:'.intro,.credit,.top{display:none!important}'});
  const r = await p.evaluate(()=>{const b=document.getElementById('row').getBoundingClientRect(); return {x:b.left-40,y:b.top-30,w:b.width+80,h:b.height+90};});
  await p.screenshot({path:process.argv[2], clip:{x:r.x,y:r.y,width:r.w,height:r.h}}); await b.close();
})();
