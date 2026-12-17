# narrate.py - free English narration, one clip per script line.
# Voice model: Kokoro-82M (Apache-2.0) through the kokoro-onnx package.
# pip install --break-system-packages kokoro-onnx soundfile
# The two model files (about 120 MB) download from the kokoro-onnx GitHub release on first use.
import os
import json
import subprocess
from core import plain

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.environ.get('KOKORO_DIR', os.path.join(HERE, 'models'))
FILES = {
    'kokoro-v1.0.int8.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx',
    'voices-v1.0.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
}
LEAD, TAIL, MIN_LINE = 0.12, 0.32, 2.2   # seconds before / after each spoken line, shortest line


def ensure_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    for name, url in FILES.items():
        p = os.path.join(MODEL_DIR, name)
        if not os.path.exists(p):
            subprocess.run(['curl', '-sSL', '--fail', '--max-time', '600', '-o', p + '.part', url], check=True)
            os.replace(p + '.part', p)
    return os.path.join(MODEL_DIR, 'kokoro-v1.0.int8.onnx'), os.path.join(MODEL_DIR, 'voices-v1.0.bin')


def spoken(line):
    # 5th item of a script line = what the narrator says, when it differs from the caption
    # (years written as words, phonetic spellings of Korean names)
    return line[4] if len(line) > 4 and line[4] else plain(line[0])


def line_len(voice_dur):
    return max(MIN_LINE, LEAD + voice_dur + TAIL)


SPLIT = __import__('re').compile(r'(?<=[.!?…:;])\s+')
SPLIT_SENT = __import__('re').compile(r'(?<=[.!?…])\s+')   # sentence ends only (pause['split'] == 'sentence')


def trim(c, sr, thr=0.012):
    # cut the silence the model leaves before and after a sentence (keeps 20 ms / 50 ms of air)
    import numpy as np
    a = np.abs(c)
    if not len(a) or a.max() <= 0:
        return c
    idx = np.nonzero(a > thr * a.max())[0]
    return c[max(0, idx[0] - int(0.02 * sr)): min(len(c), idx[-1] + int(0.05 * sr))]


def synth(k, text, voice, speed, lang, pause):
    # pause = {'.': s, '?': s, ...}: say each sentence on its own and put a real pause after it,
    # so punctuation is heard (Spanish especially). Without pause: one clip per line, as before.
    import numpy as np
    if not pause:
        return k.create(text, voice=voice, speed=speed, lang=lang)
    sp = SPLIT_SENT if pause.get('split') == 'sentence' else SPLIT
    parts = [x.strip() for x in sp.split(text.strip()) if x.strip()]
    # merge very short sentences into the next one (or the previous, at the end): said on their own they come out
    # garbled ("Un día." heard as "Zundia"); checked with a speech recogniser, 2026-12-16
    minw = int(pause.get('min_words', 0) or 0)
    if minw:
        merged = []
        for p in parts:
            if merged and len(merged[-1].split()) < minw:
                merged[-1] = merged[-1] + ' ' + p
            else:
                merged.append(p)
        if len(merged) > 1 and len(merged[-1].split()) < minw:
            last = merged.pop()
            merged[-1] = merged[-1] + ' ' + last
        parts = merged
    out, sr = [], 24000
    for i, part in enumerate(parts):
        a, sr = k.create(part, voice=voice, speed=speed, lang=lang)
        out.append(trim(a, sr))
        if i < len(parts) - 1:
            gap = pause.get(part[-1], pause.get('.', 0.35))
            gap = gap if isinstance(gap, (int, float)) else 0.35
            out.append(np.zeros(int(gap * sr), dtype=out[-1].dtype))
    return np.concatenate(out), sr


def narrate(n, episodes, cfg, out_dir, log=print):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    model, voices = ensure_models()
    k = Kokoro(model, voices)
    texts = [spoken(l) for l in episodes[n]['lines']]
    voice = cfg.get('voice', 'af_heart')
    lang = cfg.get('lang', 'en-us')
    speed = float(cfg.get('speed', 1.1))
    max_s = float(cfg.get('max_seconds', 57.0))
    pause = cfg.get('pause')
    for attempt in range(3):
        clips, sr = [], 24000
        for t in texts:
            s, sr = synth(k, t, voice, speed, lang, pause)
            clips.append(s)
        total = sum(line_len(len(c) / sr) for c in clips)
        log(f'{n}: speed {speed:.3f} -> {total:.1f}s of lines')
        if total <= max_s or speed >= 1.3:
            break
        speed = min(1.3, round(speed * total / max_s + 0.02, 3))
    vdir = os.path.join(out_dir, 'voice')
    os.makedirs(vdir, exist_ok=True)
    items = []
    for i, c in enumerate(clips):
        p = os.path.join(vdir, f'{i:02d}.wav')
        sf.write(p, c, sr, subtype='PCM_16')
        items.append(dict(file=p, dur=len(c) / sr, text=texts[i]))
    man = dict(voice=voice, speed=speed, sr=sr, lead=LEAD, tail=TAIL, min_line=MIN_LINE, total=total, lines=items)
    with open(os.path.join(out_dir, 'voice.json'), 'w') as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    return man
