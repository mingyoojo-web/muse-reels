# HyperFrames reels (the look since Prince Sado EP 3)

Episodes with `engine="newsreel"` (the 유관순 arc) are not built here: see `../newsreel/README.md`.

Free and local: the open-source HyperFrames CLI (`npm install hyperframes@0.10.46 gsap@3.15.0` in `/home/claude/hf`) renders
HTML + GSAP with headless Chrome and FFmpeg. Narration is our Kokoro voice (`../scripts/narrate.py`), not HyperFrames TTS.

## Files

- `hfreel.py`: the engine. `python3 hfreel.py <episode module> <en|es> <n>` narrates (cached) and writes the project to
  `/home/claude/hf/build/<module>_<lang>_<n>/`; `--render` also lints, renders and writes the final file to `/home/claude/hf/final/`.
  From Python: `hfreel.Episode('hf_sado', 'en', 4).render()` renders an already built project (about 6-7 min each here).
- `asrcheck.py`: checks the narration with a free speech recognizer (Whisper small via sherpa-onnx, from GitHub): `python3 asrcheck.py <module> <lang> <n>` prints what it heard per line and marks lines to rewrite with CHECK.
- `shots.py`: the shot library (tags below). `hfcore.py`: shared look (registry light leak and flash, paper grain, tags).
- `joseon.py`: Joseon figures and backgrounds. `modern.py`: 1909-1910 figures (faceless: real people of that era have photos).
- `hf_ahn.py`, `hf_sado.py`, `hf_danjong.py`: episode modules (EN and ES dicts). New arcs get `hf_<slug>.py` in the same shape.
- `scaffold/`, `paper.jpg`, `svgparts.py`: project files, paper texture, the rice chest and roof drawings.
- Older trials: `build.py`/`ep_sado2.py` (EP 2 first version), `build3.py`/`ep_sado3.py` (EP 3).

## What the engine does on its own

