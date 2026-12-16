# True Story: Korea - Arc 2 "Crown Prince Sado", English. For viewers who know nothing about Korean history.
# Each line: (caption, fact ids, scenes, big hook?, narration if different from the caption)
# Fact ids: S## = Sado fact table (sheet tab "사도세자 사실표"), SM## = film (plan sheet).
# Arc plan (5 episodes, 기승전결 each): sheet tab "인물 회차표".

SERIES = "True Story: Korea"
VOICE = dict(voice='af_heart', lang='en-us', speed=1.1, max_seconds=57.0)

UI = dict(
    violence='full',  # 'mild' = no blood or falling, for reach-sensitive posts
    label='{series} · EP {n}', file='{series} Ep {n}', zip='Ep {n} cut files EN', zipdir='Ep {n} cuts EN',
    cut_header='{series} Ep {n} cut list (no captions, 30fps, 1080x1920)', sec='s', endcard_note='End card: next episode',
    sfx_file='sfx.wav', sfx_note='sfx.wav: sound effects only (made in code)',
    voice_file='narration.wav', voice_note='narration.wav: narration only (Kokoro TTS)', list_file='cut list.txt',
    next='NEXT EPISODE', nodes=['SEOUL', 'TOKYO', 'NEW YORK'], stamp='TOP SECRET', numbers=['KILLED', 'BURNED', '', ''],
    watch='WATCH IT',
)

EPISODES = {
    # Arc "Crown Prince Sado", 5 episodes (18th century: no photos exist, silhouettes only).
    # EP1 stops mid-sentence the moment the king points at the rice chest.
    1: dict(
        title="The King's Order",
        next=("EP 2", "Eight Days"),
        cut=dict(trim=0.15, black=0.9),
        lines=[
            ("1762. A king summons his own son, and [orders him to die].", ["S01", "S02"], ["palace:order"], True,
             "Seventeen sixty-two. A king summons his own son, and orders him to die."),
            ("The king is [Yeongjo], of Korea. The son is [Crown Prince Sado], 27.", ["S02", "S03", "S04"],
             ["palace:court|KING YEONGJO|PRINCE SADO~HIS SON, 27"], False,
             "The king is Yung-joh, of Korea. The son is Crown Prince Sah-doh, twenty-seven."),
            ("Sado isn't just the heir. He's helped run the country for [13 years].", ["S05"], ["year:13|YEARS"], False,
             "Sah-doh isn't just the heir. He's helped run the country for thirteen years."),
            ("It's a burning summer day. Sado kneels, and [tries to obey].", ["S06", "S07"], ["palace:order||PRINCE SADO"], False,
             "It's a burning summer day. Sah-doh kneels, and tries to obey."),
            ("But his own tutors [stop him] and hold him back.", ["S07"], ["palace:stop"], False),
            ("One official beats his head on the ground until [it bleeds].", ["S07"], ["palace:bleed"], False,
             "One official beats his head on the ground until it bleeds."),
            ("Then Sado's son, about ten years old, begs: [spare my father].", ["S08", "S09"], ["palace:boy||SADO'S SON~ABOUT 10"], False,
             "Then Sah-doh's son, about ten years old, begs: spare my father."),
            ("The king has the boy [taken away].", ["S08"], ["palace:drag"], False),
            ("And who warned the king that Sado was dangerous? [Sado's own mother].", ["S10"], ["screen:SADO'S MOTHER|THE KING"], False,
             "And who warned the king that Sah-doh was dangerous? Sah-doh's own mother."),
            ("Now, someone brings in [a wooden rice chest].", ["S11"], ["palace:chest"], False),
            ("And the king orders his own son to—", ["S11"], ["palace:point||PRINCE SADO"], False,
             "And the king orders his own son to"),
        ],
    ),
}
