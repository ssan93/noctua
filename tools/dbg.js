const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
  const p = await b.newPage(); await p.setViewport({width:1440,height:900});
  await p.goto('http://localhost:8777/#ambre', {waitUntil:'networkidle0'}); await new Promise(r=>setTimeout(r,5000));
  console.log(await p.evaluate(()=>{ const H = window.__hands; if (!H) return 'no hands';
    return Object.entries(H).map(([k,x])=>`${k}: name=${x.o.name} parent=${x.o.parent && x.o.parent.name} axis=${x.axis.toArray().map(v=>v.toFixed(2))} q0=${x.q0.toArray().map(v=>v.toFixed(3))} pos=${x.o.position.toArray().map(v=>v.toFixed(2))}`).join('\n'); }));
  await b.close();
})();
