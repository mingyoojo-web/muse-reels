# True Story: Korea / Historia real: Corea - arc "Yu Gwan-sun" (1902-1920). Rendered with ../newsreel/newsreel.py, NOT with hfreel.py:
# the user approved this look and sound for the whole arc on 2026-12-21. Shot tags: ../newsreel/README.md.
# Facts: sheet tab "유관순 사실표" (G##). Photo: yu.jpg, from the user (Drive folder 한국사 릴스 사진); shown unaltered.
# She was ONE of the leaders at Aunae: Jo In-won read the declaration and called the first shout (G05), 11 people were tried as
# leaders (G06). Say "helps lead", never "leads alone". She is always seen from behind; her face is only the photo.
from hf_sado import EN_VOICE, ES_VOICE

EN = dict(
    series="True Story: Korea", site_series="True Story Korea", arc="Yu Gwan-sun", engine="newsreel",
    label="TRUE STORY: KOREA · EP {n}", voice=EN_VOICE,
    words=dict(next="NEXT EPISODE", recap="LAST TIME", watch="WATCH IT", day="DAY"),
    cast=dict(yu=("YU GWAN-SUN", "STUDENT, 16")),
    episodes={
        1: dict(
            title="The Shout", next=("EP 2", "Cell Number 8"), cut=True, opening=True,
            slots=[1, 2, 3, 3, 4, 5, 5, 5, 6, 7, 7, 8], hold={1: .9, 6: 2.1, 7: .5, 9: 1.5, 10: 1.6},
            music=[(0, 'story'), (7, 'tension'), (8, 'rise')],
            post=dict(
                caption="Korea, 1919. A 16-year-old student helps lead 3,000 people in one shout: 대한독립만세, \"Long live Korean independence.\" She loses both parents that day. One year later, the same shout rises from inside a prison.\n\nWatch: A Resistance (2019)\n\nSources: Encyclopedia of Korean Culture (Academy of Korean Studies), Seoul Shinmun, Newsis. The photo is real. The drawings, the crowd voices and the narration are recreated with AI.",
                hashtags="#TrueStoryKorea #KoreanHistory #YuGwansun #March1stMovement #Korea #WomenInHistory",
                next="Next: EP 2, Cell Number 8"),
            lines=[
                ("Korea, [1919]. Yu Gwan-sun is [sixteen]. She helps lead three thousand people.", ["G01", "G05", "G06"],
                 ["photo:yu", "photo:yu|close"], True,
                 "Korea, nineteen nineteen. Yoo Gwahn-soon is sixteen. She helps lead three thousand people."),
                ("So what happened to her [in prison]?", ["G09"], ["photo:yu", "door:YU GWAN-SUN|EPISODE 1!at=1.6"], False),
                ("Japan had ruled Korea since [1910]. On March 1, 1919, Koreans [filled the streets].", ["G18", "P23"],
                 ["map:rule", "map:spread!w=On", "march!w=Koreans#MARCH 1, 1919"], False,
                 "Japan had ruled Korea since nineteen ten. On March first, nineteen nineteen, Koreans filled the streets."),
                ("They carried flags, [not guns]. Yu was a student in Seoul, and she [marched too].", ["G02", "G07"],
                 ["crowd:near", "gate:open!w=Yu#HER SCHOOL IN SEOUL"], False,
                 "They carried flags, not guns. Yoo was a student in Seoul, and she marched too."),
                ("But Seoul was only the beginning. Japan [closed the schools], so she went home.", ["G03"],
                 ["gate:shut|CLOSED", "map:route|SEOUL|HOME!w=so"], False),
                ("Hidden in her things was the [Declaration of Independence].", ["G03"], ["paper", "road!w=Declaration"], False),
                ("April 1, market day. The whole market [shouted for independence].", ["G05"],
                 ["crowd:girl#AUNAE MARKET · APRIL 1", "crowd:near!at=3.6!chant=shout!late=.85!gain=.95!cry"], False,
                 "April first, market day. The whole market shouted for independence."),
                ("Then the military police [opened fire]. Nineteen people died. Two were her [mother and father].", ["G07"],
                 ["rifles:aim", "rifles:fire!w=police", "fallen!w=Nineteen", "shoes!w=Two"], False),
                ("She got three years in [Seodaemun Prison]. But the walls could not [keep her quiet].", ["G08"],
                 ["door:3 YEARS|SEODAEMUN PRISON", "cell:girl!w=But"], False,
                 "She got three years in Suh-day-moon Prison. But the walls could not keep her quiet."),
                ("March 1, [1920]. Inside the prison, she and other women start [the same shout].", ["G09"],
                 ["card:1920|MARCH 1", "cell:close!w=she", "cells!chant=prison_women!at=3.0!late=0"], False,
                 "March first, nineteen twenty. Inside the prison, she and other women start the same shout."),
                ("[Three thousand prisoners] shout back. People gather outside, and the streetcars [stop].", ["G09"],
                 ["cells!chant=prison_all!gain=.62!late=0!cry", "street!w=gather#OUTSIDE THE PRISON"], False,
                 "Three thousand prisoners shout back. People gather outside, and the streetcars stop."),
                ("For that, she is taken to a cell [below the ground], and there she", ["G11"], ["stairs"], False),
            ]),
    })

