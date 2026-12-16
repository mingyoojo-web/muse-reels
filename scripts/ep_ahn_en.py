# True Story: Korea - Arc 1 "Ahn Jung-geun", English. For viewers who know nothing about Korean history.
# Each line: (caption, fact ids, scenes, big hook?, narration if different from the caption)
# Fact ids: A## = Ahn Jung-geun fact table, M## = film table (plan sheet).
# Arc plan (5 episodes, 기승전결 each): sheet tab "인물 회차표". EP4-5 are planned there, not scripted yet.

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
    # Arc "Ahn Jung-geun", 5 episodes. Each one: setup / build-up / twist / payoff + cliffhanger.
    # EP1 stops mid-sentence (hard cut to black) the moment he raises the pistol.
    1: dict(
        title="9:30 A.M., Harbin Station",
        next=("EP 2", "The Shot"),
        cut=dict(trim=0.15, black=0.9),
        lines=[
            ("1909. A Korean man waits at a train station, with a [pistol in his coat].", ["A01", "A36"], ["station:wait"], True,
             "Nineteen oh-nine. A Korean man waits at a train station, with a pistol in his coat."),
            ("His name is [Ahn Jung-geun]. He is 30.", ["A05", "A06"], ["photo:ahn|AHN JUNG-GEUN|1879 – 1910"], False,
             "His name is Ahn Joong-gun. He is thirty."),
            ("He's here to kill one man: [Itō Hirobumi], who put Korea under [Japan's control].", ["A02", "A03"],
             ["photo:ito|ITŌ HIROBUMI|1841 – 1909"], False,
             "He's here to kill one man: Ito Hee-roh-boo-mee, who put Korea under Japan's control."),
            ("[October 26]. Harbin Station, China.", ["A01"], ["year:1909|OCTOBER 26 · HARBIN"], False,
             "October twenty-sixth. Harbin Station, China."),
            ("9 a.m. Itō's train pulls in. He's here to meet [Russia's finance minister].", ["A01", "A15"], ["station:arrive"], False,
             "Nine a.m. Ito's train pulls in. He's here to meet Russia's finance minister."),
            ("But Ahn has a problem: he isn't sure [what Itō looks like].", ["A17"], ["station:hats"], False,
             "But Ahn has a problem: he isn't sure what Ito looks like."),
            ("Two comrades were waiting for Itō at [another station].", ["A14"], ["route:wait|CAIJIAGOU|HARBIN"], False,
             "Two comrades were waiting for Ito at another station."),
            ("That plan failed. Ahn doesn't know. [It's all on him] now.", ["A16"], ["route:fail|CAIJIAGOU|HARBIN"], False),
            ("[9:30]. Itō walks past a [Russian honor guard].", ["A01"], ["station:guard"], False,
             "Nine thirty. Ito walks past a Russian honor guard."),
            ("Ahn spots a small old man with a [white beard]. Is that him?", ["A18", "A17"], ["station:spot"], False),
            ("He steps out of the crowd, raises his pistol, and—", ["A01"], ["shot:aim"], False,
             "He steps out of the crowd, raises his pistol, and"),
        ],
    ),
    2: dict(
        title="The Shot",
        next=("EP 3", "The Blood Pact"),
        lines=[
            ("Harbin, 1909. The pistol fires. [Three bullets] hit the old man.", ["A01", "A18"], ["shot"], True,
             "Harbin, nineteen oh-nine. The pistol fires. Three bullets hit the old man."),
            ("But was it really [Itō]? Ahn wasn't sure.", ["A17"], ["station:spot"], False,
             "But was it really Ito? Ahn wasn't sure."),
            ("So he turned and fired at the [Japanese officials] behind him.", ["A19"], ["shot:more"], False),
            ("[Three more men] went down: a consul, a secretary and a railway director.", ["A19"], ["shot:after"], False),
            ("Ahn didn't run. He shouted ['Korea, hurrah!'] in Russian.", ["A05"], ["arrest"], False,
             "Ahn didn't run. He shouted, Korea, hurrah! in Russian."),
            ("Russian soldiers [seized him] on the spot.", ["A05", "A37"], ["boots"], False),
            ("Strangely, one of the men he shot, Tanaka, later called Ahn [the finest man he'd ever met].", ["A33"],
             ["photo:ahn|AHN JUNG-GEUN|1879 – 1910"], False),
            ("And the old man? It was Itō. He died [about half an hour later].", ["A20", "A01"], ["telegraph:red"], False,
             "And the old man? It was Ito. He died about half an hour later."),
            ("His reported last words: ['He is a fool!']", ["A04"], ["photo:ito|ITŌ HIROBUMI|1841 – 1909"], False),
            ("But look at Ahn's left hand. [One fingertip] is missing.", ["A10", "A34"], ["handprint"], False),
            ("He cut it off himself, months before [Harbin].", ["A10"], ["blood_flag:inn"], False),
        ],
    ),
    3: dict(
        title="The Blood Pact",
        next=("EP 4", "15 Reasons"),
        lines=[
            ("Early 1909. Ahn and 11 other men cut off [their own fingertips].", ["A10", "A22"], ["blood_flag:inn|oath"], True,
             "Early nineteen oh-nine. Ahn and eleven other men cut off their own fingertips."),
            ("They met in secret at [an inn] in a Russian village, near Korea's border.", ["A22"], ["year:1909|EARLY 1909 · RUSSIA"], False),
            ("One by one, they cut off the tip of their [left ring finger].", ["A10", "A23"], ["blood_flag:inn"], False),
            ("With the blood, they wrote ['Korean Independence'] on a flag.", ["A10", "A23"], ["blood_flag:inn"], False),
            ("They swore an oath. Ahn's target: [Itō Hirobumi].", ["A21"], ["stamp:TARGET|ITŌ HIROBUMI"], False,
             "They swore an oath. Ahn's target: Ito Hee-roh-boo-mee."),
            ("If they failed within [three years], they swore to die.", ["A21"], ["year:3|YEARS"], False),
            ("In prison, he would sign his calligraphy with that hand, [one finger short].", ["A34", "A32"], ["handprint"], False),
            ("That September, a newspaper said [Itō was coming] to Manchuria.", ["A14"], ["press:ITŌ IS COMING|大東共報"], False,
             "That September, a newspaper said Ito was coming to Manchuria."),
            ("Ahn [volunteered] to go himself.", ["A38"], ["route:go|VLADIVOSTOK|HARBIN"], False),
            ("On October 26, at Harbin Station, [he kept his oath].", ["A01"], ["shot"], False,
             "On October twenty-sixth, at Harbin Station, he kept his oath."),
            ("Then Japan questioned him. He gave [15 reasons] Itō had to die.", ["A26"], ["typewriter:15 REASONS"], False,
             "Then Japan questioned him. He gave fifteen reasons Ito had to die."),
        ],
    ),
}
