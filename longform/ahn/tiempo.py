"""When every line starts and ends. Writes tiempos.json and tiempos.js."""
import json, soundfile as sf
from guion import L
from voz import clip
LEAD = {0: 1.1}          # quiet seconds before the first word of a chapter
CHAP = 0.75              # quiet seconds before the other chapters start (the chapter title comes in)
def times():
    t = 0.0; T = {}; C = []
    for x in L:
        if 'chapter' in x:
            C.append(dict(n=x['chapter'], title=x['title'], t=round(t, 3))); t += LEAD.get(x['chapter'], CHAP); continue
        d = sf.info(clip(x)).duration; T[x['id']] = [round(t, 3), round(t + d, 3)]; t += d + x['gap']
    return T, C, round(t, 3)
if __name__ == '__main__':
    T, C, total = times(); json.dump(dict(lines=T, chapters=C, total=total), open('tiempos.json', 'w')); open('tiempos.js', 'w').write('const TM=' + json.dumps(T) + ',CH=' + json.dumps(C, ensure_ascii=False) + f',TOTAL={total};\n')
    print('total', total, f'{int(total//60)}:{total%60:04.1f}'); print(' '.join(f"{c['n']}:{int(c['t']//60)}:{c['t']%60:04.1f}" for c in C))
