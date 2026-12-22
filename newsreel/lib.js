const W=1080,H=1920,CX=504,RED='#c8281a';
let seed=11;const R=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
const rr=(a,b)=>a+(b-a)*R(),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k;
const ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c};
const P=new Float32Array(65536);for(let i=0;i<65536;i++)P[i]=R();
const vn=(x,y)=>{const xi=Math.floor(x),yi=Math.floor(y),fx=x-xi,fy=y-yi,u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy),g=(a,b)=>P[((a&255)+((b&255)<<8))];return lerp(lerp(g(xi,yi),g(xi+1,yi),u),lerp(g(xi,yi+1),g(xi+1,yi+1),u),v)};
const fbm=(x,y,o=5)=>{let s=0,a=.5,n=0;for(let i=0;i<o;i++){s+=a*vn(x,y);n+=a;x=x*2.03+17;y=y*2.03+9;a*=.5}return s/n};
const G=v=>{v=Math.round(cl(v,0,255));return`rgb(${v},${v},${v})`};
function noiseTex(w,h,f){const c=mk(w,h),g=c.getContext('2d'),d=g.createImageData(w,h),p=d.data;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,q=f(x,y);p[i]=p[i+1]=p[i+2]=q[0];p[i+3]=q[1]*255}g.putImageData(d,0,0);return c}
const path=(g,s)=>{const p=new Path2D(s);return p};
// ---- cloth flag, WebGL: folds with light coming through the cloth
let FL,fg,fu={};
function glProg(g,fs){const v='#version 300 es\nin vec2 p;out vec2 q;void main(){q=p*.5+.5;gl_Position=vec4(p,0,1);}';const pr=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,fs]]){const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(h));g.attachShader(pr,h)}g.linkProgram(pr);g.useProgram(pr);const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(pr,'p');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);return pr}
function flagTex(){const w=1200,h=800,c=mk(w,h),g=c.getContext('2d');g.fillStyle='#e9e4d8';g.fillRect(0,0,w,h);
 const n=noiseTex(600,400,(x,y)=>{const a=fbm(x*.02,y*.02,4),b=(x%2+y%2)*.5;return[60,.05+.16*Math.pow(a,2)+.04*b]});g.drawImage(n,0,0,w,h);
 const r=h/4;g.save();g.translate(w/2,h/2);g.save();g.rotate(Math.atan2(2,3));g.fillStyle='#26282c';g.beginPath();g.arc(0,0,r,0,7);g.fill();g.fillStyle=RED;g.beginPath();g.arc(0,0,r,Math.PI,0);g.fill();g.beginPath();g.arc(-r/2,0,r/2,0,7);g.fill();g.fillStyle='#26282c';g.beginPath();g.arc(r/2,0,r/2,0,7);g.fill();g.restore();
 const an=Math.atan2(2,3),d=2*r;const tri=(a,b)=>{g.save();g.rotate(a);g.translate(d*.93,0);g.fillStyle='#17181a';b.forEach((s,i)=>{const x=(i-1)*d/8;const t=d/12,L=d/2;if(s)g.fillRect(x-t/2+rr(-2,2),-L/2,t+rr(-3,3),L);else{g.fillRect(x-t/2,-L/2,t+rr(-2,2),L*.46);g.fillRect(x-t/2,L*.04,t+rr(-2,2),L*.46)}});g.restore()};
 tri(Math.PI+an,[1,1,1]);tri(an,[0,0,0]);tri(-an,[0,1,0]);tri(Math.PI-an,[1,0,1]);g.restore();
 const m=noiseTex(300,200,(x,y)=>[235,.35*ss(.58,.75,fbm(x*.09,y*.09,4))]);g.globalAlpha=.7;g.drawImage(m,0,0,w,h);g.globalAlpha=1;g.strokeStyle='rgba(120,110,95,.5)';g.lineWidth=10;g.strokeRect(5,5,w-10,h-10);return c}
