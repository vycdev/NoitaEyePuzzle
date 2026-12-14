"""Public inputs, physical replay and menu for W726. Run from repository root."""
from pathlib import Path
import itertools
import json
import re
import sys

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / 'W721'))
import w721lib as w

OUT = Path('results/work/W726')
GROUPS = {'A': tuple(range(1, 6)), 'B': tuple(range(6, 18)), 'H': tuple(range(1, 19))}
GROUPS.update({k+'R': v+(19, 20) for k,v in list(GROUPS.items())})
DROP = [x for n in (1, 2) for x in itertools.combinations(GROUPS['H'], n)]
MODES = ('C','T')


def dump(name, data):
    path = OUT/name
    body = json.dumps(data, sort_keys=True, indent=1)
    if len(body)>=2**20-1:
        body = json.dumps(data, sort_keys=True, separators=(',',':'))
    assert len(body)<2**20-1
    path.write_text(body+'\n')


def decks():
    d = json.loads(Path('results/work/W671/deck.json').read_text())
    p = 2147483647
    states = [234899046*pow(16807, i, p)%p for i in range(1,84)]
    js = [(2*i*s+p)//(2*p) for i,s in zip(range(82,-1,-1),states)]
    assert states[:-1] == d['raw_draws'] and js[:-1] == d['j']
    assert [states[i] for i in (8,81,82)] == [1465118639,278659395,1914101305]
    decks = w.decks()
    for n,key in [(9,'D9'),(82,'D')]:
        # Trace the source of each final card backwards, not by shuffling a deck.
        def origin(i):
            for h in reversed(range(n)):
                a,b = 82-h,js[h]
                i = b if i == a else a if i == b else i
            return i
        assert list(map(origin,range(83))) == decks[key]
        assert decks[key][74:] == d['c0_by_id']
    assert d['deck'] == decks['D']
    return decks


def atlas():
    at = {int(k[1:]):v for k,v in w.atlas_pairs().items()}
    note = Path('notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').read_text()
    pat = r'^\| P(\d+) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|'
    independent = {}
    for i,a,s,t,b,u,v,off,n in re.findall(pat,note,re.M):
        s,t,u,v,off,n = map(int,(s,t,u,v,off,n))
        assert n == t-s == v-u and off == u-s
        independent[int(i)] = [((w.SHORT.index(a),j+1),(w.SHORT.index(b),j+off+1))
                               for j in range(s,t)]
    assert at == independent and sorted(at) == list(GROUPS['H'])
    at[19], at[20] = w.RUN4, w.RUN13
    for i,(a,b) in enumerate([(29,32),(37,49)],19):
        assert at[i] == [((0,c),(1,c)) for c in range(a,b+1)]
    return at


def eye():
    m = w.load_messages()
    assert m == w.load_trigrams() and sum(map(len,m)) == 1036
    assert [row[0] for row in m] == decks()['D'][74:]
    assert all(row[1:3] == [66,5] for row in m)
    assert all(x != y for row in m for x,y in zip(row[1:], row[2:]))
    for g,length in [([0,1,2],24),([6,7,8],20)]:
        assert len({tuple(m[i][1:length+1]) for i in g}) == 1
        assert len({m[i][length+1] for i in g}) > 1
    for i,pairs in atlas().items():
        a,b = zip(*[(m[p][c],m[q][u]) for (p,c),(q,u) in pairs])
        assert len(set(a)) == len(set(b)) == len(set(zip(a,b)))
        if i >= 19:
            assert a == b
    return m


def start(rule):
    return w.start_of(*rule)


def forward(deck, rule, ranks, frames):
    return [(w.enc_sd(deck,rr,start(rule),head) if rule[0]=='SD'
             else w.enc_machine(deck,rr,rule[1],head)) for rr,head in zip(ranks,frames)]


def separate(deck, rule, m):
    """SD by coordinate comparison; M by a barred glyph plus a circular buffer."""
    result = []
    inv = {card:r for r,card in enumerate(deck)}
    for row in m:
        barred = 5 if start(rule)==3 else deck[0]
        tail = [deck[0] if a == barred else a for a in deck[1:]]
        head = 0
        out = []
        for x in row[start(rule):]:
            assert x != barred
            if rule[0]=='SD':
                y = inv[x] - (inv[barred] < inv[x])
            else:
                j = tail.index(x)
                y = (j-head)%82
                tail[j] = barred
                if rule[1].endswith('U1'):
                    head = (j+1)%82
            out.append(y)
            barred = x
        result.append(out)
    return result


def checked(deck, rule, m):
    ranks,bad = w.y_streams(deck,m,rule)
    if any(b is not None for b in bad):
        raise ValueError(f'barred {bad}')
    assert ranks == separate(deck,rule,m)
    assert forward(deck,rule,ranks,[row[:start(rule)] for row in m]) == m
    return ranks


def traces(m, dd=None):
    if dd is None:
        dd = decks()
    for name,deck in dd.items():
        for rule in w.YRULES:
            yield '.'.join((name,*rule)),start(rule),checked(deck,rule,m)


def heads():
    return w.random_head_decks(decks()['D'],99,726)


def menu():
    for k,g in GROUPS.items():
        yield k,g,range(35)
    for drop in DROP:
        yield '-'.join(map(str,('',*drop))),tuple(j for j in GROUPS['HR'] if j not in drop),range(1,5)
