import os
import re
import sys
import json
import time
import importlib
import subprocess
import zipfile
import numpy as np
from PIL import Image
from core import *
import scenes
import scenes_people  # noqa: F401  (registers crowd, photo and movie scenes)
import scenes_joseon  # noqa: F401  (Joseon palace, courtroom, robe, banquet scenes)
from scenes import REG
from audio import synth, write_wav, SR as AUDIO_SR

BASE = os.path.abspath(os.environ.get('REELS_OUT', 'out'))
EP_MOD = importlib.import_module(os.environ.get('REELS_EPISODES', 'episodes'))
EPISODES, SERIES = EP_MOD.EPISODES, EP_MOD.SERIES
VOICE = getattr(EP_MOD, 'VOICE', None)          # None = no narration (captions only)

# viewer-facing words and file names. Korean defaults; an episodes file can override any of them with UI = {...}
UI = dict(
    label='{series} · {n}화', file='{series} {n}화', zip='{n}화 컷 파일', zipdir='{n}화 컷',
    cut_header='{series} {n}화 컷 목록 (자막 없는 컷, 30fps, 1080x1920)', sec='초', endcard_note='엔딩 카드: 다음 화 예고',
    sfx_file='효과음.wav', sfx_note='효과음.wav: 효과음만 담은 트랙 (코드로 만든 합성음)',
    voice_file='나레이션.wav', voice_note='나레이션.wav: 나레이션만 담은 트랙', list_file='컷 목록.txt',
)
UI.update(getattr(EP_MOD, 'UI', {}))
scenes.UI.update({k: v for k, v in UI.items() if k in scenes.UI})

CONTRAST = {'push': 'pan_l', 'pull': 'pan_r', 'pan_l': 'push', 'pan_r': 'pull', 'tilt_up': 'push',
            'tilt_down': 'pull', 'drift': 'push', 'crash': 'pan_r', 'still': 'push'}
DRONE = [55.0, 49.0, 46.25, 41.2]
SFX_FILTER = 'volume=3dB,alimiter=limit=0.75:attack=5:release=50:level=false'
# narration on top, effects ducked under the voice, whole mix at -14 LUFS with peaks under -1.5 dBTP
MIX_FILTER = ('[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[vk][vm];'
              '[0:a]volume=-5dB[s];[s][vk]sidechaincompress=threshold=0.015:ratio=6:attack=15:release=350[sd];'
              '[sd][vm]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]')


def safe_name(t):
    return re.sub(r'[^0-9A-Za-z가-힣ㄱ-ㅎ一-鿿 ._-]', '', t).strip()


def ui(key, n):
    return UI[key].format(series=SERIES, n=n)


def parse(spec):
    b = spec.endswith('#b')
    if b:
        spec = spec[:-2]
    name, _, arg = spec.partition(':')
    return name, arg, b


def load_voice(n):
    p = f'{BASE}/ep{n}/voice.json'
    if VOICE and os.path.exists(p):
        with open(p) as f:
            man = json.load(f)
        if len(man['lines']) == len(EPISODES[n]['lines']):
            return man
    return None


def speech_end(path):
    # seconds to the end of the last audible sound in a narration clip
    import soundfile as sf
    data, sr = sf.read(path, dtype='float32')
    if data.ndim > 1:
        data = data.mean(axis=1)
    hop = int(0.01 * sr)
    rms = np.array([np.sqrt(np.mean(data[i:i + hop] ** 2)) for i in range(0, len(data) - hop, hop)])
    if not len(rms) or rms.max() <= 0:
        return len(data) / sr
    idx = np.nonzero(rms > 0.06 * rms.max())[0]
    return (idx[-1] + 1) * hop / sr if len(idx) else len(data) / sr