function flagInit(){FL=mk(1300,1000);fg=FL.getContext('webgl2',{premultipliedAlpha:false,preserveDrawingBuffer:true});const pr=glProg(fg,`#version 300 es
precision highp float;in vec2 q;out vec4 o;uniform sampler2D s;uniform float t,a,L;uniform vec2 r;
float z(vec2 u){float k=u.x;return a*pow(k,.8)*(.62*sin(8.2*k-t*7.+u.y*1.6)+.34*sin(14.7*k-t*10.5-u.y*3.1+1.)+.16*sin(23.*k-t*15.+u.y*6.+2.)+.10*sin(31.*k+u.y*11.-t*9.));}
void main(){vec2 p=vec2(q.x,1.-q.y);vec2 u=vec2((p.x-.02)/.90,(p.y-.17)/.66);float k=max(u.x,0.);
 u.y-=a*k*(.17*sin(6.4*k-t*6.2)+.05*sin(12.*k-t*9.))+.05*k*k;u.x+=a*.10*k*cos(8.2*k-t*7.+u.y*1.6);
 float e=fwidth(u.x)*1.2,f=fwidth(u.y)*1.2;float al=smoothstep(0.,e,u.x)*smoothstep(1.,1.-e,u.x)*smoothstep(0.,f,u.y)*smoothstep(1.,1.-f,u.y);
 if(al<=0.){o=vec4(0);return;}
 vec2 h=vec2(.004,0.);float dx=(z(u+h)-z(u-h))/.008,dy=(z(u+h.yx)-z(u-h.yx))/.008;
 vec3 n=normalize(vec3(-dx*.17,-dy*.5,1.));vec3 l=normalize(vec3(-.75,-.35,.55));float d=dot(n,l);
 vec3 c=texture(s,vec2(u.x,u.y)).rgb;float sh=.34+.72*smoothstep(-.35,.95,d);float th=.22*smoothstep(.2,-.6,d);
 c*=sh*L;c+=c*th;float sp=pow(max(dot(n,normalize(l+vec3(0,0,1))),0.),18.);c+=sp*.10*L;o=vec4(c,al);}`);
 const tx=fg.createTexture();fg.bindTexture(fg.TEXTURE_2D,tx);fg.texImage2D(fg.TEXTURE_2D,0,fg.RGBA,fg.RGBA,fg.UNSIGNED_BYTE,flagTex());fg.generateMipmap(fg.TEXTURE_2D);fg.texParameteri(fg.TEXTURE_2D,fg.TEXTURE_MIN_FILTER,fg.LINEAR_MIPMAP_LINEAR);for(const n of['t','a','L','r'])fu[n]=fg.getUniformLocation(pr,n)}
