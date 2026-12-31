# True Story: Korea / Historia real: Corea - arc "The Fallen Dome" (the Government-General building in Seoul, 1910 to today). Rendered with ../newsreel/newsreel.py.
# Asked for by the user on 2026-12-31: open with "Did you watch 100 Days of Deception?" (tvN / Netflix, 2026, Korean title 100일의 거짓말) and its "cover", then why Japan set the
# office up, how it ended, how the building was smashed, and that its top now lies where visitors look down on it.
# The one exception to "no film in a script": the drama's title is spoken in EP 1, slot 1. Only its title: `titlecard` is our own drawing. No poster, no stills, no actors, no logo; the drama is fiction, say nothing else about its plot as fact.
# Facts: sheet tab "조선총독부 사실표" (G##). No photo needed: people from behind only.
# Two buildings, never mix them up: the first office on Namsan hill (1910 to 1926; Kim Ik-sang's bomb, 1921) and the big domed one in front of the palace (1926 to 1995).
# Not blown up: the spire was cut and lifted off, the rest cut and crushed. End of the demolition: November 13, 1996 (most sources) or December (encyclopedia): say "1996".
# Kim Ik-sang's release from prison: 1936, 1941 or 1942, sources differ: "records differ". What became of him is unknown: never say he was killed.
# Plan: 1 the whole story in one minute, 2 the electrician (1921), 3 the gate (1926), 4 twenty-five days (1945), 5 the crane (1995).
from hf_sado import EN_VOICE, ES_VOICE

COVER = dict(k='capitol', a=['dome'], u=1.2, d=4, view=dict(x=504, y=560, s=.92, tx=540, ty=1290))
EN = dict(
    series="True Story: Korea", site_series="True Story Korea", arc="The Fallen Dome", engine="newsreel",
    label="TRUE STORY: KOREA · EP {n}", voice=EN_VOICE,
    words=dict(next="NEXT EPISODE", recap="LAST TIME", watch="WATCH IT", day="DAY"), cast={},
    thumb=dict(accent='#f5b400', ink='#15100d', who='THE FALLEN DOME'),
    episodes={
        1: dict(
            title="Look Down", next=("EP 2", "The Electrician"), cut=True,
            slots=[1, 2, 3, 3, 4, 5, 5, 5, 6, 7, 7, 7, 7, 8], hold={0: .2, 1: .3, 4: .3, 8: .5, 9: .4, 11: .4, 12: .9},
            music=[(0, 'tension'), (2, 'story'), (4, 'tension'), (5, 'story'), (8, 'rise'), (13, 'tension')],
            thumb=dict(head=['DID YOU WATCH', '100 DAYS OF', 'DECEPTION?'], place='SEOUL, 1926 – 1995', pic=COVER),
            post=dict(
                caption="Did you watch 100 Days of Deception? The story is fiction, but the building was real. Japan ruled Korea from it. In 1995 a crane lifted off its spire. Today the spire lies in a pit five meters deep, so that every visitor looks down on it.\n\nSources: Independence Hall of Korea, Encyclopedia of Korean Culture (Academy of Korean Studies), National Institute of Korean History, Hankook Ilbo (August 16, 1995), New Daily (2022). The drawings and the narration are recreated with AI. Not connected with the series.",
                hashtags="#TrueStoryKorea #KoreanHistory #100DaysOfDeception #Seoul #Gyeongbokgung #KDrama",
                next="Next: EP 2, The Electrician"),
            lines=[
                ("Did you watch 100 Days of Deception? The building in it was [real].", ["G01"],
                 ["titlecard", "titlecard:close!w=Days", "capitol:night!w=The", "capitol:dome!w=real#SEOUL"], True,
                 "Did you watch, One Hundred Days of Deception? The building in it was real."),
                ("So why do visitors today have to [look down on it]?", ["G19"], ["capitol", "door:THE FALLEN DOME|EPISODE 1!at=1.4"], False),
                ("In 1910, Japan takes Korea and opens an office to [rule it].", ["G02"], ["map:rule", "governor!w=office#1910"], False,
                 "In nineteen ten, Japan takes Korea and opens an office to rule it."),
                ("A general controls the laws, the courts and [the army].", ["G03"], ["governor"], False),
                ("But that is not enough. Japan wants Koreans to [see who rules].", ["G05"], ["house", "soldiers!w=Japan"], False),
                ("So it tears down much of the king's palace.", ["G06"], ["palace:day"], False),
                ("A dome rises in front of his throne hall, until the hall [disappears].", ["G04", "G05"], ["capitol:block#1916 – 1926", "capitol:dome!w=until"], False),
                ("In 1945, Japan loses the war. Its last governor [surrenders inside].", ["G13"], ["capitol#SEPTEMBER 9, 1945", "print:surrender!or=signing!w=governor"], False,
                 "In nineteen forty-five, Japan loses the war. Its last governor surrenders inside."),
                ("The flag comes down. The building [stays fifty more years].", ["G14", "G16"], ["print:flag_down!or=capitol:flagdown", "capitol:dome!w=building"], False),
                ("Then, on August 15, 1995, a crane [lifts off its head].", ["G17"], ["crane#AUGUST 15, 1995", "crane:near!w=lifts"], False,
                 "Then, on August fifteenth, nineteen ninety-five, a crane lifts off its head."),
                ("The rest is crushed. The top goes into [a pit].", ["G18", "G19"], ["print:dome_site!or=wreckage", "pit:near!w=top"], False),
                ("Five meters deep. Where the sun sets. [On purpose].", ["G19", "G20"], ["pit:near", "pit:sun!w=Where"], False),
                ("So everyone who comes must [look down on it].", ["G20"], ["pit"], False),
                ("But long before that, a man entered the old office with a tool bag. Inside it, he had", ["G08"], ["worker#1921", "worker:bag!w=tool"], False),
            ]),
    })

