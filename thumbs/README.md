# Covers (thumbnails)

The user, 2026-12-25: "썸네일도 만들어서 같이 업데이트할 수 있게 해줘. 항상 각 주제를 눈에 띄게 만들어."
So **every reel (English and Spanish) and every long film gets a cover, and the topic is the biggest thing on it.** Free and local.

One look for the whole series, so the profile grid reads as one: the press-photo picture, two torn paper strips with the topic
(the second strip in the person's colour), a small black label with place and year, and a label "NAME · EP n".

## Commands

```bash
python3 thumb.py hf_kimgu 6      # both languages -> /home/claude/hf/final/thumbs/kimgu_6_en.jpg, _es.jpg, and look.jpg: Read it
python3 thumb.py sheet F1 F2 ... # covers side by side as the profile grid shows them -> sheet.jpg
python3 thumb.py all yu4         # a cover of topics.py again (finished arcs; all, one arc, or one episode)
python3 thumb.py wide mini.json  # YouTube, 1280x720 (see ../longform/ahn/miniaturas.py)
python3 first_frame.py VIDEO COVER   # only for a finished file without its cover: about 80 s
```

Both engines put the cover in as the **first frame** of the final file by themselves (Instagram uses the first frame when nobody
chooses a cover). `newsreel.py ... plan` stops with NO COVER when an episode has none.

## Writing one

In the episode module, next to `post`:

```python
EN = dict(..., thumb=dict(accent='#f5b400', ink='#15100d', who='KIM GU'), episodes={6: dict(..., thumb=dict(
    head=['THE LAST', 'SUNDAY'], place='SEOUL, 1949',
    pic=dict(k='xwall', prints=[dict(src='kimgu.jpg', x=545, y=1380, w=740, r=-.02, keep=0)])))})
ES = dict(..., thumb=dict(who='KIM GU'),  episodes={6: dict(..., thumb=dict(head=['EL ÚLTIMO', 'DOMINGO'], place='SEÚL, 1949'))})
```

1. **Headline**: two lines, 2 to 5 words in all, capitals. It says the topic so that a stranger gets it at a glance. Take the episode
   title; when the title alone hides the topic, say the topic: "Eight Days" became `8 DAYS / IN A CHEST`, "13 Ships" `13 SHIPS / VS. 133`,
   "Market Day" `FLAGS, / NOT GUNS`. Numbers and contrasts work best. Only facts of the script, nothing the episode does not answer.
   The Spanish headline is written in Spanish with the words of the Spanish script.
2. **Picture**: ONE big thing that is the topic. First choice: the user's real photo (`prints`), or a real object. Then a scene of
   `../newsreel/more.js` with one clear subject, or a new drawing in `thumb.js` (`SHOTS.x...`, see `xbomb`, `xrings`, `xgrave`).
   Light behind a dark shape reads best. Not a wide scene with many small things, except a crowd that is itself the topic.
3. **Place and year** in the label, in the language of the cover. `who` is the person (an event arc: the event, `HUNGNAM`).
4. **Colour**: one per arc, not used by the last three. Used so far: 안중근 `#d3261a`, 사도세자 `#0f8a5f`, 단종 `#7a3ccf`, 박열 `#ee6a16`, 이순신 `#0aa0a3`,
   유관순 `#1d56d8`, 김구 `#f5b400` with ink `#15100d`. 흥남철수 `#35a7e0` with ink `#08131c`, 장사상륙작전 `#d3261a`, 손기정 `#0f8a5f`, 윤봉길 `#ee6a16` with ink `#15100d`, 조선총독부 `#f5b400` with ink `#15100d`. Bright colours take the dark ink, dark ones the cream default.
5. **Look at look.jpg.** Full size: no letter cut, no face or main object under a strip or the label, accents right. Small (the row
   below): is the topic readable, and is the picture understood without the caption? If not, change the picture or the words, not the size.

The rules of the videos hold here too: photos only from the user, never altered (only toned); no drawn face for a person of the photo
era (from behind, a shape, an object); killing and torture are not shown; no film posters.

## Keys of `pic`

| Key | Meaning |
|---|---|
| `k`, `a`, `u`, `d` | a newsreel scene: kind, arguments, seconds into it, its length |
| `hf='king:point\|angry@1.3'` | a colour drawing of `../hyperframes/shots.py`, photographed at that second |
| `img='x.jpg'` (`nat=1`: 1920x1080 picture) | a picture file, from `pics/` or `../scripts/photos/` |
| `photo='yu.jpg'` | for the scenes `idcard` and `photo` |
| `prints=[dict(src, x, y, w, r, crop, bri, con, keep)]` | photo prints laid on the scene; x, y the middle, w the width. A pale old photo: `bri=.74, con=.96`. On `k='xwall'` (brick wall) |
| `view=dict(x, y, s, tx, ty)` | the scene point x, y goes to tx, ty at scale s. The main thing belongs at y 900 to 1530 |
| `keep` | what must stay in sight: a height in the scene (top of the hat), or for a print the share of its height. The picture moves down when the headline is tall |
| `lift` | brightness, 1.0 to 1.6 (dark scenes need 1.3 or more) |
| `glow=0` | no colour tint (crowds) |

Instagram cuts the profile grid to 3:4 (y 240 to 1680 of 1920): the layout stays inside it by itself.
Since 2026-12-31 the headline also stays on the reel for its first 3 seconds: it has to work as the first caption too, and two short lines leave more of the picture free than three.

Files: `thumb.js` (drawing), `../newsreel/head.js` (the strips), `film_thumb.js` (browser), `hfstill.py` (stills of the colour drawings), `topics.py` (the finished arcs), `fonts/` (Anton, OFL).