def build(n):
    ep = EPISODES[n]
    lines = ep['lines']
    man = load_voice(n)
    cut_cfg = ep.get('cut')   # dict(trim=s, black=s): end mid-word, hard cut to black, then the end card
    vcut = None
    if man:
        durs = [max(man['min_line'], man['lead'] + it['dur'] + man['tail']) for it in man['lines']]
        if cut_cfg:
            vcut = max(0.4, speech_end(man['lines'][-1]['file']) - cut_cfg.get('trim', 0.1))
            durs[-1] = max(1.2, man['lead'] + vcut)
    else:
        raw = []
        for line in lines:
            text, big = line[0], line[3]
            d = 0.65 + count_chars(text) / 5.3
            if big:
                d = max(d, 3.8)
            raw.append(min(max(d, 2.6), 7.4))
        k = 57.2 / sum(raw)
        durs = [r * k for r in raw]
    L, cuts = [], []
    t = 0.0
    for i, (line, d) in enumerate(zip(lines, durs)):
        text, facts, scs, big = line[:4]
        times = None
        if man:
            vd = man['lines'][i]['dur']
            ws = [spoken_weight(w) for w, _ in tokens(text)]
            tot, acc, times = sum(ws), 0.0, []
            for w in ws:
                times.append(max(0.0, man['lead'] + vd * 0.94 * acc / tot - 0.06))
                acc += w
        L.append(dict(text=text, start=t, end=t + d, big=big, n=count_chars(text), facts=facts, times=times,
                      vcut=vcut if (vcut is not None and i == len(lines) - 1) else None))
        if len(scs) >= 2:
            parts = [(scs[0], d / 2, 0.0, d / 2), (scs[1], d / 2, 0.0, d / 2)]
        elif d > 3.9:
            parts = [(scs[0], d / 2, 0.0, d), (scs[0] + '#b', d / 2, d / 2, d)]
        else:
            parts = [(scs[0], d, 0.0, d)]
        for (spec, cd, toff, sdur) in parts:
            cuts.append(dict(spec=spec, start=t, dur=cd, toff=toff, sdur=sdur, line=i))
            t += cd
    if cut_cfg:
        bl = cut_cfg.get('black', 0.9)
        cuts.append(dict(spec='blackout', start=t, dur=bl, toff=0.0, sdur=bl, line=None))
        t += bl
    nxt = ep['next']
    cuts.append(dict(spec='endcard:' + '|'.join([nxt[0], nxt[1], SERIES]), start=t, dur=2.8, toff=0.0, sdur=2.8, line=None))
    f = 0
    for c in cuts:
        f1 = int(round((c['start'] + c['dur']) * FPS))
        c['f0'] = f
        c['frames'] = f1 - f
        f = f1
    prev = None
    for c in cuts:
        name, arg, b = parse(c['spec'])
        mv = REG[name].move
        if b:
            mv = CONTRAST.get(mv, 'push')
        if mv == prev and mv != 'still':
            mv = CONTRAST.get(mv, 'push')
        c['move'] = mv
        prev = mv
    return L, cuts, f


class Encoder:
    def __init__(self, path):
        self.path = path
        self.tmp = path[:-4] + '.part.mp4'
        self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                   '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23',
                                   '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p',
                                   '-r', str(FPS), '-movflags', '+faststart', self.tmp], stdin=subprocess.PIPE)

    def write(self, arr):
        self.p.stdin.write(arr.tobytes())

    def close(self):
        self.p.stdin.close()
        if self.p.wait() != 0:
            raise RuntimeError('ffmpeg failed: ' + self.path)
        os.replace(self.tmp, self.path)


def seed_for(n, c, name):
    return n * 1000 + (c['line'] if c['line'] is not None else 99) * 10 + len(name)


def frame_at(n, L, cuts, ci, k, sc, post, caps):
    c = cuts[ci]
    if getattr(sc, 'pure', False):
        arr = np.zeros((H, W, 3), np.uint8)
        return arr, Image.fromarray(arr)
    fi = c['f0'] + k
    tg = fi / FPS
    tl = k / FPS + c['toff']
    u = tl / c['sdur']
    canvas = sc.render(tl, u)
    z, cx, cy, rot = cam_params(c['move'], k / max(1, c['frames'] - 1), tg, ci, k, sc.kick(tl))
    frame = camera(canvas, z, cx, cy, rot)
    flash = sc.flash(tl) + (0.12 if k == 0 and ci > 0 else 0.0)
    arr = post.apply(frame, fi, flash)
    im = Image.fromarray(arr)
    caps.draw_label(im)
    if c['line'] is not None:
        l = L[c['line']]
        caps.draw(im, l['text'], tg - l['start'], l['big'], l['n'], l['times'])
    return arr, im


def missing_photos(n):
    # photo keys used by this episode that have no file in the photo folder
    pdir = os.environ.get('REELS_PHOTOS', 'photos')
    keys = []
    for line in EPISODES[n]['lines']:
        for spec in line[2]:
            if spec.startswith('photo:'):
                key = spec[6:].split('|')[0]
                if key and not any(os.path.exists(os.path.join(pdir, key + e)) for e in ('.jpg', '.jpeg', '.png', '.webp')):
                    keys.append(key)
    return sorted(set(keys))


