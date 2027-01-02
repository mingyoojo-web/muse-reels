# Newsreel engine (approved by the user on 2026-12-21)

Old press-photo look: warm black and white, dot screen, grain, scratches, only red stays in colour (flag, captions, map).
Big Korean crowds shout 대한독립만세. Free and local: canvas + WebGL in headless Chrome, Kokoro narration, our own sound files.

**Use it for** every episode whose module says `engine="newsreel"` (the whole 유관순 arc, `../hyperframes/hf_yu.py`) and for new arcs
from the age of photography (about 1895 to 1950). New arcs are modern history (the user, 2026-12-21), so this is the engine for all of them. The 이순신 arc stays with HyperFrames
(`../hyperframes/hfreel.py`), and so would any Joseon arc the user asks for.

## Commands (run them in this folder, in the foreground)

```bash
python3 newsreel.py hf_yu en 1 plan      # script check, narration, timing, sound: 1-2 min. Prints every shot with its length
python3 newsreel.py hf_yu en 1 stills    # one still per shot; Read every sheet_*.jpg it names
python3 newsreel.py hf_yu en 1 film      # stops by itself after about 9 min; run the SAME command again until it prints "final:"
```
A 76 s episode takes about 8 min to film and 2 to 3 more for the last step (two-pass encode, just under 20 MB, so the site copies it as it is). Finished parts are kept, and after a change only the parts that look different are filmed again.
Run one language at a time. The final file goes to `/home/claude/hf/final/`, like the other engine's.
Needs: the set-up of RUNBOOK step 1 (puppeteer-core comes with hyperframes in /home/claude/hf), scipy, and the photo at `../scripts/photos/<key>.jpg`.
The narration check is the same: `python3 ../hyperframes/asrcheck.py hf_yu en 1` (run it inside ../hyperframes). Numbers heard as digits are fine.

## Episode module

The same format as the HyperFrames modules (EN and ES dicts, `slots`, lines with fact ids, script8 check). Extra keys:
- `engine="newsreel"` in EN and ES. `opening=True` on EP 1 of the 유관순 arc only: ten seconds without narration (wind and murmur,
  one man calls 대한독립!, the crowd answers 만세!!!, the full shout, a harder shout with voices close to tears), then the photo.
- `music=[(line, piece), ...]`: from that line on, `story`, `tension`, `rise`, or `None` for silence.
- `hold={line: seconds}`: extra time after a line, for example to let a shout be heard.
- `post=dict(caption=..., hashtags=..., next=...)`: the post text for the site and the sheet.
- `thumb=dict(head=[...], place=..., pic=...)`: the cover (`../thumbs/README.md`). `plan` stops without it; `film` makes it the first frame of the final file.

## The first three seconds (since 2026-12-31)

`plan` does this by itself for every episode: the headline of the cover (`thumb`: `head`, `place`) stays on the picture from the first frame until a cut near 2.8 s, a little smaller and
higher than on the cover (y 236 to about 700); each shot that starts in the first 3 s lands with a push in and a low hit, 190 px lower than usual so that it stays in sight under the headline;
a shot longer than 1.45 s is cut in two, the second half nearer (the plan says so: one more tag is better); `#LABEL` waits until the headline is gone. `old_hook=True` in the episode turns
all of this off, only to remake an episode from before that day. The strips are drawn by `head.js`, which the covers use too.

## Shot tags: `kind:arg|arg!modifier#LABEL`

`#LABEL` is the small black label at the top (place, date). Keep shots between 1 and 4 seconds; the plan prints the ones that are too long.

