# HyperFrames trial: Prince Sado EP 2 (EN, ES)

Made on 2026-12-16 with the open-source HyperFrames CLI (`npm install hyperframes@0.10.46 gsap@3.15.0`), rendered locally (headless Chrome + FFmpeg), free.

- `ep_sado2.py`: the EP 2 lines in English and Spanish, with fact ids from the sheet tab `사도세자 사실표`.
- `voice.py en|es`: narration with the series voices (Kokoro, same settings as the daily engine; needs `../scripts/narrate.py`, `core.py`, `audio.py`).
- `build.py en|es`: writes a HyperFrames project (index.html + one sub-composition per scene, captions, label, sound mix at -14 LUFS).
  It expects gsap.min.js and `hanja-sado.otf` (a two-character subset of Noto Serif CJK) next to the project assets.
- Render: `npx hyperframes lint`, `npx hyperframes check --json`, `npx hyperframes render --quality delivery -o out.mp4`, then loudnorm the audio with `-c:v copy`.

The daily run still uses `scripts/render.py`. This folder is a reference if production moves to HyperFrames.

## EP 3 (2026-12-16): quality options 1-4

- `ep_sado3.py`, `voice3.py en|es` (same Kokoro voices; writes `out3_<lang>/`), `build3.py en|es` (writes `/home/claude/hf/proj3_<lang>/`).
- Faster cuts: every line is split into 2-4 shots (cut times snap to the narration's pauses), each shot with its own camera move (push, punch-in, pull, pan, tilt), a whip with motion blur between lines, and shakes on impacts.
- Registry effects: `organic-light-leak-overlay` and `editorial-flash-overlay` from the HyperFrames registry (`npx hyperframes add <name>`), re-timed so one scene can hold several; a paper-grain texture (`paper.jpg`) and a vignette on every scene; karaoke captions (the spoken word gets a yellow pill, highlighted words a red one).
- Era art set: `joseon.py` draws Joseon figures in colour (king in red with ikseongwan, crown prince in blue, officials in red/blue/green with samo, lady, commoner with gat; poses stand, bow, kneel, point, shout), the sun-moon-five-peaks screen, a palace hall, a lantern crowd and a paper door. `svgparts.py` keeps the EP 2 chest and roof.
- Fonts: `hanja-ep3.otf` is a subset of Noto Serif CJK KR with 思悼孝經.
- Render takes about 5-6 minutes per video here; then one encode with `-crf 21 -maxrate 4M` and loudnorm gives 15-17 MB files.
- `tools/publish_site.py` now copies files that are already H.264/AAC 1080x1920 and at most 20 MB instead of re-encoding them.