def test(n, out_path, picks=None, scale=0.25):
    L, cuts, nf = build(n)
    post = Post(seed=n)
    caps = Captions(ui('label', n))
    tiles = []
    idx = picks if picks else list(range(len(cuts)))
    t0 = time.time()
    for ci in idx:
        c = cuts[ci]
        name, arg, b = parse(c['spec'])
        sc = REG[name](arg, c['sdur'], seed_for(n, c, name))
        k = int(c['frames'] * 0.7)
        _, im = frame_at(n, L, cuts, ci, k, sc, post, caps)
        tiles.append(im.resize((int(W * scale), int(H * scale)), Image.Resampling.LANCZOS))
    per = (time.time() - t0) / len(idx)
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    tw, th = tiles[0].size
    sheet = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out_path, quality=85)
    voiced = 'narration timing' if load_voice(n) else 'no narration'
    print(f'{n}: {len(cuts)} cuts, {nf} frames ({nf / FPS:.1f}s, {voiced}), test {per:.2f}s/frame incl. scene setup')
    miss = missing_photos(n)
    if miss:
        print(f'{n}: missing photos (silhouette card will be used): {", ".join(miss)}')


def voice(n):
    from narrate import narrate
    out_dir = f'{BASE}/ep{n}'
    os.makedirs(out_dir, exist_ok=True)
    narrate(n, EPISODES, VOICE, out_dir)


def mix_audio(n, L, nf, events, out_dir, mute=None):
    total = nf / FPS
    audio = synth(total, sorted(events, key=lambda e: e[0]), seed=n, base_f=DRONE[(n - 1) % len(DRONE)])
    for (a, b) in (mute or []):
        # dead silence for a hard cut, then a short fade back in for the end card
        i0, i1 = int(a * AUDIO_SR), min(len(audio), int(b * AUDIO_SR))
        f0 = min(i0, int(0.004 * AUDIO_SR))
        if f0 > 0:
            audio[i0 - f0:i0] *= np.linspace(1, 0, f0, dtype=np.float32)[:, None]
        audio[i0:i1] = 0
        fi = min(len(audio) - i1, int(0.25 * AUDIO_SR))
        if fi > 0:
            audio[i1:i1 + fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    raw = f'{out_dir}/audio_raw.wav'
    write_wav(raw, audio)
    sfx = f'{out_dir}/sfx.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', SFX_FILTER, '-c:a', 'pcm_s16le', sfx], check=True)
    man = load_voice(n)
    if not man:
        return sfx, sfx, None
    import soundfile as sf
    sr = man['sr']
    buf = np.zeros(int(total * sr), np.float32)
    for l, it in zip(L, man['lines']):
        data, _ = sf.read(it['file'], dtype='float32')
        if l.get('vcut'):
            data = data[:int(l['vcut'] * sr)].copy()
            fo = min(len(data), int(0.006 * sr))
            if fo > 0:
                data[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
        s0 = int((l['start'] + man['lead']) * sr)
        seg_ = data[:max(0, len(buf) - s0)]
        buf[s0:s0 + len(seg_)] += seg_
    vo = f'{out_dir}/narration.wav'
    sf.write(vo, buf, sr, subtype='PCM_16')
    mix = f'{out_dir}/audio.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-i', vo, '-filter_complex', MIX_FILTER,
                    '-map', '[o]', '-c:a', 'pcm_s16le', mix], check=True)
    return mix, sfx, vo


def render_cut(n, L, cuts, ci, post, caps, out_dir):
    c = cuts[ci]
    name, arg, b = parse(c['spec'])
    sc = REG[name](arg, c['sdur'], seed_for(n, c, name))
    e1 = Encoder(f'{out_dir}/cap/{ci:02d}.mp4')
    e2 = Encoder(f'{out_dir}/clean/{ci:02d}.mp4')
    for k in range(c['frames']):
        arr, im = frame_at(n, L, cuts, ci, k, sc, post, caps)
        e2.write(arr)
        e1.write(np.asarray(im))
    e1.close()
    e2.close()
    return sc


def assemble(n, L, cuts, out_dir, wav, sfx, vo):
    for kind in ('cap', 'clean'):
        lst = f'{out_dir}/{kind}.txt'
        with open(lst, 'w') as f:
            for ci in range(len(cuts)):
                f.write(f"file '{out_dir}/{kind}/{ci:02d}.mp4'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', f'{out_dir}/{kind}_video.mp4'], check=True)
    final = f'{BASE}/{safe_name(ui("file", n))}.mp4'
    tmp = final[:-4] + '.part.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out_dir}/cap_video.mp4', '-i', wav, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, final)
    # cut list + zip of clean cuts (no captions) with separate sound tracks, for re-editing in an app
    sec = UI['sec']
    lines = [ui('cut_header', n), '']
    for ci, c in enumerate(cuts):
        txt = plain(L[c['line']]['text']) if c['line'] is not None else UI['endcard_note']
        lines.append(f'{ci + 1:02d}.mp4  {c["start"]:5.1f}{sec}~{c["start"] + c["dur"]:5.1f}{sec}  {txt}')
    lines.append('')
    lines.append(UI['sfx_note'])
    if vo:
        lines.append(UI['voice_note'])
    zdir = ui('zipdir', n)
    zpath = f'{BASE}/{safe_name(ui("zip", n))}.zip'
    with zipfile.ZipFile(zpath + '.part', 'w', zipfile.ZIP_STORED) as z:
        for ci in range(len(cuts)):
            z.write(f'{out_dir}/clean/{ci:02d}.mp4', f'{zdir}/{ci + 1:02d}.mp4')
        z.write(sfx, f'{zdir}/{UI["sfx_file"]}')
        if vo:
            z.write(vo, f'{zdir}/{UI["voice_file"]}')
        z.writestr(f'{zdir}/{UI["list_file"]}', '\n'.join(lines))
    os.replace(zpath + '.part', zpath)
    return final


