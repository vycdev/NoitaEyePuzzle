print('ENTRY850_WORD_ORACLE', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools
from schema850 import entry, Meter, read, write, ROOT
entry(); z = Meter(); models = read(ROOT/'TABLES.json', z)


def transform(m, word):
    z.path(len(word))
    q = m['reset']; output = []
    for a in word:
        output.append(m['pi'][q][a]); q = m['delta'][q][a]
    return output


answers = []; total_words = 0
for m in models:
    if m['native']:
        continue
    # Own reachability solely for the PROVED |R| witness bound, no A/B input.
    states = {(m['reset'], m['reset'])}; old = set()
    while old != states:
        old = states.copy()
        for q, r in old:
            for a in range(m['A']):
                z.add('visits'); z.add('transitions', 2); z.add('labels', 4)
                b = m['pi'][q][a]
                states.add((m['delta'][q][a], m['delta'][r][b]))
    bound = len(states); witness = None; nwords = 0; disagreements = 0
    for length in range(bound+1):
        for word in itertools.product(range(m['A']), repeat=length):
            twice = transform(m, transform(m, word)); nwords += 1
            z.add('rows')
            if twice != list(word):
                disagreements += 1
                if witness is None:
                    witness = list(word)
    total_words += nwords
    answers.append(dict(model=m['id'], bound=bound, words=nwords, disagreements=disagreements,
                        verdict='YES' if witness is None else 'NO', witness=witness))
write(ROOT/'generated/oracle.json', dict(answers=answers, words=total_words), z)
write(ROOT/'generated/oracle_meter.json', z.n, Meter())
