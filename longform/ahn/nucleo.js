// ===== common parts of the wide film: textures, light, air, 3D billboards, letters, map
const TX={};const tx=(n,f)=>TX[n]||(TX[n]=f());
const C2=(w,h)=>{const c=mk(w,h);return[c,c.getContext('2d')]};
const SC={};const sc=(n,f)=>{SC[n]=f};
const fr=x=>x-Math.floor(x);
const rnd=(i,s=0)=>P[(i*7919+s*104729+13)&65535];
const ease=x=>{x=cl(x);return 1-Math.pow(1-x,3)};
function cam(g,c,k,f){const a=c.length>3?[c.slice(0,3),c.slice(3)]:[c,c];const x=lerp(a[0][0],a[1][0],k),y=lerp(a[0][1],a[1][1],k),z=lerp(a[0][2],a[1][2],k);g.save();g.translate(CX,540);g.scale(z,z);g.translate(-x,-y);f(z);g.restore()}
const fill=(g,c)=>{g.fillStyle=c;g.fillRect(-400,-400,W+800,H+800)};
const glow=(g,x,y,r,a,c='255,246,224')=>{g.fillStyle=rg(g,x,y,r,[0,`rgba(${c},${a})`],[.4,`rgba(${c},${a*.32})`],[1,`rgba(${c},0)`]);g.fillRect(x-r,y-r,2*r,2*r)};
const lin=(g,x0,y0,x1,y1,...st)=>{g.fillStyle=vg(g,x0,y0,x1,y1,...st)};
const over=(g,op,a,f)=>{g.save();g.globalCompositeOperation=op;g.globalAlpha=a;f();g.restore()};
const blurC=(c,r,s=.5)=>{const[m,q]=C2(c.width*s,c.height*s);q.filter=`blur(${r*s}px)`;q.imageSmoothingQuality='high';q.drawImage(c,0,0,m.width,m.height);return m};
function tint(c,tone,a=1){const[m,q]=C2(c.width,c.height);q.drawImage(c,0,0);q.globalCompositeOperation='source-atop';q.globalAlpha=a;q.fillStyle=typeof tone==='string'?tone:G(tone);q.fillRect(0,0,m.width,m.height);return m}
const silL=(L,tone,a=1)=>L.map(c=>tint(c,tone,a));
function buildTx(){
 T.paper=noiseTex(960,540,(x,y)=>{const a=fbm(x*.012+4,y*.012,5),b=fbm(x*.2,y*.03+7,3);return[cl(200+(a-.5)*84+(b-.5)*24,0,255),1]});
 T.dirt=noiseTex(1100,520,(x,y)=>{const a=fbm(x*.02+3,y*.045,5),b=fbm(x*.22,y*.4,2);return[cl(112+(a-.5)*130+(b>.68?34:0)-(b<.3?26:0),0,255),1]});
 T.snow=noiseTex(1100,520,(x,y)=>{const a=fbm(x*.010+3,y*.05,5),b=fbm(x*.09,y*.30+9,3);return[cl(196+(a-.5)*110+(b-.5)*40,0,255),1]});
 T.cloud=noiseTex(1000,560,(x,y)=>{const a=fbm(x*.0055+11,y*.013+3,6);return[cl(58+Math.pow(a,1.5)*250,0,255),1]});
 T.storm=noiseTex(1000,560,(x,y)=>{const a=fbm(x*.0062+7,y*.0125+2,6);return[cl(12+Math.pow(cl(a*1.4-.18),2.0)*190,0,255),1]});
 T.fog=noiseTex(1100,420,(x,y)=>{const a=fbm(x*.0065+31,y*.014+5,5);return[226,ss(.40,.78,a)*ss(0,90,y)*ss(420,330,y)*ss(0,150,x)*ss(1100,950,x)*.9]});
 T.brick=bricks(1000,900,84,34,150,5);T.stone=bricks(1100,900,150,72,84,17);
 T.cloth=noiseTex(960,540,(x,y)=>{const a=fbm(x*.0045+2,y*.0045+9,4),f=Math.sin((x*.8+y*.35+a*300)*.036)*.5+.5;return[cl(30+f*60+a*40+((x+y)%3)*3,0,255),1]});
 T.wood=noiseTex(960,540,(x,y)=>{const pl=Math.floor(y/77),q=(y%77)/77,a=fbm(x*.006+pl*17,y*.09+pl*5,5),n=fbm(x*.03+pl*9,y*.5,3);return[cl((78+pl*37%26)*(.72+.5*a)+(n-.5)*36-(q<.035?60:0)-(q>.97?40:0),0,255),1]});
 T.puff=[0,1,2,3].map(s=>noiseTex(200,200,(x,y)=>{const dx=(x-100)/100,dy=(y-100)/100,r=Math.sqrt(dx*dx+dy*dy),a=fbm(x*.030+s*40,y*.030+s*9,4);const e=ss(1,.12,r+(a-.5)*1.05);return[cl(212+(a-.5)*110-dy*26,0,255),e*.85]}));
 T.puffD=T.puff.map(c=>tint(c,34,.86));
 T.cl2=noiseTex(380,490,(x,y)=>{const v=fbm(x*.10,y*.05,4),n=R();return[v>.5?255:0,.10*Math.abs(v-.5)*2+n*.05]});
}
// air
function puff(g,x,y,r,a,i=0,rot=0,dark){if(a<=.004)return;g.save();g.globalAlpha=cl(a);g.translate(x,y);g.rotate(rot);g.drawImage((dark?T.puffD:T.puff)[((i%4)+4)%4],-r,-r,2*r,2*r);g.restore()}
// a plume that rises from (x,y): n puffs, life L seconds, wind w px/s, rise v px/s, size r0 -> r1
function plume(g,x,y,u,o){const n=o.n||14,L=o.L||3.2;for(let i=0;i<n;i++){const q=fr(u/L+i/n+(o.s||0)*.37),s=rnd(i,(o.s||0)+3);const a=(o.a||.6)*ss(0,.12,q)*(1-ss(.35,1,q));puff(g,x+(o.w||60)*q*L+(s-.5)*(o.sp||30)*(1+q*3),y-(o.v||90)*q*L*(1-q*.25),lerp(o.r0||20,o.r1||140,Math.pow(q,.7)),a,i,s*6+q*(s-.5)*2,o.dark)}}
function fog(g,u,y,h,a,sp=22,s=0){for(let i=0;i<2;i++){g.globalAlpha=a*(i?.7:1);const w=2600,x=-340+((s*211+i*530)%400)-((u*sp*(i?1.6:1))%700)*(i?1:-1)*.8;g.drawImage(T.fog,x-(i?0:260),y-(i?h*.12:0),w,h);}g.globalAlpha=1}
function snowf(g,u,n,o={}){const w=o.w??-60,v=o.v??130,s0=o.s||1;g.fillStyle=o.c||'#f7f3e8';for(let i=0;i<n;i++){const z=.35+rnd(i,1)*1.1,sz=(1.1+rnd(i,2)*2.6)*z*s0,y=fr(rnd(i,3)+u*v*z/1180)*1180-50,x=fr(rnd(i,4)+u*w*z/2100+Math.sin(u*1.3+i)*.004)*2100-90;g.globalAlpha=(.35+.6*rnd(i,5))*(o.a??1);g.beginPath();g.arc(x,y,sz,0,6.3);g.fill()}g.globalAlpha=1}
function rainf(g,u,n,o={}){g.strokeStyle=o.c||'#dcd7cb';g.lineCap='round';for(let i=0;i<n;i++){const z=.5+rnd(i,1)*1.0,L=(34+rnd(i,2)*40)*z,y=fr(rnd(i,3)+u*(1.55+.5*rnd(i,6))*z)*1240-90,x=rnd(i,4)*2100-60-y*.16;g.globalAlpha=(.14+.34*rnd(i,5))*z*(o.a??1);g.lineWidth=1.1*z+.3;g.beginPath();g.moveTo(x,y);g.lineTo(x-L*.16,y+L);g.stroke()}g.globalAlpha=1}
function motes(g,u,n,x0,y0,x1,y1,a=.7){g.fillStyle='#fff8e6';for(let i=0;i<n;i++){const x=lerp(x0,x1,fr(rnd(i,1)+Math.sin(u*.21+i)*.03+u*.004*(i%3-1))),y=lerp(y0,y1,fr(rnd(i,2)-u*.012*(.4+rnd(i,3))));g.globalAlpha=a*(.25+.75*rnd(i,4))*(.6+.4*Math.sin(u*1.7+i*2));g.beginPath();g.arc(x,y,.8+rnd(i,5)*2.1,0,6.3);g.fill()}g.globalAlpha=1}
function birds(g,u,n,x,y,o={}){g.strokeStyle=o.c||'#14110f';g.lineCap='round';g.lineJoin='round';for(let i=0;i<n;i++){const t=u+rnd(i,2)*.4,vx=(o.vx||150)*(.6+rnd(i,3)*.9),vy=(o.vy||-120)*(.5+rnd(i,4)),X=x+(rnd(i,5)-.5)*(o.sx||240)+vx*t,Y=y+(rnd(i,6)-.5)*(o.sy||120)+vy*t+Math.sin(t*3+i)*10,s=(o.s||16)*(.6+rnd(i,7)*.8),f=Math.sin(t*(13+rnd(i,8)*5)+i*2);g.lineWidth=s*.17;g.beginPath();g.moveTo(X-s,Y-s*.55*f);g.quadraticCurveTo(X-s*.45,Y-s*.35*f-s*.12,X,Y);g.quadraticCurveTo(X+s*.45,Y-s*.35*f-s*.12,X+s,Y-s*.55*f);g.stroke()}}
const beam=(g,p,a)=>{const q=g.createLinearGradient((p[0]+p[2])/2,p[1],(p[4]+p[6])/2,p[5]);q.addColorStop(0,`rgba(255,250,232,${a})`);q.addColorStop(1,`rgba(255,250,232,${a*.06})`);g.fillStyle=q;g.beginPath();g.moveTo(p[0],p[1]);g.lineTo(p[2],p[3]);g.lineTo(p[4],p[5]);g.lineTo(p[6],p[7]);g.fill()};
// 3D billboards: camera {x,h,z,f,hz}
const p3=(c,x,y,z)=>{const d=z-c.z,k=c.f/d;return[CX+(x-c.x)*k,c.hz+(c.h-y)*k,k,d]};
// letters
const txt=(g,s,x,y,sz,o={})=>{g.font=`${o.w||''} ${sz}px ${o.f||'Archivo'}`.trim();g.textAlign=o.al||'center';g.textBaseline=o.bl||'middle';if(o.max){const w=g.measureText(s).width;if(w>o.max)g.font=`${o.w||''} ${sz*o.max/w}px ${o.f||'Archivo'}`.trim()}if(o.ls)g.letterSpacing=o.ls+'px';if(o.st){g.lineWidth=o.sw||8;g.lineJoin='round';g.strokeStyle=o.st;g.strokeText(s,x,y)}g.fillStyle=o.c||'#17130f';g.fillText(s,x,y);if(o.ls)g.letterSpacing='0px'};
const vtxt=(g,s,x,y,sz,o={})=>[...s].forEach((c,i)=>txt(g,c,x,y+i*(o.gap||sz*1.16),sz,Object.assign({f:'KR',w:900},o)));
// brush lines that look like handwriting (no readable words): column c, row r
function brushChar(g,x,y,s,i){g.save();g.translate(x,y);g.rotate((rnd(i,9)-.5)*.10);for(let k=0;k<6;k++){const h=rnd(i,k)<.55,a=(rnd(i,k+10)-.5)*s*.5,b=(k/5-.5)*s*.8;g.lineWidth=s*(.07+.07*rnd(i,k+20));g.beginPath();if(h){g.moveTo(-s*.40+a*.4,b);g.quadraticCurveTo(0,b-s*.07,s*.36+a*.3,b+s*.02)}else{g.moveTo(a,-s*.38);g.quadraticCurveTo(a+s*.05,0,a-s*(rnd(i,k+30)-.4)*.5,s*.40)}g.stroke()}g.restore()}
// sheet of paper with a soft shadow, drawn at 0,0
function sheet(g,w,h,o={}){g.save();g.shadowColor=`rgba(0,0,0,${o.sh??.75})`;g.shadowBlur=o.b??40;g.shadowOffsetX=o.sx??10;g.shadowOffsetY=o.sy??18;g.fillStyle=o.c||'#e8e1d0';if(o.torn){g.beginPath();let x=-w/2;g.moveTo(x,-h/2);let i=0;while(x<w/2){x+=20;g.lineTo(Math.min(x,w/2),-h/2+((i++*13)%15))}g.lineTo(w/2,h/2);x=w/2;while(x>-w/2){x-=20;g.lineTo(Math.max(x,-w/2),h/2-((i++*7)%17))}g.closePath();g.fill()}else g.fillRect(-w/2,-h/2,w,h);g.restore();g.save();g.globalAlpha=o.t??.42;g.globalCompositeOperation='multiply';g.drawImage(T.paper,-w/2,-h/2,w,h);g.restore()}
// ---- map of East Asia, drawn once. 84 x 110 px per degree
const MX=l=>(l-108)*84,MY=l=>(56-l)*110;
function buildMap(){const[c,g]=C2(42*84,29*110);g.fillStyle='#4b4742';g.fillRect(0,0,c.width,c.height);g.strokeStyle='rgba(18,16,14,.30)';g.lineWidth=2.4;for(let y=0;y<c.height;y+=17){g.beginPath();for(let x=0;x<=c.width;x+=26)g.lineTo(x,y+Math.sin(x*.016+y*.05)*4);g.stroke()}
 const ring=(g,r)=>{r.forEach(([x,y],i)=>i?g.lineTo(MX(x),MY(y)):g.moveTo(MX(x),MY(y)));g.closePath()};const P2={};for(const k in EA){const p=new Path2D();for(const r of EA[k])ring(p,r);P2[k]=p}T.geo=P2;
 g.save();g.shadowColor='rgba(0,0,0,.75)';g.shadowBlur=30;g.fillStyle='#7f7a72';for(const k of['asia','taiwan','japan','korea'])g.fill(P2[k]);g.restore();
 for(const[k,f]of[['asia','#837e76'],['taiwan','#837e76'],['japan','#a39d92'],['korea','#e0d9c9']]){g.fillStyle=f;g.fill(P2[k])}
 g.save();g.clip(P2.asia);g.globalAlpha=.5;g.globalCompositeOperation='multiply';g.drawImage(T.dirt,0,0,c.width,c.height);g.restore();
 g.lineJoin='round';g.lineWidth=5;g.strokeStyle='#2a2623';g.stroke(P2.asia);g.stroke(P2.japan);g.lineWidth=9;g.strokeStyle='#191512';g.stroke(P2.korea);g.fillStyle='#e0d9c9';g.fill(P2.korea);
 g.globalAlpha=.34;g.globalCompositeOperation='multiply';g.drawImage(T.paper,0,0,c.width,c.height);T.map=c;const[m,q]=C2(c.width/2,c.height/2);q.imageSmoothingQuality='high';q.drawImage(c,0,0,m.width,m.height);T.map2=m}
