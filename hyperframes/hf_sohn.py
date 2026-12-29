# True Story: Korea / Historia real: Corea - arc "Sohn Kee-chung" (Berlin 1936 to Seoul 1988). Rendered with ../newsreel/newsreel.py.
# Facts: sheet tab "손기정 사실표" (S##). Photos given by the user on 2026-12-27: sohn.jpg (finish line) and sohn_podium.jpg (medal ceremony), shown with print:, never altered.
# Drawn, he has no face (from behind, or his chest). No party signs of 1936 Berlin. The podium photo is kept for EP 2, where he hides the flag with the small oak tree (the user's wish).
# Records differ: born 1912 (encyclopedia, Sports Illustrated) or 1914 (Berlin Marathon), so no age in the script; the winning time is 2:29:19 (2:29:19.2).
from hf_sado import EN_VOICE, ES_VOICE

SRC = "Encyclopedia of Korean Culture (Academy of Korean Studies), Sports Illustrated (1988), The Japan Times, BMW Berlin Marathon"
FUE = "Encyclopedia of Korean Culture (Academy of Korean Studies), Sports Illustrated (1988), The Japan Times, BMW Berlin Marathon"

EN = dict(
    series="True Story: Korea", site_series="True Story Korea", arc="Sohn Kee-chung", engine="newsreel",
    label="TRUE STORY: KOREA · EP {n}", voice=EN_VOICE,
    words=dict(next="NEXT EPISODE", recap="LAST TIME", watch="WATCH IT", day="DAY"), cast={},
    thumb=dict(accent='#0f8a5f', who='SOHN KEE-CHUNG'),
    episodes={
        1: dict(
            title="The Saddest Champion", next=("EP 2", "The Small Oak Tree"), cut=True,
            slots=[1, 2, 3, 4, 5, 5, 5, 6, 6, 7, 7, 8], hold={0: .3, 1: .3, 3: .4, 8: .2, 9: .5, 10: .6},
            music=[(0, 'tension'), (2, 'story'), (3, 'tension'), (4, 'story'), (7, 'tension'), (9, 'rise'), (10, 'tension')],
            thumb=dict(head=['GOLD', 'AND SHAME'], place='BERLIN, 1936', pic=dict(k='xwall', prints=[dict(src='sohn.jpg', x=540, y=1330, w=800, r=-.02, keep=0, bri=.92, crop=[0, 50, 290, 270])])),
            post=dict(
                caption="Berlin, August 1936. A runner wins the Olympic marathon in record time, and hangs his head on the podium. On paper he is Kitei Son, from Japan. His real name is Sohn Kee-chung, and he is Korean.\n\nWatch: Road to Boston (2023)\n\nSources: " + SRC + ". The drawings and the narration are recreated with AI; the photograph is real.",
                hashtags="#TrueStoryKorea #KoreanHistory #SohnKeechung #Olympics #Marathon #Berlin1936",
                next="Next: EP 2, The Small Oak Tree"),
            lines=[
                ("Berlin, [August 1936]. A runner has just won Olympic gold. On the podium, he [hangs his head].", ["S01", "S03"],
                 ["stadium#BERLIN, AUGUST 1936", "stadium:run!w=runner", "podium!w=podium"], True,
                 "Berlin, August, nineteen thirty-six. A runner has just won Olympic gold. On the podium, he hangs his head."),
                ("Why would a champion feel [so ashamed]?", ["S01", "S09"], ["podium:near", "door:SOHN KEE-CHUNG|EPISODE 1!at=1.3"], False,
                 "Why would a champion feel so ashamed?"),
                ("On paper, he is Kitei Son, [from Japan].", ["S04"], ["print:sohn", "card:KITEI SON|JAPAN!w=Kitei"], False,
                 "On paper, he is Kee-tay Sohn, from Japan."),
                ("But he is not Japanese. His real name is [Sohn Kee-chung], and he is Korean.", ["S04"], ["print:sohn|.45,.24,1.7", "card:SOHN KEE-CHUNG|KOREA!w=Sohn"], False,
                 "But he is not Japanese. His real name is Sohn Kee-chung, and he is Korean."),
                ("Japan has ruled Korea since 1910. It took his country, and [even his name].", ["S04", "S05"], ["map:rule", "soldiers!w=took"], False,
                 "Japan has ruled Korea since nineteen ten. It took his country, and even his name."),
                ("He grew up poor. As a boy, he ran in rubber shoes [tied on with rope].", ["S06"], ["race:boy", "rubber!w=rubber"], False),
                ("In 1935, he ran the fastest marathon [in the world].", ["S07"], ["race:lead", "card:1935|WORLD BEST!w=fastest"], False,
                 "In nineteen thirty-five, he ran the fastest marathon in the world."),
                ("Still, Japan makes him prove himself one more time, [in Berlin].", ["S08"], ["train", "stadium:tunnel!w=prove"], False),
                ("Then the race begins: 56 runners. After 17 miles, he [takes the lead].", ["S03", "S10"], ["race", "race:lead!w=miles"], False,
                 "Then the race begins: fifty-six runners. After seventeen miles, he takes the lead."),
                ("He wins in two hours and 29 minutes, [an Olympic record].", ["S03"], ["stadium:run", "print:sohn!w=29"], False,
                 "He wins in two hours and twenty-nine minutes, an Olympic record."),
                ("But the flag going up is not Korea's. It belongs to the country [that rules his people].", ["S01", "S05"], ["pole", "podium!w=belongs"], False),
                ("The anthem begins. That same flag is on his chest. In his hands is a small tree, and", ["S01", "S02"], ["podium:near", "oak!w=same"], False),
            ]),
    })

