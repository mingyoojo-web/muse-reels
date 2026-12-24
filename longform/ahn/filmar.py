"""Films every shot that is not filmed yet: one file per shot in partes/, two workers, stops before the time limit; run again to go on.
python3 filmar.py [seconds] [first frame] [last frame]        VER goes up when a shared drawing file changes in a way that shows"""
import hashlib, json, os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__)); VER = '1'; os.makedirs(D + '/partes', exist_ok=True)
def shots():
    S = json.loads(subprocess.run(['node', D + '/rodar.js', 'list'], capture_output=True, text=True, check=True).stdout)
    return [dict(a=a, b=b, s=s, f=f"{D}/partes/{s}_{hashlib.md5((VER + k).encode()).hexdigest()[:10]}.mp4") for a, b, s, k in S]
if __name__ == '__main__':
    lim = float(sys.argv[1]) if len(sys.argv) > 1 else 540; f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; f1 = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9; t0 = time.time(); S = shots(); json.dump(S, open(D + '/tomas.json', 'w'))
    todo = [x for x in S if x['a'] >= f0 and x['b'] <= f1 and not os.path.exists(x['f'])]; n = sum(x['b'] - x['a'] for x in todo); print(len(todo), 'shots,', n, 'frames to film', flush=True)
    # two balanced queues, each filmed by one browser
    Q = [[], []]; L = [0, 0]
    for x in todo: i = 0 if L[0] <= L[1] else 1; Q[i].append(x); L[i] += x['b'] - x['a']
    P = [subprocess.Popen([sys.executable, D + '/montar.py', 'part', *[f"{x['a']}-{x['b']}:{x['f']}" for x in q]]) for q in Q if q]
    while any(p.poll() is None for p in P):
        time.sleep(1)
        if time.time() - t0 > lim:
            for p in P: p.terminate()
            subprocess.run(['pkill', '-f', D + '/rodar.js']); print('time limit: run again'); break
    left = [x for x in S if x['a'] >= f0 and x['b'] <= f1 and not os.path.exists(x['f'])]; print('left', len(left), 'took', round(time.time() - t0))
