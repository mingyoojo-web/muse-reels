# Historia real: Corea - Arco 2 "El príncipe Sado", español. Escrito en español, no traducido del inglés.
# Cada línea: (subtítulo, hechos, escenas, gancho grande?, texto para la voz si es distinto)
# Hechos: S## = tabla de hechos de Sado ("사도세자 사실표"), SM## = película (hoja de plan).

SERIES = "Historia real: Corea"
VOICE = dict(voice='ef_dora', lang='es-419', speed=0.9, max_seconds=72.0,
             pause={'.': 0.42, '?': 0.5, '!': 0.45, ':': 0.3, ';': 0.32, '…': 0.4})   # lento, pausa real en cada signo

UI = dict(
    violence='full',  # 'mild' = no blood or falling, for reach-sensitive posts
    label='{series} · EP {n}', file='{series} Ep {n}', zip='Ep {n} cortes ES', zipdir='Ep {n} cortes ES',
    cut_header='{series} Ep {n}: lista de cortes (sin subtítulos, 30fps, 1080x1920)', sec='s',
    endcard_note='Tarjeta final: próximo episodio',
    sfx_file='efectos.wav', sfx_note='efectos.wav: solo efectos de sonido (hechos con código)',
    voice_file='narración.wav', voice_note='narración.wav: solo la voz (Kokoro TTS)', list_file='lista de cortes.txt',
    next='PRÓXIMO EPISODIO', nodes=['SEÚL', 'TOKIO', 'NUEVA YORK'], stamp='SECRETO', numbers=['MUERTOS', 'QUEMADAS', '', ''],
    watch='MÍRALA',
)

EPISODES = {
    # Arco "El príncipe Sado", 5 episodios (siglo XVIII: no hay fotos, solo siluetas).
    # EP1 se corta a media frase cuando el rey señala el arcón de arroz.
    # Papeles fijos: Yeongjo = el rey de Corea, Sado = el príncipe, hijo del rey.
    1: dict(
        title="La orden del rey",
        next=("EP 2", "Ocho días"),
        cut=dict(trim=0.15, black=0.9),
        lines=[
            ("Corea, 1762. Un rey le ordena a su propio hijo [que muera].", ["S01", "S02"], ["palace:order"], True,
             "Corea, mil setecientos sesenta y dos. Un rey le ordena a su propio hijo que muera."),
            ("El rey se llama [Yeongjo]. El hijo es [el príncipe Sado], de 27 años.", ["S02", "S03", "S04"],
             ["palace:court|YEONGJO~EL REY|SADO~EL PRÍNCIPE"], False,
             "El rey se llama Yong-yo. El hijo es el príncipe Sado, de veintisiete años."),
            ("Sado no es solo el heredero: lleva [13 años] ayudando a gobernar Corea.", ["S05"], ["year:13|AÑOS"], False,
             "Sado no es solo el heredero: lleva trece años ayudando a gobernar Corea."),
            ("Es un día de calor terrible. Sado se arrodilla e [intenta obedecer].", ["S06", "S07"], ["palace:order||SADO~EL PRÍNCIPE"], False,
             "Es un día de calor terrible. Sado se arrodilla, e intenta obedecer."),
            ("Pero los maestros de Sado [detienen al príncipe].", ["S07"], ["palace:stop"], False),
            ("Un funcionario golpea la frente contra el suelo, [hasta sangrar].", ["S07"], ["palace:bleed"], False),
            ("El hijo de Sado, de unos diez años, le suplica al rey: [«¡Salve a mi padre!»].", ["S08", "S09"],
             ["palace:boy||EL HIJO DE SADO~UNOS 10 AÑOS"], False,
             "El hijo de Sado, de unos diez años, le suplica al rey: ¡Salve a mi padre!"),
            ("El rey ordena que [se lleven al niño].", ["S08"], ["palace:drag"], False),
            ("¿Y quién avisó al rey de que Sado era peligroso? [La propia madre de Sado].", ["S10"],
             ["screen:LA MADRE DE SADO|EL REY"], False),
            ("Entonces, alguien trae [un arcón de madera para guardar arroz].", ["S11"], ["palace:chest"], False),
            ("Y el rey Yeongjo le ordena al príncipe Sado que…", ["S11"], ["palace:point|EL REY|SADO~EL PRÍNCIPE"], False,
             "Y el rey Yong-yo le ordena al príncipe Sado que"),
        ],
    ),
}
