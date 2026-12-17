import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrate
from ep_sado3 import EN, ES
lang = sys.argv[1]
ep = EN if lang == 'en' else ES
lines = [(l[0], l[1], [], l[3]) + ((l[4],) if len(l) > 4 else ()) for l in ep['lines']]
man = narrate.narrate(3, {3: dict(lines=lines)}, ep['voice'], f'out3_{lang}')
print(lang, round(man['total'], 1), man['speed'])
