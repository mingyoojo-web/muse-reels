# True Story: Korea / Historia real: Corea - arc "King Danjong", for hfreel.py (HyperFrames).
# Facts: sheet tab "단종 사실표" (D##, DM##). Line: (caption with [highlight], fact ids, [shot tags], hook?, narration).
# 15th century: no photos exist, everyone is drawn. Cast keys and figures: CH in shots.py (boyking, uncle, minister, servant).
from hf_sado import EN_VOICE, ES_VOICE

EN = dict(
    series="True Story: Korea", site_series="True Story Korea", arc="King Danjong",
    label="TRUE STORY: KOREA · EP {n}", voice=EN_VOICE,
    words=dict(next="NEXT EPISODE", recap="LAST TIME", watch="WATCH IT", day="DAY"),
    cast=dict(boy=("KING DANJONG", "THE BOY KING, 12"), uncle=("PRINCE SUYANG", "HIS UNCLE"),
              kim=("KIM JONGSEO", "LOYAL MINISTER")),
    episodes={
        1: dict(
            title="The Boy King", next=("EP 2", "The Kill List"), cut=True, heartbeat=(9, 9),
            lines=[
                ("1452. Korea's new king is 12 years old. And [his own uncle wants the throne].", ["D02", "D03"],
                 ["who:boyking||||throne", "who:uncle||angry||dark"], True,
                 "Fourteen fifty-two. Korea's new king is twelve years old. And his own uncle wants the throne."),
                ("The boy is [King Danjong]. The uncle is [Prince Suyang].", ["D02", "D03"], ["cast:boyking|@boy|uncle|@uncle"], False,
                 "The boy is King Dahn-jong. The uncle is Prince Soo-yahng."),
                ("Danjong never knew his mother. She died [three days] after he was born.", ["D01"], ["bed:lady", "year:3|DAYS"], False,
                 "Dahn-jong never knew his mother. She died three days after he was born."),
                ("Now his father, the king, is dead too. The boy is [on the throne].", ["D02"], ["bed:king", "who:boyking||sad||throne"], False),
                ("Old, trusted ministers help him rule. One of them is [Kim Jongseo].", ["D04", "D17"], ["officials:bow", "who:minister|||@kim|hall"], False,
                 "Old, trusted ministers help him rule. One of them is Kim Jong-suh."),
                ("If the uncle wants power, [Kim has to go].", ["D04"], ["duo:uncle|minister|@uncle|@kim|hall"], False),
                ("One night in 1453, Prince Suyang shows up at [Kim's house].", ["D04"], ["year:1453", "who:uncle||||gate"], False,
                 "One night in fourteen fifty-three, Prince Soo-yahng shows up at Kim's house."),
                ("He says he has a secret favor to ask. Everyone else should [step back].", ["D18"], ["duo:uncle|minister|||gate", "officials:stand"], False),
                ("Then he hands the old man [a letter].", ["D05"], ["duo:uncle|minister|||gate|letter"], False),
                ("Kim bends down to read it. And a servant raises [an iron mace], and—", ["D04", "D05", "D18"], ["mace"], False,
                 "Kim bends down to read it. And a servant raises an iron mace, and"),
            ],
        ),
    },
)

ES = dict(
    series="Historia real: Corea", site_series="Historia real Corea", arc="Rey Danjong",
    label="HISTORIA REAL: COREA · EP {n}", voice=ES_VOICE,
    words=dict(next="PRÓXIMO EPISODIO", recap="RECUERDA", watch="MÍRALA", day="DÍA"),
    cast=dict(boy=("DANJONG", "EL REY NIÑO"), uncle=("SUYANG", "EL TÍO DEL REY"), kim=("KIM JONGSEO", "MINISTRO LEAL")),
    episodes={
        1: dict(
            title="El rey niño", next=("EP 2", "La lista de la muerte"), cut=True, heartbeat=(9, 9),
            lines=[
                ("Corea, 1452. El nuevo rey tiene 12 años. Y [su propio tío quiere el trono].", ["D02", "D03"],
                 ["who:boyking||||throne", "who:uncle||angry||dark"], True,
                 "Corea, mil cuatrocientos cincuenta y dos. El nuevo rey tiene doce años. Y su propio tío quiere el trono."),
                ("El niño es [el rey Danjong]. El tío es [el príncipe Suyang].", ["D02", "D03"], ["cast:boyking|@boy|uncle|@uncle"], False,
                 "El niño es el rey Dan-yong. El tío es el príncipe Suyang."),
                ("Danjong no conoció a su madre. Ella murió [tres días] después del parto.", ["D01"], ["bed:lady", "year:3|DÍAS"], False,
                 "Dan-yong no conoció a su madre. Ella murió tres días después del parto."),
                ("Ahora también ha muerto el padre de Danjong. El niño [ya es el rey].", ["D02"], ["bed:king", "who:boyking||sad||throne"], False,
                 "Ahora también ha muerto el padre de Dan-yong. El niño ya es el rey."),
                ("Unos ministros ancianos y leales ayudan a Danjong. Uno de ellos es [Kim Jongseo].", ["D04", "D17"],
                 ["officials:bow", "who:minister|||@kim|hall"], False,
                 "Unos ministros ancianos y leales ayudan a Dan-yong. Uno de ellos es Kim Yong-so."),
                ("Si el tío Suyang quiere el poder, [Kim Jongseo estorba].", ["D04"], ["duo:uncle|minister|@uncle|@kim|hall"], False,
                 "Si el tío Suyang quiere el poder, Kim Yong-so estorba."),
                ("Una noche de 1453, el tío Suyang llega a [la casa de Kim].", ["D04"], ["year:1453", "who:uncle||||gate"], False,
                 "Una noche de mil cuatrocientos cincuenta y tres, el tío Suyang llega a la casa de Kim."),
                ("Suyang dice que trae una petición secreta. Los demás [deben apartarse].", ["D18"], ["duo:uncle|minister|||gate", "officials:stand"], False),
                ("Entonces, Suyang le da al ministro Kim [una carta].", ["D05"], ["duo:uncle|minister|||gate|letter"], False),
                ("Kim baja la cabeza para leer la carta. Un sirviente de Suyang levanta [una maza de hierro] y…", ["D04", "D05", "D18"], ["mace"], False,
                 "Kim baja la cabeza para leer la carta. Un sirviente de Suyang levanta una maza de hierro y"),
            ],
        ),
    },
)