def require_photos(n):
    # photos are mandatory: stop before rendering if any photo slot has no file (override: ALLOW_SILHOUETTE=1)
    miss = missing_photos(n)
    if miss and not os.environ.get('ALLOW_SILHOUETTE'):
        raise SystemExit(f'{n}: missing photos: {", ".join(miss)}. Add photos/<key>.jpg (png/webp) first, '
                         f'or set ALLOW_SILHOUETTE=1 to render silhouette cards.')


def render(n):
    require_photos(n)
    L, cuts, nf = build(n)
    out_dir = f'{BASE}/ep{n}'
    os.makedirs(out_dir + '/cap', exist_ok=True)
    os.makedirs(out_dir + '/clean', exist_ok=True)
    post = Post(seed=n)
    caps = Captions(ui('label', n))
    events = [(l['start'], 'tick') for l in L]
    blk = [c for c in cuts if c['spec'] == 'blackout']
    end_start = blk[0]['start'] if blk else cuts[-1]['start']
    events.append((end_start - 4.5, 'riser', 4.5))
    if blk:
        events.append((cuts[-1]['start'] + 0.02, 'thump'))
    log = open(f'{out_dir}/progress.log', 'w')
    t0 = time.time()
    for ci, c in enumerate(cuts):
        sc = render_cut(n, L, cuts, ci, post, caps, out_dir)
        for ev in sc.events():
            te = ev[0] - c['toff']
            if -1e-6 <= te < c['dur']:
                events.append((c['start'] + max(0.0, te),) + tuple(ev[1:]))
        if ci > 0 and c['spec'] != 'blackout':
            events.append((c['start'], 'whoosh'))
        log.write(f'cut {ci + 1}/{len(cuts)} done {time.time() - t0:.0f}s\n')
        log.flush()
    mute = [(c['start'], c['start'] + c['dur']) for c in blk]
    wav, sfx, vo = mix_audio(n, L, nf, events, out_dir, mute)
    assemble(n, L, cuts, out_dir, wav, sfx, vo)
    log.write(f'ALL DONE {time.time() - t0:.0f}s\n')
    log.close()


def recut(n, which):
    # re-render only some cuts (e.g. after the user adds photos) and rebuild the mp4 and zip with the existing sound
    require_photos(n)
    L, cuts, nf = build(n)
    out_dir = f'{BASE}/ep{n}'
    if which == 'photo':
        idx = [ci for ci, c in enumerate(cuts) if c['spec'].startswith('photo:')]
    else:
        idx = [int(x) for x in which.split(',')]
    post = Post(seed=n)
    caps = Captions(ui('label', n))
    for ci in idx:
        render_cut(n, L, cuts, ci, post, caps, out_dir)
    vo = f'{out_dir}/narration.wav' if os.path.exists(f'{out_dir}/narration.wav') and load_voice(n) else None
    final = assemble(n, L, cuts, out_dir, f'{out_dir}/audio.wav', f'{out_dir}/sfx.wav', vo)
    print(f'{n}: re-rendered cuts {idx} -> {final}')


if __name__ == '__main__':
    # python3 render.py voice N   -> narration clips (only if the episodes file sets VOICE)
    # python3 render.py test N    -> out/test_N.jpg, one frame per cut
    # python3 render.py full N    -> finished mp4 + cut-file zip
    # python3 render.py recut N photo   (or 3,4)  -> re-render only those cuts, keep the sound
    mode = sys.argv[1]
    n = int(sys.argv[2])
    os.makedirs(BASE, exist_ok=True)
    if mode == 'voice':
        voice(n)
    elif mode == 'test':
        test(n, f'{BASE}/test_{n}.jpg')
    elif mode == 'recut':
        recut(n, sys.argv[3] if len(sys.argv) > 3 else 'photo')
    else:
        render(n)