ES = dict(
    series="Historia real: Corea", site_series="Historia real Corea", arc="La cúpula caída", engine="newsreel",
    label="HISTORIA REAL: COREA · EP {n}", voice=ES_VOICE,
    words=dict(next="PRÓXIMO EPISODIO", recap="RECUERDA", watch="PARA VER", day="DÍA"), cast={},
    thumb=dict(who='LA CÚPULA CAÍDA'),
    episodes={
        1: dict(
            title="Míralo desde arriba", next=("EP 2", "El electricista"), cut=True,
            slots=[1, 2, 3, 3, 4, 5, 5, 5, 6, 7, 7, 7, 7, 8], hold={0: .1, 1: .2, 4: .2, 8: .3, 9: .3, 11: .3, 12: .7},
            music=[(0, 'tension'), (2, 'story'), (4, 'tension'), (5, 'story'), (8, 'rise'), (13, 'tension')],
            thumb=dict(head=['¿VISTE 100 DÍAS', 'DE ENGAÑO?'], place='SEÚL, 1926 – 1995'),
            post=dict(
                caption="¿Viste 100 días de engaño? La historia es ficción, pero el edificio existió. Desde allí Japón gobernó Corea. En 1995 una grúa le quitó la punta. Hoy esa punta está en un foso de cinco metros, para que quien la visita la mire desde arriba.\n\nFuentes: Independence Hall of Korea, Encyclopedia of Korean Culture (Academy of Korean Studies), National Institute of Korean History, Hankook Ilbo (16 de agosto de 1995), New Daily (2022). Los dibujos y la narración están recreados con IA. Sin relación con la serie.",
                hashtags="#HistoriaRealCorea #HistoriaDeCorea #100DíasDeEngaño #Seúl #Gyeongbokgung #KDrama",
                next="Próximo: EP 2, El electricista"),
            lines=[
                ("¿Viste 100 días de engaño? El edificio de la serie [existió].", ["G01"],
                 ["titlecard", "titlecard:close!w=días", "capitol:night!w=El", "capitol:dome!w=existió#SEÚL"], True,
                 "¿Viste, Cien días de engaño? El edificio de la serie existió."),
                ("¿Por qué hoy los visitantes tienen que [mirarlo desde arriba]?", ["G19"], ["capitol", "door:LA CÚPULA CAÍDA|EPISODIO 1!at=1.4"], False),
                ("En 1910, Japón ocupa Corea y abre una oficina para [gobernarla].", ["G02"], ["map:rule", "governor!w=oficina#1910"], False,
                 "En mil novecientos diez, Japón ocupa Corea y abre una oficina para gobernarla."),
                ("Un general controla las leyes, los tribunales y [el ejército].", ["G03"], ["governor"], False),
                ("Pero eso no basta. Japón quiere que los coreanos vean [quién manda].", ["G05"], ["house", "soldiers!w=Japón"], False),
                ("Por eso derriba gran parte del palacio del rey coreano.", ["G06"], ["palace:day"], False),
                ("Una cúpula crece delante de la sala del trono, hasta que la sala [desaparece].", ["G04", "G05"], ["capitol:block#1916 – 1926", "capitol:dome!w=hasta"], False),
                ("En 1945, Japón pierde la guerra. Su último gobernador [se rinde allí dentro].", ["G13"], ["capitol#9 DE SEPTIEMBRE DE 1945", "print:surrender!or=signing!w=gobernador"], False,
                 "En mil novecientos cuarenta y cinco, Japón pierde la guerra. Su último gobernador se rinde allí dentro."),
                ("La bandera japonesa baja. El edificio dura [cincuenta años más].", ["G14", "G16"], ["print:flag_down!or=capitol:flagdown", "capitol:dome!w=edificio"], False),
                ("El 15 de agosto de 1995, una grúa [le quita la punta].", ["G17"], ["crane#15 DE AGOSTO DE 1995", "crane:near!w=quita"], False,
                 "El quince de agosto de mil novecientos noventa y cinco, una grúa le quita la punta."),
                ("El resto queda en pedazos. La punta termina en [un foso].", ["G18", "G19"], ["print:dome_site!or=wreckage", "pit:near!w=punta"], False),
                ("A cinco metros de profundidad. Donde se pone el sol. [A propósito].", ["G19", "G20"], ["pit:near", "pit:sun!w=Donde"], False),
                ("Así, todos tienen que [mirarla desde arriba].", ["G20"], ["pit"], False),
                ("Pero mucho antes, un hombre entró en la primera oficina con una bolsa de herramientas. Dentro llevaba", ["G08"], ["worker#1921", "worker:bag!w=bolsa"], False),
            ]),
    })