ES = dict(
    series="Historia real: Corea", site_series="Historia real Corea", arc="Yu Gwan-sun", engine="newsreel",
    label="HISTORIA REAL: COREA · EP {n}", voice=ES_VOICE,
    words=dict(next="PRÓXIMO EPISODIO", recap="RECUERDA", watch="PARA VER", day="DÍA"),
    cast=dict(yu=("YU GWAN-SUN", "ESTUDIANTE, 16 AÑOS")),
    episodes={
        1: dict(
            title="El grito", next=("EP 2", "La celda número 8"), cut=True, opening=True,
            slots=[1, 2, 3, 3, 4, 5, 5, 5, 6, 7, 7, 8], hold={1: .7, 6: 1.9, 7: .2, 9: 1.2, 10: 1.0},
            music=[(0, 'story'), (7, 'tension'), (8, 'rise')],
            post=dict(
                caption="Corea, 1919. Yu Gwan-sun, estudiante de 16 años, ayuda a guiar a 3000 personas en un solo grito: 대한독립만세, «¡Viva la independencia de Corea!». Ese día pierde a sus padres. Un año después, el mismo grito sale de una cárcel.\n\nPara ver: A Resistance (2019)\n\nFuentes: Enciclopedia de la Cultura Coreana (Academy of Korean Studies), Seoul Shinmun, Newsis. La foto es real. Los dibujos, las voces de la multitud y la narración están recreados con IA.",
                hashtags="#HistoriaRealCorea #HistoriaDeCorea #YuGwansun #Corea #Historia #MujeresEnLaHistoria",
                next="Próximo: EP 2, La celda número 8"),
            lines=[
                ("Corea, [1919]. Yu Gwan-sun tiene [dieciséis años]. Con otros, guía a tres mil personas.", ["G01", "G05", "G06"],
                 ["photo:yu", "photo:yu|close"], True,
                 "Corea, mil novecientos diecinueve. Yu Guan-sun tiene dieciséis años. Con otros, guía a tres mil personas."),
                ("¿Qué le pasó a esta joven [en la cárcel]?", ["G09"], ["photo:yu", "door:YU GWAN-SUN|EPISODIO 1!at=1.6"], False),
                ("Japón gobernaba Corea. El 1 de marzo, los coreanos [llenaron las calles].", ["G18", "P23"],
                 ["map:rule#JAPÓN GOBIERNA COREA DESDE 1910", "map:spread!w=El", "march!w=los#1 DE MARZO DE 1919"], False,
                 "Japón gobernaba Corea. El primero de marzo, los coreanos llenaron las calles."),
                ("Llevaban banderas, [no armas]. Yu Gwan-sun, estudiante en Seúl, [también marchó].", ["G02", "G07"],
                 ["crowd:near", "gate:open!w=Yu#SU ESCUELA EN SEÚL"], False,
                 "Llevaban banderas, no armas. Yu Guan-sun, estudiante en Seúl, también marchó."),
                ("Pero eso fue solo el comienzo. Japón [cerró las escuelas] y la joven volvió a su pueblo.", ["G03"],
                 ["gate:shut|CERRADO", "map:route|SEÚL|SU PUEBLO!w=joven"], False),
                ("Llevaba escondida la [Declaración de Independencia].", ["G03"], ["paper", "road!w=Declaración"], False),
                ("El 1 de abril, todo el mercado [gritó por la independencia].", ["G05"],
                 ["crowd:girl#MERCADO DE AUNAE · 1 DE ABRIL", "crowd:near!at=3.6!chant=shout!late=.85!gain=.95!cry"], False,
                 "El primero de abril, todo el mercado gritó por la independencia."),
                ("La policía militar japonesa [abrió fuego]. Murieron diecinueve personas. Dos eran [sus padres].", ["G07"],
                 ["rifles:aim", "rifles:fire!w=japonesa", "fallen!w=Murieron", "shoes!w=Dos"], False),
                ("Un tribunal la condenó a [tres años de cárcel]. Pero los muros no pudieron [callarla].", ["G08"],
                 ["door:3 AÑOS|CÁRCEL DE SEODAEMUN", "cell:girl!w=Pero"], False),
                ("[Un año después], Yu Gwan-sun y otras presas lanzan [el mismo grito].", ["G09"],
                 ["card:1920|1 DE MARZO", "cell:close!w=otras", "cells!chant=prison_women!at=3.0!late=0"], False,
                 "Un año después, Yu Guan-sun y otras presas lanzan el mismo grito."),
                ("[Tres mil presos] responden. Afuera se junta la gente y los tranvías [se detienen].", ["G09"],
                 ["cells!chant=prison_all!gain=.62!late=0!cry", "street!w=gente#FUERA DE LA CÁRCEL"], False),
                ("Por eso la encierran en una celda [bajo tierra], y allí ella", ["G11"], ["stairs"], False),
            ]),
    })
