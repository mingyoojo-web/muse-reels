# True Story: Korea / Historia real: Corea - arc "Ahn Jung-geun", for hfreel.py (HyperFrames, EP 3 look).
# Lines, facts (A## = sheet tab "안중근 사실표", M## = films) and narration are the ones checked for the first versions.
# Line: (caption with [highlight], fact ids, [shot tags], hook?, narration if different). Shot tags: see shots.py.
EN_VOICE = dict(voice='af_heart', lang='en-us', speed=1.1, max_seconds=57.0,
                pause={'.': 0.3, '?': 0.35, '!': 0.3, ':': 0.22, ';': 0.25, '…': 0.3})
# Spanish: a real pause after each sentence (viewers asked for audible punctuation), but a sentence under 4 words is
# never said on its own (it came out garbled: "Un día." heard as "Zundia"), and ':' ';' do not split.
ES_VOICE = dict(voice='ef_dora', lang='es-419', speed=0.9, max_seconds=72.0,
                pause={'.': 0.42, '?': 0.5, '!': 0.45, '…': 0.4, 'split': 'sentence', 'min_words': 4})

EN = dict(
    series="True Story: Korea", site_series="True Story Korea", arc="Ahn Jung-geun",
    label="TRUE STORY: KOREA · EP {n}", voice=EN_VOICE,
    words=dict(next="NEXT EPISODE", recap="LAST TIME", watch="WATCH IT", day="DAY"),
    cast=dict(ahn=("AHN JUNG-GEUN", "Korean independence fighter"), ito=("ITŌ HIROBUMI", "Japan's first prime minister")),
    episodes={
        4: dict(
            title="15 Reasons", next=("EP 5", "His Mother's Last Gift"),
            lines=[
                ("Why kill Itō? Ahn's first reason: [the murder of Korea's empress].", ["A26"], ["court:speak", "palace:night!flash"], True,
                 "Why kill Ito? Ahn's first reason: the murder of Korea's empress."),
                ("Ahn Jung-geun had shot [Itō Hirobumi], Japan's first prime minister.", ["A01", "A02"],
                 ["cast:ahn|@ahn|ito|@ito!leak"], False,
                 "Ahn Joong-gun had shot Ito Hee-roh-boo-mee, Japan's first prime minister."),
                ("His second reason: the treaty that put Korea under [Japan's control].", ["A26", "A03"],
                 ["photo:ito|ITŌ HIROBUMI|1841 – 1909", "seal"], False),
                ("He gave his Japanese questioners [15 reasons], in writing.", ["A26"], ["doc:15 REASONS|list"], False,
                 "He gave his Japanese questioners fifteen reasons, in writing."),
                ("February 1910. Ahn stands before [a Japanese court].", ["A24", "A07"], ["year:1910|FEBRUARY", "court:stand|@ahn"], False,
                 "February, nineteen ten. Ahn stands before a Japanese court."),
                ("He says he's no common criminal. He's [a soldier], fighting for independence.", ["A12", "A25"], ["court:speak|@ahn"], False),
                ("So he makes a demand: treat me as [a prisoner of war].", ["A25"], ["stamp:PRISONER OF WAR"], False),
                ("Then, something strange. Japanese people bring him [brushes and paper].", ["A32"], ["visitors|AHN JUNG-GEUN~"], False),
                ("They want his calligraphy. He leaves about [200 works], most of them for Japanese.", ["A32"], ["prison:write", "handprint"], False,
                 "They want his calligraphy. He leaves about two hundred works, most of them for Japanese."),
                ("February 14. One week after the trial began: [death].", ["A07", "A24"], ["court:sentence"], False,
                 "February fourteenth. One week after the trial began: death."),
                ("Should he appeal? The answer came from [his mother].", ["A27"], ["robe:sew|AHN'S MOTHER~"], False),
            ],
        ),
        5: dict(
            title="His Mother's Last Gift", next=("EP 1", "Prince Sado: The King's Order"),
            lines=[
                ("On death row, Ahn got a gift from his mother: [the clothes he would die in].", ["A27", "A29"], ["robe:sew", "robe:give"], True),
                ("Ahn Jung-geun, 30. He shot Itō, the man who put Korea under [Japan's control].", ["A05", "A06", "A03"],
                 ["photo:ahn|AHN JUNG-GEUN|1879 – 1910!leak", "photo:ito|ITŌ HIROBUMI|1841 – 1909"], False,
                 "Ahn Joong-gun, thirty. He shot Ito, the man who put Korea under Japan's control."),
                ("Her message, the story goes, was: [don't appeal].", ["A27"], ["robe:give!leak"], False),
                ("So he didn't. He asked only for time, to finish [his book].", ["A27", "A28"], ["prison:write"], False),
                ("It was about [peace in East Asia]. He never got to finish it.", ["A28"], ["doc:東洋平和論"], False),
                ("March 26, 1910. He put on [the clothes] his mother had made.", ["A29"], ["year:1910|MARCH 26", "robe:give"], False,
                 "March twenty-sixth, nineteen ten. He put on the clothes his mother had made."),
                ("His last wish: that everyone there cheer together, [for peace].", ["A30"], ["prison:empty"], False),
                ("Then, he was [executed].", ["A05", "A29"], ["gallows"], False),
                ("That evening, the trial officials held [a party].", ["A31"], ["banquet"], False),
                ("He'd asked to be buried in a free Korea. His body has [never been found].", ["A11", "A08", "A35"], ["dig"], False),
                ("His story is the 2024 K-movie [Harbin], starring Hyun Bin.", ["M01", "M02"],
                 ["movie:HARBIN|2024 · HYUN BIN|ALSO: HERO (2022)"], False,
                 "His story is the twenty twenty-four K-movie Harbin, starring Hee-yun Bin."),
                ("Next: a king who ordered [his own son] to die.", ["S02"], ["throne:order"], False),
            ],
        ),
    },
)