| Tag | Shows |
|---|---|
| `photo:yu`, `photo:yu\|close` | the real photo on a prison wall, wide or close. Never altered, only toned |
| `door:BIG\|SMALL` | an iron door slams over the shot before it, then two lines of text |
| `flag` | the flag against a storm sky |
| `crowd:near`, `crowd:wide` | the crowd, arms rising together |
| `crowd:girl` | Yu from behind on a platform, then the camera pulls back to exactly 3,000 people |
| `march` | marching feet |
| `map:rule`, `map:spread`, `map:route\|SEOUL\|HOME` | Korea going dark; red dots spreading (illustrative, not a count); Seoul to Cheonan |
| `gate:open`, `gate:shut\|CLOSED` | a school behind an iron gate |
| `road` | Yu walking home, from behind |
| `paper` | the declaration slipping into a jacket |
| `rifles:aim`, `rifles:fire` | rifles in silhouette; flashes and smoke |
| `fallen` | a flag on the ground |
| `shoes` | two pairs of straw shoes left on a step (two people who will not come back) |
| `cell:girl`, `cell:close` | Yu in a cell under a barred window |
| `cells` | the prison corridor, light and hands in the door windows |
| `street` | outside the prison wall: people gather, a streetcar stops |
| `stairs` | steps down to an underground cell, the door above closing |
| `card:BIG\|small` | a date or number on torn paper |
| `seven:all`, `seven:close`, `seven:six`, `seven:empty`, `seven:dark` | seven women of Cell 8 sitting, from behind; one place empty; nobody; the light going out |
| `plate:8` | a cell door with its number, shapes in the small window |
| `note` | a hand writing lines on paper (strokes, no readable words) |
| `wall` | five schoolgirls going over the back wall one by one |
| `train`, `train:in` | a steam train; two girls from behind at the carriage window |
| `flags` | hand-made flags laid out on a floor at night |
| `house` | people meeting behind a paper window at night |
| `reader` | an elder from behind reading a paper to the market |
| `post` | the crowd from behind in front of the military police post |
| `led` | Yu between two military policemen, from behind |
| `court`, `court:judges` | three judges as shapes, Yu from behind |
| `grave` | a graveyard; the mound in the middle fades away |
| `idcard`, `idcard:close` | a prison card with the user's photo on it |
| `papers:KOREA` | a newspaper page slides in; only the big word can be read |
| `desk` | the school principal, from behind, at an official's counter |
| `funeral`, `grave:all`, `medal` | a funeral from behind; every mound fades; a plain invented medal |
| `inn`, `inn:near`, `inn:dark` | a ferry inn by the river (1896); `dark`: the light goes out (use it for a killing) |
| `traveler`, `traveler:sword` | a man in a white coat from behind; the camera goes down to the scabbard under the hem |
| `notice`, `notice:name` | Kim Chang-su's notice in Hangul; the name underlined in red (font `kr2-900.woff2`, only these letters and 가나다) |
| `palace`, `palace:near`, `palace:day` | the palace at night with armed men and lanterns; nearer; by day (for the king) |
| `release` | men walk out of a dark corridor into the light |
| `seal`, `seal:no` | the king's seal over the order; put aside, the red square stays empty |
| `jail`, `jail:close`, `jail:father` | a man of the 1890s in a cell, from behind; an old man |
| `lesson`, `meal`, `clothes`, `clothes:open`, `dig`, `dig:out`, `over` | teaching prisoners; food under the bars; the spike in the clothes; lifting the floor; over the wall |
| `harbor` | prisoners tied at the waist carry earth up planks |
| `led:plain`, `led:suit`, `road:suit`, `court:man`, `jail:plain`, `jail:close\|plain` | the same scenes with a man without a topknot (after about 1900) or in a western suit |
| `interro` | questioning: a lamp over an empty chair, two officers (use it for torture; nothing is shown) |
| `hanja:swap`, `hanja:pen`, `records` | 金龜 becomes 金九; 白凡 (font `kr3-900.woff2`, only 金龜九白凡); a line ruled out of a register |
| `breakfast`, `watches`, `watches:swap`, `watches:one` | two men at a table by a window; a new and an old pocket watch, trading places, the new one alone |
| `park`, `park:blast`, `park:after` | an army ceremony from behind the crowd; flash; smoke |
| `car`, `car:day`, `boat`, `plane`, `phone` | 1930s car at night or by day; a covered boat on a canal; a transport plane; a ringing telephone |
| `meeting`, `meeting:shot`, `meeting:door`, `meeting:empty` | a meeting room; the door opens, flash, dark; a shape in the door; empty chairs |
| `hospital`, `hospital:near`, `hospital:lit`, `telegram`, `clock`, `chest` | a stretcher by the entrance; nearer; a doctor comes; a telegram; four hours pass (1 to 5); an x-ray with a bullet by the heart |
| `soldiers`, `villa`, `villa:night`, `villa:officer` | soldiers in rows from behind; a two-storey house by day, watched at night, an officer walking up to it (Seoul 1949) |
| `beach`, `beach:near` | December 1950: a crowd with bundles from behind on a snowy beach, cargo ships off the shore |
| `cargo`, `cargo:sail`, `cargo:crowd`, `cargo:night` | the cargo ship at anchor; moving out; with people packed on deck; at night |
| `pallet`, `hold:empty`, `hold:fill`, `hold` | people lowered on a wooden pallet; looking down into the hold: empty, filling, full |
| `drums`, `drums:fire`, `drums:near`, `drums:out` | the dark lower hold with fuel drums; a small fire on a drum; closer; put out |
| `mine`, `deck`, `bridge`, `bridge:sea`, `port` | a sea mine under the ship; packed open deck; the captain from behind, with the crowd or only the sea outside; Busan harbour full of people at night |
| `route:half\|HUNGNAM\|BUSAN`, `route:full\|HUNGNAM\|BUSAN` | the sea route on the map |
| `hop:BUSAN\|GEOJE`, `isle`, `isle:people` | the short way to Geoje on the map; the island with no dock, the ship offshore; the beach full of people |
| `sides`, `sides:near` | a landing ship tied to the cargo ship in a swell, people lowered between them; the gap of water |
| `babies`, `babies:near` | five babies in blankets under a lamp (bundles, no faces) |
| `plea`, `plea:near`, `plea:three` | a civilian in front of a general, both from behind, a wall map; closer; a colonel stands with him |
| `trek`, `depot`, `depot:near` | refugees walking along a railway in snow; a station at night with a huge crowd |
| `blast`, `blast:after` | a harbour blown up, seen from the sea; smoke and an empty quay |
| `abbey`, `abbey:night`, `monk:door`, `monk:dish`, `monk:bell`, `monk:pray` | an abbey on a hill; a monk from behind: in a doorway, washing dishes, ringing the bell, kneeling |
| `choir`, `choir:empty`, `monks` | a chapel with few monks left; empty with a candle; Korean monks with suitcases walking up |
| `raid`, `raid:near` | a landing ship in a storm; young fighters from behind, a dark shore ahead (Jangsari, September 1950) |
| `nails`, `nails:pile`, `nails:gone` | an envelope with a lock of hair and nail clippings; a floor full of envelopes; an empty crate (Jangsari) |
| `klass` | an empty classroom, a school cap on a desk |
| `boys`, `boys:captain` | teenage fighters on a deck from behind; their captain watching them, from behind |
| `stuck`, `stuck:near`, `stuck:night` | a landing ship aground in the surf under fire; seen between pines from the beach; at night |
| `rope`, `rope:empty`, `rope:pine` | boys going hand over hand through the waves; a cap floating by the rope; the rope tied to a pine |
| `carry` | a boy with his wounded friend on his back, wading to the ship |
| `hill`, `hill:top`, `bank`, `bank:night` | climbing a hill; on top of it; fighters lying low behind a bank, by day and at night |
| `mounds`, `mounds:near` | graves with caps on them, two boys standing by; one grave close |
| `ration`, `ration:empty` | a small sack of flour and hardtack; the same sack empty |
| `tanks`, `guns`, `heli`, `span` | tanks on a coast road; a warship firing; a small helicopter flying to a warship; a bridge blown up |
| `left` | the last boys at the water's edge, arms up, the rescue ship leaving |
| `front:war\|BUSAN`, `front:decoy\|JANGSARI\|INCHEON` | Korea in September 1950: only the corner around Busan left; a small arrow and a big one on opposite coasts |
| `split`, `split:PYONGYANG\|SEOUL` | Korea with the 1948 line across the middle |
| `pane` | a window with two bullet marks (Kim Gu's room, 1949) |
| `anchor` | a knife cuts the anchor rope over the stern (it goes at 60% of the shot) |
| `pows` | prisoners without caps or rifles walking away on a road, two guards, from behind |
| `wreck` | a lost landing ship on the sea floor |
| `print:KEY`, `print:KEY\|x,y,zoom` | one of the user's photos (`scripts/photos/KEY.jpg`) as a print on a desk, whole or nearer at a point (shares of its width and height). Several keys in one episode are fine. With an entry in `scripts/photo_credits.json` its source stands under the captions. `print:KEY!or=wreckage`: the drawn shot while the photo is not there |
| `stadium`, `stadium:run`, `stadium:tunnel` | the 1936 stadium (no signs, no flags); the winner from behind on the last straight; seen from the dark gate |
| `race`, `race:lead`, `race:boy` | many runners from behind; one ahead between spectators; a poor boy running along a frozen river |
| `podium`, `podium:near` | the medal ceremony from behind, heads bowed |
| `pole` | the flag of Japan going up (red) |
| `oak`, `oak:cover` | the winner's chest without a face: the flag of Japan and the small oak tree held low; `cover`: he lifts the tree until it hides the flag (for Sohn EP 2) |
| `rubber` | rubber shoes tied on with rope |
| `erase:flag`, `erase`, `erase:done` | a press photo of the winner's chest (drawn, no face): with the flag of Japan, a brush painting it out, a pale patch |
| `newsroom`, `newsroom:empty` | two men from behind at a lit newspaper desk with the photo; the same desk with nobody |
| `rollers`, `rollers:stop` | a newspaper press running; standing still in the dark |
| `airfield`, `airfield:walk` | a small airliner behind a line of police from behind; a man in a light suit between two of them |
| `tail` | a man on an evening street, two detectives in hats behind him |
| `hung`, `lanes` | running shoes on a nail; an empty running track |
| `speech`, `speech:near` | a wartime hall: students in caps from behind, a small figure on the lit stage |
| `reporters` | the winner from behind in front of reporters, flashes |
| `postcard`, `postcard:name` | a card with 슬푸다 (sad); with 손긔졍 KOREAN (font `kr4-900.woff2`, only these letters) |
| `prize` | something under a cloth in a glass case |
| `helmet`, `helmet:near`, `helmet:case`, `helmet:copy`, `helmet:photo` | the ancient Greek helmet on a stand; closer; in a museum with a visitor from behind; the old one and a bright copy; an old picture of it |
| `twins`, `twins:near` | two small children in blankets on a floor at night (no faces) |
| `notebook`, `notebook:open` | a notebook that opens; already open (strokes, no readable words) |
| `vendor` | a vegetable seller from behind with two baskets on a pole, soldiers far down the street (Shanghai 1932) |
| `cup` | one grave, a small cup being filled |
| `flask`, `flask:box`, `flask:lift` | a water flask and a tied lunch box on a table; the box; a hand lifts the flask over the crowd (`park` behind) |
| `park:set` | the stage in the park before the ceremony, one man looking at it from behind |
| `warship`, `signer`, `signer:cane`, `signer:table` | the deck of a battleship with sailors and a table (1945); a man in a top hat with a cane from behind; his legs; at the table |
| `markers`, `markers:pull` | a village graveyard with wooden name markers; a man from behind with the markers in his arms, the graves have none |
| `markers:pull\|low` | the same man smaller: for the first three seconds, his head stays in sight under the headline |
| `bowl`, `letter` | two hands hold out a white bowl of water; two hands hold a letter (strokes only) |
| `vow`, `vow:book` | 丈夫出家生不還 in brush letters (font `kr6-900.woff2`, only these letters and 농민독본자유); the folded sheet goes into a book |
| `nightclass`, `primer`, `primer:open` | a night class with a teacher from behind; the schoolbook 농민독본; a page with 자유 (freedom) |
| `parting`, `parting:gone` | a man on a road from behind watches his mother walk away; the road is empty |
| `laundry` | white sheets on lines, a man with a basket from behind (Qingdao) |
| `path`, `path:empty`, `path:feet`, `path:search`, `path:dig`, `path:found` | a narrow path between an office and a rubbish dump with walkers; empty; feet passing; men with a lantern and shovels between graves; on the path; a suit, a hat and shoes on a cloth |
| `caller` | a man in a lit doorway at night, only a shape |
| `titlecard`, `titlecard:close` | somebody from behind in front of a screen with 100일의 거짓말 in our own letters (font `kr5-900.woff2`); only the screen. For The Fallen Dome EP 1 only |
| `capitol`, `capitol:dome`, `capitol:night` | the Government-General building in Seoul (1926 to 1995) by day with people; near its dome; at night with lit windows |
| `capitol:block` | it rises, with scaffolds, in front of the king's throne hall until nothing of the hall can be seen (give it 3 s or more) |
| `capitol:flagdown` | the flag of Japan comes down in front of it (1945) |
| `crane`, `crane:near` | August 15, 1995: a crane lifts the spire off the dome, the crowd from behind; near |
| `wreckage` | the building half gone, an excavator, rubble (1996; it was not blown up) |
| `pit`, `pit:near`, `pit:sun` | the round pit with the spire half in the ground, visitors on the rim looking down; near; against the low sun |
| `governor` | a general from behind in front of a wall map of Korea |
| `signing` | a sheet, a sleeve and a pen from above (the surrender of 1945) |
| `worker`, `worker:bag` | a man in a cap with a tool bag walks up to a dark door between two guards, from behind (Kim Ik-sang, 1921); the bag |
| `worker:low` | the same man smaller, his head stays in sight under the headline of the first three seconds |
| `capitol:flagup` | the flag of Japan still flying in front of the domed building (1945) |
| `bombs`, `dud`, `dud:go` | two round bombs on a cloth; one rolls over an office floor and lies still; the next one goes off (flash, smoke, nobody) |
| `walkout`, `walkout:near` | he walks out between guards along the walls, a bright door ahead, from behind |
| `wait`, `wait:near`, `wait:night` | a wife and a small daughter from behind, looking down an empty road; in a doorway at night |
| `pier` | a quay with a steamer and a crowd in hats from behind, a general far off, a flash (Shanghai 1922) |
| `parting:empty` | the road of `parting` with nobody on it |
| `arch`, `arch:near`, `arch:scaf`, `arch:down`, `arch:dome`, `arch:side`, `arch:burn`, `arch:home` | Gwanghwamun, the palace gate: whole; near; with scaffolds; roofs gone and stones in rows; hiding the domed building; moved beside a wall; burning; back in its place today |
| `hammer` | a hammer on a chisel, hands only, a stroke every 0.6 s |
| `writer`, `writer:near` | a man writing at a desk under a lamp, from behind |
| `road:man`, `led:man`, `house:man` | the older shots with a man of the 1890s instead of Yu |

Modifiers: `!w=Word` start the shot when that caption word is said (use it often; it ties picture and words together) · `!at=3.0` start 3.0 s
before the line ends · `!chant=shout` (also `manse`, `prison_women`, `prison_all`, `prison_outside`) play that shout, with `!late=` seconds
and `!gain=` · `!cry` show 대한독립만세 with its meaning in time with the shout · `!flash` a photographer's flash.

New shots: add a function to `SHOTS` in `more.js`: `(g, u seconds in, d length, a arguments)`, draw on 1080x1920, return `{ct, shake, fl}`.
Greys only plus `RED`. Keep what matters inside x 120-888, y 288-1248; captions sit at y 1050-1240. Take stills and look before filming.
The Hangul/hanja font `fonts/kr-900.woff2` holds only some letters; to add more, make a new subset with `pyftsubset NotoSerifCJK-Black.ttc --font-number=1`.

## Rules for this look

- Real people of this era are never drawn with a face. Yu is seen from behind; her face is only the user's photo.
- Killing and torture are never shown. Use rifles, smoke, the flag on the ground, the shoes, a door, the stairs, an empty cell.
- Yu was one of eleven people tried as leaders; Jo In-won read the declaration and called the first shout. Never "she led alone".
- In 1919 Korea was one country: the map has no line across the middle.
- The voices in the crowd are synthetic (Supertonic 3). Turn on the AI label when posting. If the user sends real recordings, replace the files in `sound/`.

## Files

`newsreel.py` timing, sound, film · `film.js` headless Chrome · `player.js` text and time line · `base.js` flag, crowd, feet, photo, cell, door ·
`more.js` the other shots · `head.js` the headline strips (also for the covers) · `lib.js` noise, cloth flag, press-photo shader · `korea.js` coastlines (Natural Earth, public domain) · `sound/` shouts and music (ours)