// view: [lon,lat,zoom] ; f draws on the map in map pixels, z = zoom
function mapView(g,v0,v1,k,f){if(!T.map)buildMap();const lo=lerp(v0[0],v1[0],k),la=lerp(v0[1],v1[1],k),z=Math.exp(lerp(Math.log(v0[2]),Math.log(v1[2]),k));fill(g,'#3a3733');g.save();g.translate(CX,540);g.scale(z,z);g.translate(-MX(lo),-MY(la));if(z<.62)g.drawImage(T.map2,0,0,T.map.width,T.map.height);else g.drawImage(T.map,0,0);f&&f(z);g.restore()}
const place=(g,z,lo,la,s,o={})=>{const x=MX(lo),y=MY(la),k=(o.k??1)/z;if(k<=0)return;if(!o.nd){g.fillStyle='#14100e';g.beginPath();g.arc(x,y,13*k,0,7);g.fill();g.fillStyle=o.dc||RED;g.beginPath();g.arc(x,y,9*k,0,7);g.fill()}if(s)txt(g,s,x+(o.dx??24)*k,y+(o.dy??0)*k,(o.sz||40)*k,{w:800,al:o.al||'left',st:o.st||'rgba(238,230,212,.95)',sw:12*k,c:o.c||'#15110f'})};
const country=(g,z,lo,la,s,sz,c='#17130f',a=1)=>{g.globalAlpha=a;txt(g,s,MX(lo),MY(la),sz/z,{f:'Archivo',w:800,c,ls:sz*.18/z,st:/^#f/.test(c)?'rgba(40,12,8,.55)':'rgba(214,205,186,.82)',sw:sz*.15/z});g.globalAlpha=1};
function route(g,z,pts,r,o={}){const M=pts.map(p=>[MX(p[0]),MY(p[1])]),q=[],at=i=>M[Math.max(0,Math.min(M.length-1,i))];for(let i=0;i<M.length-1;i++)for(let j=0;j<24;j++){const t=j/24,p=[at(i-1),at(i),at(i+1),at(i+2)],h=k=>.5*(2*p[1][k]+(p[2][k]-p[0][k])*t+(2*p[0][k]-5*p[1][k]+4*p[2][k]-p[3][k])*t*t+(3*p[1][k]-p[0][k]-3*p[2][k]+p[3][k])*t*t*t);q.push([h(0),h(1)])}q.push(M[M.length-1]);const n=Math.max(1,Math.floor(q.length*cl(r)));g.lineCap='round';g.lineJoin='round';if(o.dash)g.setLineDash(o.dash.map(v=>v/z));for(const[w,c]of[[(o.w||9)+6,'rgba(20,14,12,.55)'],[o.w||9,o.c||RED]]){g.lineWidth=w/z;g.strokeStyle=c;g.beginPath();q.slice(0,n).forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.stroke()}g.setLineDash([]);const e=q[n-1],p=q[Math.max(0,n-3)];if(o.head&&r>.05){const a=Math.atan2(e[1]-p[1],e[0]-p[0]);g.save();g.translate(...e);g.rotate(a);g.scale(1/z,1/z);g.fillStyle=o.c||RED;g.beginPath();g.moveTo(34,0);g.lineTo(-14,-24);g.lineTo(-14,24);g.fill();g.restore()}return e}
