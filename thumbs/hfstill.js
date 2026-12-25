// node hfstill.js jobs.json   [{html, png, t}]  -> screenshots
const path=require('path'),fs=require('fs');const NPM=process.env.HF_NPM||'/home/claude/hf';const pp=require(path.join(NPM,'node_modules/puppeteer-core'));
const chrome=process.env.CHROME||['/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser'].find(f=>fs.existsSync(f));
(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2]));const b=await pp.launch({executablePath:chrome,headless:'new',args:['--no-sandbox','--allow-file-access-from-files']});const p=await b.newPage();await p.setViewport({width:1080,height:1920});p.on('console',m=>{const t=m.text();if(/JS|rror/.test(t))console.log(t)});
for(const j of J){try{await p.goto('file://'+j.html,{waitUntil:'load',timeout:20000});await p.evaluate(async t=>{await document.fonts.ready;tl.seek(t,false);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))},j.t);await p.screenshot({path:j.png,clip:{x:0,y:0,width:1080,height:1920}})}catch(e){console.log('FAIL',j.html,e.message.slice(0,160))}}
await b.close()})();
