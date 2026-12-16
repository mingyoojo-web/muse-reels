# Daily run: Korean history reels (EN + ES) for the muse site

This file is the procedure for the scheduled task that runs every morning (America/Los_Angeles).
Work through it top to bottom without asking the user anything. If a step fails, log it to Notion
(step 9) and keep going with whatever can still be done. Reply to the user in Korean (해요체).

## Fixed resources

| What | Where |
|---|---|
| Engine (this branch) | `https://github.com/mingyoojo-web/muse-reels`, branch `engine` |
| Site (encrypted inbox for Meta's Muse agent) | same repo, branch `main`, served at `https://mingyoojo-web.github.io/muse-reels/` |
| Plan sheet (Claude Docs workbook) | container `{"kind":"project","id":"KdtBN6aiA93SzbTpnHJBFZ"}`, node `bbbc5357-d178`, engine `workbook` |
| Sheet tabs used | `인물 회차표` (episode plan), `인물 게시물` (captions), `떡밥 장부` (hooks), `인물 주제 후보` (next people), `<인물> 사실표` (facts per arc, e.g. `안중근 사실표`) |
| Real photos of people | Notion: images on the `[사진 필요] ... (<key>.jpg)` pages of the TODO LIST. Also Google Drive folder `한국사 릴스 사진`, id `1Sp8qs8h9EHiopyaCmUOVYuDb4KNY7qcU` |
| Notion TODO LIST | data source `collection://3a5a3453-4112-4881-933c-ca00494bd58e` (title `할 일`, `상태`, `분류`, `우선순위`, `마감일`, `메모`) |

## Hard rules (never break)

- Never download a photo of a real person from the web, and never use movie posters or stills. Real photos come only from the user: the Notion reminder pages or the Drive folder above.
- Every fact in a script comes from the arc's fact tab (with its source). New facts are searched on the web, checked against the preferred sources in SKILL.md, and added to the fact tab before use. If a fact can't be confirmed, leave it out.
- Follow SKILL.md (this branch) for structure: 5+ episodes per arc, 기승전결 in every episode, first episode of an arc cuts to black mid-sentence, hook in the first 3 s, next-episode tease at the end.
- Spanish version is written in Spanish, not translated: voice `ef_dora`, `lang='es-419'`, `speed=0.9`, the `pause` dict from `scripts/ep_ahn_es.py`; every sentence names who acts; each episode repeats who is who (for example "Itō, el líder japonés", "Ahn, el joven coreano que quería la independencia de Corea"); from EP 2 on, line 2 is the `Recuerda:` line with a `cast:` card; silhouette tags use `NAME~ROLE`. Spell names for the voice the way they sound in Spanish (H is silent: write "Jirobumi", "Jarbín").
- English version: voice `af_heart`, speed 1.1, as in `scripts/ep_ahn_en.py`.
- No questions to the user. No posting to Instagram yourself: Muse does that from the site.

## 1. Set up (about 3 min)

```bash
mkdir -p /home/claude/work && cd /home/claude/work
git clone --depth 1 -b engine https://github.com/mingyoojo-web/muse-reels engine
pip install --break-system-packages -q kokoro-onnx soundfile cryptography opencv-python-headless
ls /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc /usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc
python3 -c "import sys; sys.path.insert(0,'engine/scripts'); import narrate; narrate.ensure_models()"   # Kokoro models from GitHub releases
```

If the fonts are missing, try `apt-get install -y fonts-noto-cjk`; if that fails, log an error and stop.
To push later, the repo must be attached with push access: call the `add_repo` tool with owner `mingyoojo-web`, repo `muse-reels`, access `push` before step 7.

## 2. Read the plan

Read `인물 회차표`, `인물 게시물`, `떡밥 장부`, `인물 주제 후보` and the current arc's `사실표` with the Claude Docs `read` tool (`payload {"kind":"readCells","sheet":"<tab>","range":"A1:M60"}`).

Today's episodes are the first 3 rows of `인물 회차표` whose `상태` is `기획` or `대본 완료`. If fewer than 3 are left, start the next arc:
- Take the highest-ranked person in `인물 주제 후보` that has no arc yet.
- Research them on the web (several searches, preferred Korean public sources first), create the tab `<인물> 사실표` (번호, 사실, 출처 원문, 출처, 쓰는 화), and add 5 or more rows to `인물 회차표` with all columns filled (기/승/전/결 included). Mark the person's `확인 상태` in `인물 주제 후보` as `아크 진행 중`.
- Episode numbers restart at 1 for each arc. The arc name in English goes into the site items (`arc`).

## 3. Photos (do this before writing scripts)

The user uploads real photos into Notion, on the `[사진 필요]` reminder pages in the TODO LIST. Google Drive folder `한국사 릴스 사진` is a second source (ahn.jpg and ito.jpg are there).

For every person who appears on a `photo:` or `cast:` card in today's episodes AND in the next 3 planned episodes:
- People from the photo era (about 1860 on) need a real photo. People from before photography (for example 사도세자, 단종, 이순신) get no photo card at all; do not ask for one.
- Find the photo, in this order:
  1. Notion: query the TODO LIST for any row (any `상태`) whose `할 일` contains `<key>.jpg`. Fetch that page; an uploaded photo shows as `<image source="notion-file-block://...">`. Call `notion-get-file-content` with that exact reference; the result names the saved file (`/tmp/claude-tool-results/...`). Files over 5 MB come back as `file_too_large`: then log it and ask the user (in the reminder's 메모 and the final message) to upload a smaller photo.
  2. Drive: `search_files` with `parentId = '1Sp8qs8h9EHiopyaCmUOVYuDb4KNY7qcU' and title contains '<key>'`, then `download_file_content`; the result names the saved file.
- Convert whatever you got to JPEG at `engine/scripts/photos/<key>.jpg` (phone photos may be HEIC or PNG): `pip install --break-system-packages -q pillow-heif` then `python3 -c "import pillow_heif,sys; pillow_heif.register_heif_opener(); from PIL import Image, ImageOps; im=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); im.thumbnail((1600,1600)); im.save(sys.argv[2], quality=92)" SRC DST`. Look at the photo (Read the file) and check it is a real photograph of that person, not a drawing, a movie still or someone else; if in doubt, don't use it and say so in the reminder.
- If a photo is missing:
  - Do not render any episode that needs it today (the renderer refuses anyway). Render the others.
  - Create a reminder in the Notion TODO LIST, unless an open one for the same file already exists:
    - `할 일`: `[사진 필요] <인물 이름> 실제 사진을 이 페이지에 올려 주세요 (<key>.jpg)`
    - `우선순위`: `🔴 높음`, `분류`: `TikTok`, `상태`: `Not started`, `마감일`: the date the episode is planned (today, or tomorrow for look-ahead)
    - `메모`: which episodes need it; that it goes on the EN and ES photo cards; that Claude may not download real people's photos from the web, so the user must add one; how: open this page in Notion and add the photo as an image (under 5 MB, a real photograph of the person).
    - Page body: one short paragraph saying the same thing, so it is clear where to put the photo.
  - Put the missing photos at the very top of the final push notification and message, e.g. `[사진 필요] 유관순 사진을 노션 할 일에 올려 주세요 (yu.jpg)`.
- When a reminder's photo has been picked up and used, set that reminder's `상태` to `Done` (keep the page: later runs fetch the same photo from it).

## 4. Write the episodes

For a new arc, create `engine/scripts/ep_<slug>_en.py` and `ep_<slug>_es.py`. For an arc already started, add today's episodes to its existing files in `scripts/` (earlier runs commit them to this branch, see step 8). Use `scripts/ep_ahn_en.py` and `scripts/ep_ahn_es.py` as the pattern for every field (SERIES, VOICE, UI, EPISODES with title, next, lines, and `cut` only on EP 1 of an arc). Scene specs are listed in SKILL.md. Keep 9 to 11 lines per episode; EN narration 40 to 50 s, ES narration 50 to 56 s.

## 5. Render and check

```bash
cd /home/claude/work/engine/scripts
for n in A B C; do REELS_EPISODES=ep_<slug>_en REELS_OUT=out/en python3 render.py full $n > /tmp/en_$n.log 2>&1 & done; wait
for n in A B C; do REELS_EPISODES=ep_<slug>_es REELS_OUT=out/es python3 render.py full $n > /tmp/es_$n.log 2>&1 & done; wait
```

Check every video before publishing: duration 30 to 60 s (`ffprobe`), loudness about -14 LUFS (`ebur128`), 1080x1920 30 fps, and look at a contact sheet of one frame per cut (Read the image). For EP 1 of an arc, check that the blackout before the end card is silent. Re-render a broken episode once; if it still fails, log it and leave it out.

## 6. Captions

For each rendered episode write the EN and ES caption in the same shape as the `인물 게시물` rows (hook line, one or two lines of story, `Watch:`/`Para ver:` films, `Next:`/`Próximo:`), plus a sources line and 5 hashtags (`#TrueStoryKorea` / `#HistoriaRealCorea` first). ES captions name each person with their role.

## 7. Publish to the site

```bash
cd /home/claude/work
git clone --depth 1 https://github.com/mingyoojo-web/muse-reels site
python3 engine/tools/publish_site.py site engine/pubkey.pem items.json --keep-days 5
cd site && git checkout -q --orphan fresh && git add -A \
  && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Reels $(TZ=America/Los_Angeles date +%F)" \
  && git branch -D main && git branch -m main && git push -f origin main
```

`items.json` is a list of `{"date","series","arc","ep","lang","title","caption","hashtags","video"}` with `date` = today's LA date, series `True Story Korea` (EN) or `Historia real Corea` (ES), `title` = the cover line. If the force push is refused, push a normal commit instead. Then check `https://mingyoojo-web.github.io/muse-reels/index.json` with WebFetch after a minute: `updated` should be today.

## 8. Save state

- Commit the new or changed `scripts/ep_*.py` files to the `engine` branch (normal commit, `git push origin engine`) so tomorrow's run can continue the arc.
- In the sheet: set `상태` to `완성` for the rendered rows of `인물 회차표`, add the EN and ES rows to `인물 게시물` (게시 설정: `AI 정보 라벨 켜기 (AI 음성 나레이션)`), update `떡밥 장부`.

## 9. Errors

For any step that fails, add one Notion TODO item:
- `할 일`: `[릴스 오류] <YYYY-MM-DD> <step>: <one-line summary>`
- `우선순위`: `🔴 높음`, `분류`: `TikTok`, `상태`: `Not started`, `마감일`: today
- `메모`: the last lines of the error, what was skipped, and what is needed to fix it.
Never mark the run as fine when something was skipped.

## 10. Report

- Send the rendered mp4 files with SendUserFile (display attach).
- Send one push notification (proactive): photo requests first and clearly marked, then how many videos went to the site, then any errors.
- End with a short Korean summary: today's episodes (EN/ES titles), what Muse will post, photo requests, errors and their Notion items.