ES = dict(
    series="Historia real: Corea", site_series="Historia real Corea", arc="Sohn Kee-chung", engine="newsreel",
    label="HISTORIA REAL: COREA · EP {n}", voice=ES_VOICE,
    words=dict(next="PRÓXIMO EPISODIO", recap="RECUERDA", watch="PARA VER", day="DÍA"), cast={},
    thumb=dict(who='SOHN KEE-CHUNG'),
    episodes={
        1: dict(
            title="El campeón más triste", next=("EP 2", "El pequeño roble"), cut=True,
            slots=[1, 2, 3, 4, 5, 5, 5, 6, 6, 7, 7, 8], hold={0: .2, 1: .2, 3: .3, 9: .3, 10: .4},
            music=[(0, 'tension'), (2, 'story'), (3, 'tension'), (4, 'story'), (7, 'tension'), (9, 'rise'), (10, 'tension')],
            thumb=dict(head=['ORO', 'Y VERGÜENZA'], place='BERLÍN, 1936'),
            post=dict(
                caption="Berlín, agosto de 1936. Un corredor gana el maratón olímpico con récord y baja la cabeza en el podio. En los papeles es Kitei Son, de Japón. Su verdadero nombre es Sohn Kee-chung, y es coreano.\n\nPara ver: Road to Boston (2023)\n\nFuentes: " + FUE + ". Los dibujos y la narración están recreados con IA; la fotografía es real.",
                hashtags="#HistoriaRealCorea #HistoriaDeCorea #SohnKeechung #JuegosOlímpicos #Maratón #Berlín1936",
                next="Próximo: EP 2, El pequeño roble"),
            lines=[
                ("Berlín, [agosto de 1936]. Un corredor acaba de ganar el oro olímpico. En el podio [baja la cabeza].", ["S01", "S03"],
                 ["stadium#BERLÍN, AGOSTO DE 1936", "stadium:run!w=corredor", "print:sohn!w=oro", "podium!w=podio"], True,
                 "Berlín, agosto de mil novecientos treinta y seis. Un corredor acaba de ganar el oro olímpico. En el podio baja la cabeza."),
                ("¿Por qué un campeón siente [tanta vergüenza]?", ["S01", "S09"], ["podium:near", "door:SOHN KEE-CHUNG|EPISODIO 1!at=1.3"], False),
                ("En los papeles se llama Kitei Son, [de Japón].", ["S04"], ["print:sohn", "card:KITEI SON|JAPÓN!w=Kitei"], False,
                 "En los papeles se llama Kitei Son, de Japón."),
                ("Pero él no es japonés. Su verdadero nombre es [Sohn Kee-chung], y es coreano.", ["S04"], ["print:sohn|.45,.24,1.7", "card:SOHN KEE-CHUNG|COREA!w=Sohn"], False,
                 "Pero él no es japonés. Su verdadero nombre es Son Kichóng, y es coreano."),
                ("Japón domina Corea desde 1910. Al corredor le quitó el país [y hasta el nombre].", ["S04", "S05"], ["map:rule", "soldiers!w=corredor"], False,
                 "Japón domina Corea desde mil novecientos diez. Al corredor le quitó el país y hasta el nombre."),
                ("Sohn Kee-chung creció pobre. De niño corría con zapatos de goma [atados con cuerda].", ["S06"], ["race:boy", "rubber!w=zapatos"], False,
                 "Son Kichóng creció pobre. De niño corría con zapatos de goma atados con cuerda."),
                ("En 1935 corrió el maratón [más rápido del mundo].", ["S07"], ["race:lead", "card:1935|RÉCORD MUNDIAL!w=rápido"], False,
                 "En mil novecientos treinta y cinco corrió el maratón más rápido del mundo."),
                ("Aun así, Japón le exige una prueba más, [ya en Berlín].", ["S08"], ["train", "stadium:tunnel!w=prueba"], False),
                ("Empieza la carrera, con 56 corredores. Después del kilómetro 27, [toma la delantera].", ["S03", "S10"], ["race", "race:lead!w=kilómetro"], False,
                 "Empieza la carrera, con cincuenta y seis corredores. Después del kilómetro veintisiete, toma la delantera."),
                ("Gana en dos horas y 29 minutos, [récord olímpico].", ["S03"], ["stadium:run", "print:sohn!w=29"], False,
                 "Gana en dos horas y veintinueve minutos, récord olímpico."),
                ("Pero la bandera que sube no es la de Corea. Es la del país [que domina a su pueblo].", ["S01", "S05"], ["pole", "podium!w=país"], False),
                ("Empieza el himno. El campeón lleva esa misma bandera en el pecho. En las manos, un árbol pequeño, y", ["S01", "S02"], ["podium:near", "oak!w=misma"], False),
            ]),
    })
