"""Covers of the finished arcs. New episodes carry the same dict in their own module (thumb=dict(...), see README.md).

pic: k/a/u = a newsreel scene (newsreel/more.js, or the cover-only drawings of thumb.js); hf = a colour drawing of
hyperframes/shots.py; img = a picture file; prints = photo prints laid on the scene. view: the scene point x,y goes to tx,ty
at scale s. Files named without a folder are looked up in PHOTOS (thumb.py)."""
RED, GREEN, VIOLET, ORANGE, TEAL, BLUE, YELLOW, INK = '#d3261a', '#0f8a5f', '#7a3ccf', '#ee6a16', '#0aa0a3', '#1d56d8', '#f5b400', '#15100d'
wall = dict(k='xwall')
v = lambda x, y, s, tx=540, ty=1235: dict(x=x, y=y, s=s, tx=tx, ty=ty)

ARCS = {
 'ahn': dict(story='안중근', accent=RED, who=('AHN JUNG-GEUN', 'AHN JUNG-GEUN'), eps={
  1: dict(en=['9:30 A.M.', 'HARBIN STATION'], es=['9:30', 'ESTACIÓN DE HARBIN'], place=('CHINA, 1909', 'CHINA, 1909'), pic=dict(img='ahn_clock.jpg', nat=1, view=v(960, 560, .98, 540, 1250))),
  2: dict(en=['THE SHOT', 'IN HARBIN'], es=['EL DISPARO', 'EN HARBIN'], place=('CHINA, 1909', 'CHINA, 1909'), pic=dict(img='ahn_hat.jpg', nat=1, view=v(1010, 640, 1.42, 540, 1250), keep=422, lift=1.25)),
  3: dict(en=['THE BLOOD', 'PACT'], es=['EL PACTO', 'DE SANGRE'], place=('RUSSIA, 1909', 'RUSIA, 1909'), pic=dict(k='xwall', prints=[dict(src='ahn_hand.jpg', x=540, y=1330, w=560, r=.03, keep=.1)])),
  4: dict(en=['15', 'REASONS'], es=['15', 'RAZONES'], place=('LÜSHUN, 1910', 'LÜSHUN, 1910'), pic=dict(k='xwall', prints=[dict(src='ahn.jpg', x=560, y=1390, w=720, r=.02, keep=0)])),
  5: dict(en=['HIS MOTHER\'S', 'LAST GIFT'], es=['EL ÚLTIMO REGALO', 'DE SU MADRE'], place=('MARCH 26, 1910', '26 DE MARZO, 1910'), pic=dict(img='ahn_corridor.jpg', nat=1, view=v(960, 620, .92, 540, 1190), keep=345)),
 }),
 'sado': dict(story='사도세자', accent=GREEN, who=('PRINCE SADO', 'PRÍNCIPE SADO'), eps={
  1: dict(en=['THE KING\'S', 'ORDER'], es=['LA ORDEN', 'DEL REY'], place=('KOREA, 1762', 'COREA, 1762'), pic=dict(hf='king:point|angry@1.3', view=v(560, 930, 1.45, 540, 1330), keep=640, lift=1.35)),
  2: dict(en=['8 DAYS', 'IN A CHEST'], es=['8 DÍAS', 'EN UN ARCÓN'], place=('KOREA, 1762', 'COREA, 1762'), pic=dict(hf='chest:lock@2.2', view=v(540, 1030, 1.24, 540, 1235), keep=790, lift=1.5)),
  3: dict(en=['THE GOLDEN', 'CHILD'], es=['EL NIÑO', 'PERFECTO'], place=('KOREA, 1735', 'COREA, 1735'), pic=dict(hf='prince:child@1.3', view=v(540, 1330, 1.42, 540, 1238), keep=1108, lift=1.2)),
  4: dict(en=['TWO MEN', 'IN ONE'], es=['DOS HOMBRES', 'EN UNO'], place=('KOREA, 1757', 'COREA, 1757'), pic=dict(hf='split@0.9', view=v(540, 1010, 1.15, 540, 1310), keep=645, lift=1.3)),
  5: dict(en=['THE BOY WHO', 'REMEMBERED'], es=['EL HIJO QUE', 'NO OLVIDÓ'], place=('KOREA, 1776', 'COREA, 1776'), pic=dict(hf='tomb@1.4', view=v(540, 1175, 1.0, 540, 1290), lift=1.25)),
 }),
 'danjong': dict(story='단종', accent=VIOLET, who=('KING DANJONG', 'REY DANJONG'), eps={
  1: dict(en=['THE BOY', 'KING'], es=['EL REY', 'NIÑO'], place=('KOREA, 1452', 'COREA, 1452'), pic=dict(hf='who:boyking||||throne@1.3', view=v(540, 1010, 1.4, 540, 1240), keep=832, lift=1.5)),
  2: dict(en=['THE KILL', 'LIST'], es=['LA LISTA', 'DE LA MUERTE'], place=('KOREA, 1453', 'COREA, 1453'), pic=dict(hf='kill@1.2', view=v(560, 900, 1.35, 540, 1290), lift=1.3)),
  3: dict(en=['THE SECRET', 'PLOT'], es=['EL PLAN', 'SECRETO'], place=('KOREA, 1456', 'COREA, 1456'), pic=dict(k='house', a=[], u=1.5, view=v(504, 740, 1.15, 540, 1235), lift=1.3)),
  4: dict(en=['THE LAST', 'BRIDGE'], es=['EL ÚLTIMO', 'PUENTE'], place=('KOREA, 1457', 'COREA, 1457'), pic=dict(k='xbridge', view=v(504, 740, 1.15, 540, 1220))),
  5: dict(en=['THE MAN WHO', 'BURIED THE KING'], es=['EL HOMBRE QUE', 'ENTERRÓ AL REY'], place=('KOREA, 1457', 'COREA, 1457'), pic=dict(k='xgrave', view=v(504, 780, 1.0, 540, 1250), lift=1.2)),
 }),
 'park': dict(story='박열', accent=ORANGE, who=('PARK YEOL', 'PARK YEOL'), eps={
  1: dict(en=['THE BOMB', 'PLOT'], es=['EL COMPLOT', 'DE LA BOMBA'], place=('TOKYO, 1923', 'TOKIO, 1923'), pic=dict(k='xbomb', view=v(504, 790, 1.0, 540, 1235))),
  2: dict(en=['THE WEDDING', 'TARGET'], es=['EL OBJETIVO:', 'LA BODA'], place=('TOKYO, 1923', 'TOKIO, 1923'), pic=dict(k='xrings', view=v(504, 780, .82, 540, 1235))),
  3: dict(en=['ROYAL ROBES', 'IN COURT'], es=['CON ROPA REAL', 'ANTE EL TRIBUNAL'], place=('TOKYO, 1926', 'TOKIO, 1926'), pic=dict(k='xrobe', u=1.2, view=v(504, 760, 1.0, 540, 1255), lift=1.25)),
  4: dict(en=['THE TORN', 'PARDON'], es=['EL PERDÓN', 'ROTO'], place=('JAPAN, 1926', 'JAPÓN, 1926'), pic=dict(k='xtorn', view=v(504, 790, .82, 540, 1245))),
  5: dict(en=['THE PHOTO', 'SCANDAL'], es=['LA FOTO', 'DEL ESCÁNDALO'], place=('TOKYO, 1926', 'TOKIO, 1926'), pic=dict(k='xwall', prints=[dict(src='park_kaneko.jpg', x=540, y=1330, w=760, r=-.025, crop=[0, 0, 363, 300], bri=.74, con=.96, keep=0)])),
 }),
 'yi': dict(story='이순신', accent=TEAL, who=('ADMIRAL YI', 'ALMIRANTE YI'), eps={
  1: dict(en=['THE LAST', 'BATTLE'], es=['LA ÚLTIMA', 'BATALLA'], place=('KOREA, 1598', 'COREA, 1598'), pic=dict(hf='sea:fire@1.4', view=v(640, 880, 1.5, 540, 1235), lift=1.3)),
  2: dict(en=['DON\'T TELL THEM', 'I\'M DEAD'], es=['QUE NADIE SEPA', 'QUE HE MUERTO'], place=('KOREA, 1598', 'COREA, 1598'), pic=dict(hf='drum:nephew@1.3', view=v(560, 1000, 1.04, 540, 1310), lift=1.25)),
  3: dict(en=['THE TURTLE', 'SHIP'], es=['EL BARCO', 'TORTUGA'], place=('KOREA, 1592', 'COREA, 1592'), pic=dict(hf='turtle:fire@1.3', view=v(560, 880, 1.13, 540, 1240), lift=1.45)),
  4: dict(en=['PRISONER OF', 'HIS OWN KING'], es=['PRESO DE', 'SU PROPIO REY'], place=('KOREA, 1597', 'COREA, 1597'), pic=dict(hf='jail:admiral@1.3', view=v(540, 1000, 1.45, 540, 1290), keep=730, lift=1.6)),
  5: dict(en=['13 SHIPS', 'VS. 133'], es=['13 BARCOS', 'CONTRA 133'], place=('KOREA, 1597', 'COREA, 1597'), pic=dict(hf='strait:face@1.6', view=v(540, 1010, 1.12, 540, 1225), lift=1.6)),
 }),
 'yu': dict(story='유관순', accent=BLUE, who=('YU GWAN-SUN', 'YU GWAN-SUN'), eps={
  1: dict(en=['THE SHOUT', 'OF 1919'], es=['EL GRITO', 'DE 1919'], place=('KOREA, 1919', 'COREA, 1919'), pic=dict(k='crowd', a=['near'], u=1.6, view=v(504, 900, 1.08, 540, 1130), glow=0)),
  2: dict(en=['CELL', 'NUMBER 8'], es=['LA CELDA', 'NÚMERO 8'], place=('SEOUL, 1919', 'SEÚL, 1919'), pic=dict(k='plate', a=['8'], u=1.2, view=v(504, 720, 1.55, 540, 1230), lift=1.35)),
  3: dict(en=['OVER THE', 'SCHOOL WALL'], es=['POR ENCIMA', 'DEL MURO'], place=('SEOUL, 1919', 'SEÚL, 1919'), pic=dict(k='wall', a=[], u=1.8, view=v(504, 800, 1.25, 540, 1240), lift=1.25)),
  4: dict(en=['FLAGS,', 'NOT GUNS'], es=['BANDERAS,', 'NO ARMAS'], place=('KOREA, APRIL 1, 1919', 'COREA, 1 DE ABRIL, 1919'), pic=dict(k='crowd', a=['girl'], u=1.3, view=v(490, 940, 1.35, 540, 1180), glow=0)),
  5: dict(en=['THE PHOTO', 'ON THE CARD'], es=['LA FOTO', 'DE LA FICHA'], place=('SEOUL, 1920', 'SEÚL, 1920'), pic=dict(k='idcard', a=['close'], u=1.2, photo='yu.jpg', view=v(330, 640, 1.45, 540, 1290))),
 }),
 'kimgu': dict(story='김구', accent=YELLOW, accentInk=INK, who=('KIM GU', 'KIM GU'), eps={
  1: dict(en=['THE NAME', 'ON THE WALL'], es=['EL NOMBRE', 'EN LA PARED'], place=('KOREA, 1896', 'COREA, 1896'), pic=dict(k='notice', a=['name'], u=1.6, view=v(400, 700, 1.05, 540, 1215))),
  2: dict(en=['THE KING\'S', 'ANSWER'], es=['LA RESPUESTA', 'DEL REY'], place=('KOREA, 1896', 'COREA, 1896'), pic=dict(k='seal', a=[], u=1.6, view=v(470, 790, 1.12, 540, 1270))),
  3: dict(en=['A NEW', 'NAME'], es=['UN NOMBRE', 'NUEVO'], place=('KOREA, 1911', 'COREA, 1911'), pic=dict(k='hanja', a=['swap'], u=2.2, view=v(504, 690, 1.2, 540, 1240))),
  4: dict(en=['THE TWO', 'WATCHES'], es=['LOS DOS', 'RELOJES'], place=('SHANGHAI, 1932', 'SHANGHÁI, 1932'), pic=dict(k='watches', a=['x'], u=.1, view=v(504, 800, 1.18, 540, 1235))),
  5: dict(en=['THE BULLET', 'NEAR HIS HEART'], es=['LA BALA JUNTO', 'AL CORAZÓN'], place=('CHANGSHA, 1938', 'CHANGSHA, 1938'), pic=dict(k='chest', a=[], u=1.6, view=v(490, 720, 1.12, 540, 1240), lift=1.35)),
  6: dict(en=['THE LAST', 'SUNDAY'], es=['EL ÚLTIMO', 'DOMINGO'], place=('SEOUL, 1949', 'SEÚL, 1949'), pic=dict(k='xwall', prints=[dict(src='kimgu.jpg', x=545, y=1380, w=740, r=-.02, crop=[0, 80, 960, 1190], keep=0)])),
 }),
}
