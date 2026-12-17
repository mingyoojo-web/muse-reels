"""Check that the narration can be understood: a free speech recogniser (Whisper small, run by sherpa-onnx) writes down
what it hears in each line, and we compare that with the script.

Usage: python3 asrcheck.py <episode module> <en|es> <n>      (after hfreel.py has built the episode, so the voice exists)
Prints each line as script / heard / word error rate, and exits with code 1 if a line needs a rewrite.

Setup (once per machine, about 640 MB from GitHub):
  pip install --break-system-packages -q sherpa-onnx num2words
  the model downloads by itself into $ASR_DIR (default /home/claude/asr).
Names are compared loosely (a name heard as one word, e.g. "Anjungun", still counts as heard); what matters is that
ordinary words come through and that each name is heard as a name and not merged into the words around it.
"""
import json, os, re, subprocess, sys, unicodedata
import numpy as np
import soundfile as sf

ASR_DIR = os.environ.get('ASR_DIR', '/home/claude/asr')
MODEL = os.path.join(ASR_DIR, 'sherpa-onnx-whisper-small')
URL = 'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2'
VOICE_DIR = os.environ.get('HF_VOICE', '/home/claude/hf/voice')


def ensure_model():
    if not os.path.exists(os.path.join(MODEL, 'small-encoder.int8.onnx')):
        os.makedirs(ASR_DIR, exist_ok=True)
        tar = os.path.join(ASR_DIR, 'w.tar.bz2')
        subprocess.run(['curl', '-sSL', '--fail', '--max-time', '900', '-o', tar, URL], check=True)
        subprocess.run(['tar', 'xjf', tar, '-C', ASR_DIR], check=True)
        os.remove(tar)


_rec = {}


def recogniser(lang):
    import sherpa_onnx
    if lang not in _rec:
        p = os.path.join(MODEL, 'small-')
        _rec[lang] = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=p + 'encoder.int8.onnx', decoder=p + 'decoder.int8.onnx', tokens=p + 'tokens.txt',
            language=lang, task='transcribe', num_threads=2)
    return _rec[lang]


def hear(audio, sr, lang):
    r = recogniser(lang)
    s = r.create_stream()
    # silence around the line: without it Whisper often drops the last word of a clip that ends abruptly
    pad = np.zeros(int(0.8 * sr), np.float32)
    s.accept_waveform(sr, np.concatenate([pad[:int(0.2 * sr)], np.asarray(audio, dtype=np.float32), pad]))
    r.decode_stream(s)
    return s.result.text.strip()


def words(t, lang):
    from num2words import num2words
    t = re.sub(r'\d+', lambda m: ' ' + num2words(int(m.group()), lang=lang) + ' ', t)
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.findall(r"[a-z0-9']+", t)


def errors(ref, hyp):
    d = list(range(len(hyp) + 1))
    for i in range(1, len(ref) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(hyp) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (ref[i - 1] != hyp[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(hyp)]


def namelike(w, names):
    """A heard word that is a name, a misspelt name or names run together (it may also swallow a neighbour:
    the neighbour then shows up as missing, so that error is still counted)."""
    for n in names:
        if w == n or (len(n) >= 3 and n in w) or (len(n) >= 2 and w.startswith(n) and len(w) > len(n) + 2):
            return True
        if len(n) >= 3 and errors(list(w), list(n)) <= max(1, len(n) // 3):
            return True
    return False


def main():
    mod, lang, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import importlib
    cfg = getattr(importlib.import_module(mod), lang.upper())
    # words that are names (capitalised in the captions) are compared loosely
    names = set()
    for ln in cfg['episodes'][n]['lines']:
        for w in re.findall(r"\b[A-ZÁÉÍÓÚÑ][\w'’-]+", ln[0] + ' ' + (ln[4] if len(ln) > 4 else '')):
            names.update(words(w, lang))
    names -= set(words('El La Los Las Un Una Y Pero Entonces Recuerda Según The A And But Then Last Next Sin Ese Esa Esos En Al De Del Corea Korea', lang))
    ensure_model()
    man = json.load(open(os.path.join(VOICE_DIR, f'{mod}_{lang}_{n}', 'voice.json')))
    bad = 0
    tot_e = tot_n = 0
    for k, item in enumerate(man['lines']):
        a, sr = sf.read(item['file'])
        if a.ndim > 1:
            a = a.mean(1)
        heard = hear(a, sr, lang)
        ref = [w for w in words(item['text'], lang) if w not in names]
        hyp = [w for w in words(heard, lang) if w in ref or not namelike(w, names)]
        e = errors(ref, hyp)
        rate = e / max(1, len(ref))
        tot_e += e; tot_n += len(ref)
        flag = rate > 0.12
        bad += flag
        print(f'{k:02d} {"CHECK" if flag else "ok   "} {rate:.2f}  script: {item["text"]}\n                 heard:  {heard}')
    print(f'overall word error (names excluded): {tot_e / max(1, tot_n):.3f}; lines to check: {bad}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
