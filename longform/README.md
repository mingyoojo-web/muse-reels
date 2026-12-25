# Long films for YouTube (16:9, about 11 minutes)

First film: `ahn/` (Ahn Jung-geun, Spanish, 10:57.8, 13 chapters, 146 shots). Asked for by the user on 2026-12-23: one continuous story per person, not reels glued together. Reels stay on the site and in the nightly task; long films never go on the reels site and are never uploaded by us. The user uploads them.

Everything is free and local: Kokoro narration, canvas scenes filmed frame by frame in headless Chrome, a small C program for the old press-photo look, our own effects, music from the TimGM6mb soundfont.

## Set-up

RUNBOOK step 1 (Kokoro in /home/claude/tts, puppeteer-core in /home/claude/hf, Chrome), then

    pip install --break-system-packages -q scipy opencv-python-headless soundfile tinysoundfont fonttools
    apt-get install -y timgm6mb-soundfont fonts-noto-cjk
    cp -r engine/longform/ahn /home/claude/yt/long && cd /home/claude/yt/long && mkdir -p voz son partes
    gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC press.c -o press.so -lm
    ffmpeg -i grito.flac son/grito.wav

`fotos.js` is not here because it holds photos of people. Make it again from the user's Drive folder "한국사 릴스 사진":
`const FOTOS={ahn:'data:image/jpeg;base64,…',ito:'data:image/png;base64,…',mano:'data:image/jpeg;base64,…'};`
Put Itō's photo in plain grey first: the look keeps red, and a colour photo gets red spots.

## The next film

Copy `ahn/`, then rewrite the files marked with a star. The others are the engine.

1. Facts first: a new block of rows in the person's fact tab of the plan sheet, every one with a link. Nothing goes in the script without a number there. When records differ, word around the difference.
2. `guion.py` * the script. One dict per line: `cap` is what the subtitle shows, `say` is what the voice reads (foreign names spelled the Spanish way), `v` is the voice, `gap` the pause after it, `facts` the numbers. 100 lines and 1,150 words give 11 minutes.
3. `voz.py` makes the clips (cached), `oido.py` prints the lines a speech recogniser misheard (rewrite those), `tiempo.py` writes when every line starts and ends. All pictures, texts, effects and music hang on line names (`c4+2.4`, `C7` = start of chapter 7), so a changed line moves everything with it.
4. `esc0.js` to `esc8.js` * the scenes, `sc('name',(g,u,d,a)=>{…})`: g canvas, u seconds since the shot began, d its length, a its arguments. `planos.js` * the shot list. `python3 montar.py stills 12,40,95` shows any moment with the final look. Look at every scene before filming.
5. `python3 filmar.py 3300` films what is missing, one file per shot, two browsers, about 10 frames a second (35 minutes for the whole film). Run it in the background. A shot is filmed again only when its own text or its arguments change; after a change in `nucleo.js`, `wfig.js` or `press.c` delete the files that show it or raise `VER`.
6. `efectos.py` the effects, `sonidos.py` * where they go, `musica.py` * the score, `mezcla.py` the mix. It prints the lines where the voice stands out least: keep them all above 8 dB. Target −14 LUFS, true peak below −1.
7. `textos.py` * labels; it also writes the subtitles (burnt in and `subtitulos.srt`).
8. `python3 revisar.py 1.5 657 3` contact sheets of the whole film with its texts. Read them all before the final encode. `legible.py` lists the subtitles that stand on the brightest and busiest pictures, `oidomezcla.py` what a speech recogniser hears in the finished mix (81 of 1,567 words differ in the first film, nearly all of them names).
9. `bash final.sh 26.5 "Title.mp4"` two halves at once, then the sound. About 30 minutes, about 350 MB. Send the file, the .srt, three thumbnails (`miniaturas.py`: backgrounds in `esc9.js` *, headline strips from `../thumbs`; the topic big, always, see `../thumbs/README.md`) and a text file with title, description, chapters, sources, tags and a comment to pin.

## What we learned

- Open with 50 seconds that promise the whole story (three things the viewer does not know yet), then go back in time.
- Each chapter ends on a line that makes the next one necessary. The same object comes back changed: the clock, the prisoners in the fog, the hand, the empty tomb.
- A shot lasts 3 to 7 seconds and always moves. Dissolve inside a chapter, dip to black between chapters, hard cut on a shock.
- Real people: only real photos, unaltered, or a figure seen from behind. No drawn faces, no drawn handprint. Violence stays off screen: a hat on the ground, smoke, an empty cell.
- The grain and the dots cost 35 Mbps. The final encode softens them by half and keeps edges sharp; the texts go on after that, so they stay crisp.
- Never start a wait with `pgrep -f name` in the same command line that contains the name: it finds itself.
- Two browsers leave about 3.5 GB of memory. The mix needs about 2 GB; do not run anything else big beside it.
- Dark boxes behind texts look cheap on bright scenes. Use a blurred copy of the letters, under subtitles too.
- Paper strips stay above y 790, subtitles need the room below. Map labels must not sit under a chapter title or a subtitle.
- Abril has no ō. `ttf/AbrilL.ttf` has one added, made of o and the macron.