function flag(w,h,t,a=1,L=1){if(FL.width!==w||FL.height!==h){FL.width=w;FL.height=h}fg.viewport(0,0,w,h);fg.uniform1f(fu.t,t);fg.uniform1f(fu.a,a);fg.uniform1f(fu.L,L);fg.uniform2f(fu.r,w,h);fg.clearColor(0,0,0,0);fg.clear(fg.COLOR_BUFFER_BIT);fg.drawArrays(fg.TRIANGLES,0,3);return FL}
// ---- old press-photo look: tone, halation, dot screen, grain, scratches; only red survives
let PO,pg,pu={};
function postInit(){PO=mk(W,H);pg=PO.getContext('webgl2',{preserveDrawingBuffer:true});const pr=glProg(pg,`#version 300 es
precision highp float;in vec2 q;out vec4 o;uniform sampler2D s;uniform float t,fl,dk,ct;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec2 R=vec2(1080.,1920.);float f=floor(t*15.);vec2 p=vec2(q.x,1.-q.y);p+=vec2(h(vec2(f,3.))-.5,h(vec2(f,7.))-.5)*vec2(1.6,2.2)/R;
 vec3 c=texture(s,p).rgb;vec3 b=textureLod(s,p,4.2).rgb*.6+textureLod(s,p,5.6).rgb*.4;
 float red=smoothstep(.10,.30,c.r-max(c.g,c.b));float y=dot(c,vec3(.36,.52,.12)),by=dot(b,vec3(.36,.52,.12));
 y+=.30*max(by-.42,0.)*smoothstep(.1,.5,ct);y=mix(y,y*y*(3.-2.*y),ct);y=y*(1.+(h(vec2(f,1.))-.5)*.05);
 vec2 px=p*R;vec2 g=mat2(.7071,-.7071,.7071,.7071)*px*(3.14159/3.1);float d=(cos(g.x)*cos(g.y))*.5;y+=d*.17*smoothstep(.03,.3,y)*smoothstep(1.,.62,y);
 float gr=h(floor(px/1.6)+f*vec2(17.,31.))-.5;y+=gr*.085*(.45+.55*smoothstep(0.,.35,y));
 vec2 v=(p-vec2(.47,.42))*vec2(1.05,1.);y*=1.-.62*smoothstep(.34,.92,length(v));
 for(int i=0;i<2;i++){float a=h(vec2(floor(t*7.)+float(i)*9.,5.));float x=h(vec2(floor(t*3.)+float(i)*4.,2.));y+=step(.62,a)*.16*smoothstep(1.3/1080.,0.,abs(p.x-x-.0015*sin(p.y*9.)))*(.4+.6*h(vec2(floor(p.y*40.),f)));}
 for(int i=0;i<5;i++){vec2 k=vec2(h(vec2(f,float(i)+20.)),h(vec2(f,float(i)+40.)));float r=length((p-k)*vec2(1.,1.78));y+=step(.55,h(vec2(f,float(i)+60.)))*.5*smoothstep(.0035*h(k)+.0012,.0008,r)*(h(k.yx)>.5?1.:-1.);}
 y=clamp(y*dk,0.,1.);y=mix(y,1.,fl);
 vec3 tn=mix(vec3(.050,.043,.038),vec3(.53,.485,.42),smoothstep(0.,.55,y));tn=mix(tn,vec3(.965,.93,.855),smoothstep(.45,1.,y));
 vec3 rc=vec3(.86,.13,.085)*(.22+1.05*y*1.55);o=vec4(mix(tn,rc,red*(1.-fl)),1.);}`);
 const tx=pg.createTexture();pg.bindTexture(pg.TEXTURE_2D,tx);pg.texParameteri(pg.TEXTURE_2D,pg.TEXTURE_MIN_FILTER,pg.LINEAR_MIPMAP_LINEAR);pg.texParameteri(pg.TEXTURE_2D,pg.TEXTURE_WRAP_S,pg.CLAMP_TO_EDGE);pg.texParameteri(pg.TEXTURE_2D,pg.TEXTURE_WRAP_T,pg.CLAMP_TO_EDGE);for(const n of['t','fl','dk','ct'])pu[n]=pg.getUniformLocation(pr,n)}
function post(src,t,fl,dk,ct){pg.uniform1f(pu.ct,ct);pg.texImage2D(pg.TEXTURE_2D,0,pg.RGBA,pg.RGBA,pg.UNSIGNED_BYTE,src);pg.generateMipmap(pg.TEXTURE_2D);pg.uniform1f(pu.t,t);pg.uniform1f(pu.fl,fl);pg.uniform1f(pu.dk,dk);pg.drawArrays(pg.TRIANGLES,0,3);return PO}
// ---- painting helpers: shade inside a shape, light edge on the side the sun is on
function inside(g,blur,fn){g.save();g.globalCompositeOperation='source-atop';if(blur)g.filter=`blur(${blur}px)`;fn(g);g.restore()}
function rim(c,dx,dy,a,b=1.5){const m=mk(c.width,c.height),g=m.getContext('2d');g.drawImage(c,0,0);g.globalCompositeOperation='source-in';g.fillStyle='#fff';g.fillRect(0,0,m.width,m.height);g.globalCompositeOperation='destination-out';g.drawImage(c,dx,dy);const q=c.getContext('2d');q.save();q.globalCompositeOperation='source-atop';q.globalAlpha=a;q.filter=`blur(${b}px)`;q.drawImage(m,0,0);q.restore();return c}
