"""stills: python3 montar.py stills t1,t2,... [cols]   -> hoja.jpg (contact sheet with the final look)
part:   python3 montar.py part <first> <last> <out.mp4>   films frames, applies the press look (press.so), encodes"""
import ctypes, json, math, os, struct, subprocess, sys
import numpy as np, cv2
os.environ.setdefault('OMP_NUM_THREADS', '1')
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080
lib = ctypes.CDLL(D + '/press.so'); lib.init(W, H); F = ctypes.c_float; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def read(f, n):
    b = b''
    while len(b) < n:
        c = f.read(n - len(b))
        if not c: return None
        b += c
    return b
def frames(args):
    p = subprocess.Popen(['node', D + '/rodar.js', *args], stdout=subprocess.PIPE)
    while True:
        h = read(p.stdout, 4)
        if h is None: break
        m = json.loads(read(p.stdout, struct.unpack('<I', h)[0])); j = read(p.stdout, struct.unpack('<I', read(p.stdout, 4))[0])
        yield m, cv2.imdecode(np.frombuffer(j, np.uint8), cv2.IMREAD_COLOR)
    if p.wait(): raise SystemExit('the page failed')
def look(m, im, out):
    t = m['t']; s = m['sh']; # gate weave (tiny, always) plus the shake of the shot
    dx = math.sin(t * 5.1) * .7 + math.sin(t * 11.3 + 1) * .4 + s * (math.sin(t * 97) * 15 + math.sin(t * 61) * 9); dy = math.sin(t * 6.7 + 2) * .8 + math.sin(t * 13.9) * .4 + s * (math.cos(t * 83) * 13 + math.sin(t * 71) * 8)
    lib.press(ptr(im), ptr(out), F(t), F(dx), F(dy), F(m['fl']), F(m['dk']), F(m['ct']), F(m['we']))
if __name__ == '__main__':
    out = np.empty((H, W, 3), np.uint8)
    if sys.argv[1] == 'stills':
        T = []; ms = []
        for m, im in frames(['stills', sys.argv[2]]):
            im = np.ascontiguousarray(im); look(m, im, out); ms.append(m['ms']); k = cv2.resize(out, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(k, f"{m['t']:g}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 60, 40), 2); T.append(k); cv2.imwrite(D + '/still.png', out[..., ::-1])
        c = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        while len(T) % c: T.append(np.zeros_like(T[0]))
        cv2.imwrite(D + '/hoja.jpg', np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88]); print('ms per frame', ms)
    else:   # python3 montar.py part 0-132:partes/x.mp4 132-270:partes/y.mp4 ...
        J = [(int(q.split(':')[0].split('-')[0]), int(q.split(':')[0].split('-')[1]), q.split(':', 1)[1]) for q in sys.argv[2:]]; it = frames(['part', ','.join(f'{a}-{b}' for a, b, _ in J)])
        for a, b, o in J:
            tmp = o[:-4] + '.tmp.mp4'; ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '60', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
            for _ in range(b - a): m, im = next(it); look(m, np.ascontiguousarray(im), out); ff.stdin.write(out.tobytes())
            ff.stdin.close()
            if ff.wait(): raise SystemExit('ffmpeg failed')
            os.replace(tmp, o); print('ok', a, b, o, flush=True)
