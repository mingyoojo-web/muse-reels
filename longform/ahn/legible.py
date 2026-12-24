"""how bright and busy the picture is behind every subtitle, from the filmed shots"""
import subprocess,numpy as np,json
from concurrent.futures import ThreadPoolExecutor
from filmar import shots
from textos import subs,lines2
S=shots(); Q=subs()[:-1]
def one(o):
    a,b,t=o; r=[]; LN=lines2(t).split('\\N'); w=int(max(len(l) for l in LN)*29); y0=1080-58-66*len(LN)*1.0-6
    for q in (.2,.5,.85):
        f=int(round((a+(b-a)*q)*30)); x=next(s for s in S if s['a']<=f<s['b']); u=(f-x['a'])/30
        cw=min(1900,w)//2*2; ch=int(1080-50-y0)//2*2
        d=subprocess.run(['ffmpeg','-v','error','-ss',f'{u:.4f}','-i',x['f'],'-frames:v','1','-vf',f'crop={cw}:{ch}:{(1920-cw)//2}:{int(y0)},scale=iw/3:-2:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout
        if not d: continue
        g=np.frombuffer(d,np.uint8).astype(float); r.append((g.mean(),g.std(),np.mean(g>170)))
    r=np.array(r); return dict(a=round(a,2),b=round(b,2),t=t,mean=round(r[:,0].max(),0),std=round(r[:,1].max(),0),lit=round(r[:,2].max(),2),shot=x['s'])
with ThreadPoolExecutor(2) as p: R=list(p.map(one,Q))
json.dump(R,open('legible.json','w'),ensure_ascii=False)
R.sort(key=lambda r:-(r['mean']+1.2*r['std']))
for r in R[:60]: print(f"{int(r['a']//60)}:{r['a']%60:05.2f} mean {r['mean']:.0f} std {r['std']:.0f} lit {r['lit']} {r['shot']:11} {r['t'][:70]}")
