// ===== the film: which scene is on screen at a given second. planos.js fills PL with [when, scene, arguments, options]
// when: 'a1' start of a line, 'a1+2.5' seconds after it, 'a1>' end of its speech, 'c3' start of chapter 3 ; options: x dissolve s, b dip from black s, w flash from white s
const when=s=>{let m=/^C(\d+)([+-][\d.]+)?$/.exec(s);if(m)return CH[+m[1]].t+(+m[2]||0);m=/^([a-z]\d+)(>)?([+-][\d.]+)?$/.exec(s);if(!m||!TM[m[1]])throw Error('when '+s);return TM[m[1]][m[2]?1:0]+(+m[3]||0)};
let SHL=[];
async function build(){await Promise.all([document.fonts.load('800 40px Archivo'),document.fonts.load('40px Abril','1919'),document.fonts.load('900 40px KR','大韓獨立'),document.fonts.load('700 40px RU','Ж')]);
 for(const k in FOTOS){const i=new Image();i.src=FOTOS[k];await i.decode();const c=mk(i.width,i.height);c.getContext('2d').drawImage(i,0,0);FT[k]=c}
 buildTx();buildFig();for(let i=0;i<16;i++)pf.push(person(false,i));for(let i=0;i<9;i++)pb.push(person(true,i));flagInit();
 SHL=PL.map(([w,s,a,o])=>({t:Math.max(0,Math.round(when(w)*30)/30),s,a:a||{},o:o||{}})).sort((a,b)=>a.t-b.t);SHL.forEach((s,i)=>{s.e=i<SHL.length-1?SHL[i+1].t:Math.round(TOTAL*30)/30;if(!SC[s.s])throw Error('scene '+s.s)});return SHL.map((s,i)=>{const p=i&&(s.o.x)?SHL[i-1]:null,n=SHL[i+1];const src=q=>[q.s,SC[q.s].toString(),q.a,+(q.e-q.t).toFixed(3)];return[Math.round(s.t*30),Math.round(s.e*30),s.s,JSON.stringify([src(s),s.o,p?src(p):0,n?[n.o.x||0,n.o.b||0]:0,s.t.toFixed(3)])]})}
const cv=document.getElementById('c'),cg=cv.getContext('2d');let off;
function one(g,s,t){const d=s.e-s.t,nx=(SHL[SHL.indexOf(s)+1]||{o:{}}).o.x||0;g.save();g.globalAlpha=1;g.globalCompositeOperation='source-over';g.filter='none';const m=SC[s.s](g,Math.max(0,t-s.t),d+nx,s.a)||{};g.restore();return m}
function draw(t){let i=SHL.length-1;while(i>0&&SHL[i].t>t+1e-6)i--;const s=SHL[i],u=t-s.t;let m;
 if(s.o.x&&u<s.o.x&&i>0){const k=u/s.o.x;const m0=one(cg,SHL[i-1],t);if(!off)off=mk(W,H);const g=off.getContext('2d');m=one(g,s,t);cg.save();cg.globalAlpha=k*k*(3-2*k);cg.drawImage(off,0,0);cg.restore();for(const q of['ct','fl','shake'])m[q]=lerp(m0[q]??(q==='ct'?.42:0),m[q]??(q==='ct'?.42:0),k)}else m=one(cg,s,t);
 let dk=m.dk??1;if(s.o.b&&u<s.o.b)dk*=ss(0,s.o.b,u);const n=SHL[i+1];if(n&&n.o.b&&n.t-t<.35)dk*=ss(0,.35,n.t-t);if(s.o.w&&u<s.o.w)m.fl=Math.max(m.fl||0,1-u/s.o.w);
 if(u<.10&&i>0&&!s.o.x&&!s.o.b&&!s.o.w)m.fl=Math.max(m.fl||0,.16*(1-u/.10));
 return{ct:m.ct??.42,fl:m.fl||0,sh:m.shake||0,dk,we:m.we??1}}
function frame(t){const m=draw(t);return[m,cv.toDataURL('image/jpeg',.93)]}
