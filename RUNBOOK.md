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
| Real photos of people | Google Drive folder `한국사 릴스 사진`, id `1Sp8qs8h9EHiopyaCmUOVYuDb4KNY7qcU`, files `<key>.jpg` |
| Notion TODO LIST | data source `collection://3a5a3453-4112-4881-933c-ca00494bd58e` (title `할 일`, `상태`, `분류`, `우선순위`, `마감일`, `메모`) |

## Hard rules (never break)

- Never download a photo of a real person from the web, and never use movie posters or stills. Real photos come only from the Drive folder above, put there by the user.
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

For every person who appears on a `photo:` or `cast:` card in today's episodes AND in the next 3 planned episodes:
- People from the photo era (about 1860 on) need a real photo. People from before photography (for example 사도세자, 단종, 이순신) get no photo card at all; do not ask for one.
- Look for `<key>.jpg` in the Drive folder (`search_files` with `parentId = '1Sp8qs8h9EHiopyaCmUOVYuDb4KNY7qcU'`), download it with `download_file_content`; the tool result names the saved file path (`/tmp/claude-tool-results/...`). Copy it to `engine/scripts/photos/<key>.jpg`.
- If a photo is missing:
  - Do not render any episode that needs it today (the renderer refuses anyway). Render the others.
  - Create a reminder in Notion (check first that an open one for the same file doesn't exist):
    - `할 일`: `[사진 필요] <인물 이름> 실제 사진을 드라이브 '한국사 릴스 사진'에 <key>.jpg로 올려 주세요`
    - `우선순위`: `🔴 높음`, `분류`: `TikTok`, `상태`: `Not started`, `마감일`: the date the episode is planned (today, or tomorrow for look-ahead)
    - `메모`: which episodes need it, that it goes on the EN and ES photo cards, that Claude may not download real people's photos from the web so the user must upload it, and the folder link `https://drive.google.com/drive/folders/1Sp8qs8h9EHiopyaCmUOVYuDb4KNY7qcU`
  - Put the missing photos at the very top of the final push notification and message, e.g. `[사진 필요] 유관순 사진을 오늘 올려 주세요 (yu.jpg)`.
- When a photo that had an open reminder is now in Drive, set that reminder's `상태` to `Done`.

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