- Splits every line into 2-4 shots (cuts snap to the narration's pauses) and adds close-up inserts of the line's subject.
- A different camera move per shot (push, punch-in, pull, pans, tilt), whip with motion blur between lines, shakes on hits.
- Hook text on line 1, karaoke captions (spoken word in a yellow pill, [highlighted] words in red), series label, end card,
  sound effects plus narration at -14 LUFS, H.264/AAC 1080x1920 at about 13-17 MB.
- Name tags, stamps and place labels stay outside the camera so they never leave the safe zone; close-ups drop the tags.

## Episode module

```python
EN = dict(series="True Story: Korea", site_series="True Story Korea", arc="Prince Sado", label="TRUE STORY: KOREA · EP {n}",
          voice=EN_VOICE, words=dict(next="NEXT EPISODE", recap="LAST TIME", watch="WATCH IT", day="DAY", memoir="..."),
          cast=dict(king=("KING YEONGJO", "HIS FATHER")),
          episodes={4: dict(title="...", next=("EP 5", "..."), slots=[1, 2, 3, 3, 4, 5, 5, 6, 7, 8], lines=[...], cut=False,
                           heartbeat=(i, j), hold={line: seconds})})
line = (caption with [highlight], [fact ids], [shot tags], hook?, narration if different)
```
`slots` (from 2026-12-19, required for new episodes): the 8-slot script of `../SCRIPT_PROMPT.md`, one number per line, in order, all
eight used (1 hook, 2 question, 3 background or recap, 4 turn, 5 events, 6 second turn, 7 answer, 8 next-episode tease).
`script8.py` checks it (also run by `hfreel.py` before narration) and prints the labelled and final script.
`cut=True` on EP 1 of an arc: the last line stops mid-sentence and cuts to black. `site_arc` on an episode overrides the arc name
used for the site and the file name. ES: `ES = dict(...)` with the same keys in Spanish.

## Shot tags

One tag = one shot. Arguments are split by `|`. `NAME~ROLE` makes a name tag (`NAME~` for no role); `@key` uses `cast`.
Modifiers: `!flash`, `!leak`, `!shake` (at the [highlighted] word if it falls in the shot), `!recap` (sepia + LAST TIME / RECUERDA
stamp + light leak; put it on the first shot of the recap line), `!sepia`, `!close`.

| Tag | Arguments | Shows |
|---|---|---|
| `king` | pose (stand, shout, point, baby) \| mood (calm, angry, sad) \| tag | king before the sun-moon-five-peaks screen |
| `prince` | age (child, teen, adult) \| pose (stand, kneel, hol, bow) \| mood \| tag | crown prince under a spotlight |
| `throne` | order, point, shout \| tag king \| tag prince | king pointing, prince kneeling |
| `officials` | pose (bow, stand, point) \| center (king, child, prince, teen) \| tag | court officials in a row |
| `hold` | tag | tutors holding the kneeling prince back |
| `bleed` | | official beating his head on the ground, blood drops |
| `boy` | tag | small boy kneeling, begging |
| `drag` | | guards dragging the boy away |
| `chest` | in, open, enter, lock, nails, heat, dark, closed | the rice chest |
| `days` | numbers like `1,2,5,8` | day counter over the chest (follows the narration's pauses) |
| `dead` | text | dark chest with a red stamp |
| `hanja` | characters \| meaning 1 \| meaning 2 | big Hanja with meanings (font subset is made automatically) |
| `funeral` | | white-clad procession with banners |
| `screen` | tag (right figure, a court lady) \| tag (king) | a woman bowing to the king |
| `palace` | day, dawn, night, hot \| place label \| `lanterns` | palace hall outside |
| `door` | lit, storm | paper door (storm: a child trembling behind it, lightning) |
| `storm` | | rain, lightning bolt, flash |
| `memoir` | title (default `words.memoir`) | lady with a memoir |
| `book` | Hanja title \| title | a classic book |
| `seal` | | royal seal stamping a document |
| `crowd` | | crowd with lanterns at night |
| `kill` | | silhouette with a sword, blood splash, a figure falling |
| `photo` | photo key \| NAME \| ROLE | the user's photo `<key>.jpg` in a frame with a name card |
| `cast` | key \| tag \| key \| tag | two people side by side (photo keys, or king, prince, lady, boy) |
| `year` | big text \| small text | year or number slam |
| `stamp` | text | red stamp on paper |
| `route` | place A \| place B \| `north` or `south` | line drawn between two places (north/south: A to B in that direction, above the captions) |
| `movie` | TITLE \| sub \| also | film card (text only, never posters). Not used since 2026-12-19: films go in the post caption only |
| `court` | stand, speak, sentence \| tag | 1910 Japanese courtroom, three judges, the accused from behind |
| `prison` | write, empty \| tag | cell with bars, the prisoner writing with a brush |
| `visitors` | tag | guards bringing paper and brushes through the bars |
| `handprint` | `ring` | Ahn Jung-geun's real palm print (大韓國人), the photo the user gave: photo key `ahn_hand` (Drive folder `한국사 릴스 사진`). `ring` circles the short ring finger. Use it for every line about Ahn's finger or handprint; never draw the palm |
| `doc` | title \| list (15 numbered rows), list10 (10 rows) or Hanja title for a manuscript | typed document or manuscript |
| `robe` | sew, give \| tag | mother sewing white clothes / the folded clothes on a tray |
| `gallows` | | rope and trapdoor (no body shown) |
| `banquet` | | officials in suits raising glasses |
| `dig` | | shovel at night, an empty pit |
| `who` | key \| pose \| mood \| tag \| backdrop | one person from `CH` in shots.py (boyking, jeongjo, uncle, minister, servant, maid, nain, eunuch); backdrops: throne, room, gate, hall, dark, warm |
| `duo` | key1 \| key2 \| tag1 \| tag2 \| backdrop \| `letter` | two people facing each other; `letter`: key1 hands key2 a letter |
| `split` | | Prince Sado cut in two, calm and angry |
| `burn` | | a pile of silk robes on fire |
| `tomb` | label \| `lone` | royal grave mound, King Jeongjo kneeling (`lone`: nobody) |
| `fortress` | label | Suwon Hwaseong wall and gate |
| `march` | label | royal procession with banners and a palanquin |
| `bed` | `lady` or `king` | a deathbed (lady: with a newborn; king: with a boy mourning) |
| `jail` | key \| tag | a Joseon person (from `CH`) kneeling behind wooden bars |
| `strait` | flow, face, turn \| label | Myeongnyang from above: the current alone; exactly 13 ships against exactly 133; the current turns and the big fleet breaks up |
| `sea` | night, fire, chase, calm, loss \| label | ships at sea; fire: the Japanese ships burn, loss: the Korean ships burn |
| `mace` | | a servant raises an iron mace behind the reading minister |

Missing a picture for a new story? Add a function to `shots.py` with `@tag('name')` that returns `R(html, css, js, focus=[...])`;
keep text inside x 120-888 and y 288-1248, captions use y 1050-1240, and use `c.uid` in every id.
