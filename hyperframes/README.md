# HyperFrames trial: Prince Sado EP 2 (EN, ES)

Made on 2026-12-16 with the open-source HyperFrames CLI (`npm install hyperframes@0.10.46 gsap@3.15.0`), rendered locally (headless Chrome + FFmpeg), free.

- `ep_sado2.py`: the EP 2 lines in English and Spanish, with fact ids from the sheet tab `사도세자 사실표`.
- `voice.py en|es`: narration with the series voices (Kokoro, same settings as the daily engine; needs `../scripts/narrate.py`, `core.py`, `audio.py`).
- `build.py en|es`: writes a HyperFrames project (index.html + one sub-composition per scene, captions, label, sound mix at -14 LUFS).
  It expects gsap.min.js and `hanja-sado.otf` (a two-character subset of Noto Serif CJK) next to the project assets.
- Render: `npx hyperframes lint`, `npx hyperframes check --json`, `npx hyperframes render --quality delivery -o out.mp4`, then loudnorm the audio with `-c:v copy`.

The daily run still uses `scripts/render.py`. This folder is a reference if production moves to HyperFrames.