ES = dict(
    series="Historia real: Corea", site_series="Historia real Corea", arc="Ahn Jung-geun",
    label="HISTORIA REAL: COREA · EP {n}", voice=ES_VOICE,
    words=dict(next="PRÓXIMO EPISODIO", recap="RECUERDA", watch="MÍRALA", day="DÍA"),
    cast=dict(ahn=("AHN JUNG-GEUN", "Coreano. Quería la independencia de Corea."),
              ito=("HIROBUMI ITŌ", "Líder japonés. Puso a Corea bajo el control de Japón.")),
    # Spoken names (checked with a speech recognizer, 2026-12-16): say "An Yung-gun" in full and never right after "a"
    # (write "al coreano An Yung-gun"): a bare "An" melts into the words around it ("a An a muerte" -> "Ana muerte").
    # Itō is "Hirobumi Ito" (given name first), as Spanish media write it.
    episodes={
        4: dict(
            title="15 razones", next=("EP 5", "El último regalo de su madre"),
            lines=[
                ("¿Por qué Ahn Jung-geun mató al líder japonés Hirobumi Itō? Su primera razón: [el asesinato de la emperatriz de Corea].", ["A26", "A02"],
                 ["court:speak", "palace:night!flash"], True,
                 "¿Por qué An Yung-gun mató al líder japonés Hirobumi Ito? Su primera razón: el asesinato de la emperatriz de Corea."),
                ("Recuerda: Ahn Jung-geun es [coreano] y quiere la independencia. Hirobumi Itō era el [líder japonés].", ["A12", "A02", "A03"],
                 ["cast:ahn|@ahn|ito|@ito!leak"], False,
                 "Recuerda: An Yung-gun es coreano, y quiere la independencia. Hirobumi Ito era el líder japonés."),
                ("La segunda razón de Ahn: Itō impuso el tratado que dio a Japón [el control de Corea].", ["A26", "A03"],
                 ["photo:ito|HIROBUMI ITŌ|LÍDER JAPONÉS · 1841 – 1909", "seal"], False,
                 "La segunda razón de An Yung-gun: Hirobumi Ito impuso el tratado que dio a Japón el control de Corea."),
                ("En total, Ahn escribió [15 razones].", ["A26"], ["doc:15 RAZONES|list"], False,
                 "En total, An Yung-gun escribió quince razones."),
                ("Febrero de 1910. Un tribunal japonés [juzga al coreano Ahn].", ["A24", "A07"], ["year:1910|FEBRERO", "court:stand|AHN~COREANO"], False,
                 "Febrero de mil novecientos diez. Un tribunal japonés juzga al coreano An Yung-gun."),
                ("Ahn responde que es un soldado. Que es [un prisionero de guerra].", ["A12", "A25"],
                 ["court:speak|AHN~COREANO", "stamp:PRISIONERO DE GUERRA"], False,
                 "An Yung-gun responde que es un soldado. Que es un prisionero de guerra."),
                ("Y pasa algo extraño: unos japoneses le llevan [pinceles y papel] al coreano Ahn.", ["A32"], ["visitors|AHN~COREANO"], False,
                 "Y pasa algo extraño: unos japoneses le llevan pinceles y papel al coreano An Yung-gun."),
                ("Esos japoneses quieren la caligrafía de Ahn. Y Ahn deja [unas 200 obras].", ["A32"], ["prison:write", "handprint"], False,
                 "Esos japoneses quieren la caligrafía de An Yung-gun. Y An Yung-gun deja unas doscientas obras."),
                ("14 de febrero. El tribunal condena [a muerte] al coreano Ahn.", ["A07"], ["court:sentence"], False,
                 "Catorce de febrero. El tribunal condena a muerte al coreano An Yung-gun."),
                ("¿Debe apelar el coreano Ahn? La respuesta llega de [su madre].", ["A27"], ["robe:sew|LA MADRE DE AHN~"], False,
                 "¿Debe apelar el coreano An Yung-gun? La respuesta llega de su madre."),
            ],
        ),
        5: dict(
            title="El último regalo de su madre", next=("EP 1", "El príncipe Sado: la orden del rey"),
            lines=[
                ("La madre de Ahn Jung-geun le hizo un último regalo: [la ropa para morir].", ["A27", "A29"], ["robe:sew", "robe:give"], True,
                 "La madre de An Yung-gun le hizo un último regalo: la ropa para morir."),
                ("Recuerda: Ahn Jung-geun, el joven coreano, mató [al líder japonés Hirobumi Itō].", ["A01", "A02", "A12"],
                 ["cast:ahn|@ahn|ito|@ito!leak"], False,
                 "Recuerda: An Yung-gun, el joven coreano, mató al líder japonés Hirobumi Ito."),
                ("Según se cuenta, su madre le pidió: [«No apeles»]. Y Ahn no apeló.", ["A27"], ["robe:give!leak"], False,
                 "Según se cuenta, su madre le pidió: no apeles. Y An Yung-gun no apeló."),
                ("Ahn solo pidió tiempo para terminar [un libro sobre la paz en Asia]. No pudo terminarlo.", ["A28"],
                 ["prison:write", "doc:東洋平和論"], False,
                 "An Yung-gun solo pidió tiempo para terminar un libro sobre la paz en Asia. No pudo terminarlo."),
                ("26 de marzo de 1910. Ahn se puso [la ropa que hizo su madre].", ["A29"], ["year:1910|26 DE MARZO", "robe:give"], False,
                 "Veintiséis de marzo de mil novecientos diez. An Yung-gun se puso la ropa que hizo su madre."),
                ("Ese día, Japón [ejecutó al coreano Ahn].", ["A05", "A29"], ["gallows"], False,
                 "Ese día, Japón ejecutó al coreano An Yung-gun."),
                ("Esa misma noche, los funcionarios del juicio hicieron [una fiesta].", ["A31"], ["banquet"], False),
                ("Ahn quería descansar en una Corea libre. Pero su cuerpo [nunca apareció].", ["A11", "A08", "A35"], ["dig"], False,
                 "An Yung-gun quería descansar en una Corea libre. Pero su cuerpo nunca apareció."),
                ("La película [Harbin], de 2024, cuenta la historia de Ahn.", ["M01", "M02"],
                 ["movie:HARBIN|2024 · HYUN BIN|TAMBIÉN: HERO (2022)"], False,
                 "La película Jarbín, de dos mil veinticuatro, cuenta la historia de An Yung-gun."),
                ("Próxima historia: un rey ordena la muerte de [su propio hijo].", ["S02"], ["throne:order"], False),
            ],
        ),
    },
)
