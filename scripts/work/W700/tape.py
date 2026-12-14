"""W700 primary. Run with python3 -B scripts/work/W700/tape.py from the root."""
import ast
import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W672'))
from literal import PM, PANELS, NAMES, C0, HEAD, data, digest, inv

OUT = ROOT / 'results/work/W700'
GEN = ROOT / 'generated/work_W700'
OUT.mkdir(exist_ok=True, parents=True)
GEN.mkdir(exist_ok=True, parents=True)
DEAL = ROOT / 'results/work/W671/deck.json'
KEYWORD = ROOT / 'scripts/tier1_game_seeded_keyword_autokey.py'
BOOKS = [ROOT / ('data/reference_texts/kalevala_' + name + '.txt')
         for name in ('english_pg5186', 'finnish_pg7000')]
LETTERS = [HEAD[:26], HEAD[:-1]]
ALPHA = {lang + side: s for lang, base in zip(('EN', 'FI'), LETTERS)
         for side, s in (('first', ' '+base), ('last', base+' '))}
I = tuple(range(83))
record = json.loads(DEAL.read_bytes())
T = tuple(zip(range(82, 0, -1), record['j']))
D = tuple(record['deck'])


def canon():
    nodes = {a.targets[0].id: a.value for a in ast.parse(KEYWORD.read_text()).body
             if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Name)}
    assert ast.unparse(nodes['CANON82']) == "''.join(sorted(INVENTORY82))"
    s = ''.join(sorted(ast.literal_eval(nodes['INVENTORY82'])))
    assert len(set(s)) == len(s) == 82
    return s


def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False,
                                      separators=(',', ':')) + '\n')


def books():
    return [re.sub('[^' + base + ']+', ' ', path.read_text().upper())
            for base, path in zip(LETTERS, BOOKS)]


def check_deal():
    # W672 integer port and a Schrage/remainder port maintaining label positions.
    rng = PM()
    s, p = 234899046, 2147483647
    assert (record['initial_state'], record['p'], record['multiplier']) == (s,p,16807)
    assert len(T) == len(record['raw_draws']) == len(record['j']) == 82
    assert list(D) == PM().shuffle()
    pos = list(I)
    for t, (i, j) in enumerate(T):
        s = 16807*(s % 127773) - 2836*(s // 127773)
        if s <= 0:
            s += p
        a, b = divmod(i*s, p)
        assert j == a + (2*b > p) == rng.draw(i)
        assert s == rng.state == record['raw_draws'][t]
        pos = [i if old == j else j if old == i else old for old in pos]
        if t == 8:
            assert s == 1465118639
            partial = inv(pos)
            assert partial[74:] == C0
    assert s == record['state_after_shuffle'] == 278659395
    assert inv(pos) == list(D) and record['c0_by_id'] == list(D[74:]) == C0
    return partial


def from_csv():
    # Independent route multiplying individual digits rather than parsing value.
    rows = {name: [] for name in NAMES}
    with (ROOT / 'data/derived/trigrams.csv').open() as f:
        for line in csv.DictReader(f):
            v = rows[line['message']]
            assert len(v) == int(line['index'])
            a,b,c = map(int, line['digits_base5'])
            v.append((a*5+b)*5+c)
            assert v[-1] == int(line['value']) < 83
    return [rows[n] for n in NAMES]


class Rule(NamedTuple):
    frame: int
    preload: bool
    origin: int
    step: int
    complement: bool
    restart: bool
    first: bool

    def tag(self):
        return '-'.join(('c'+str(self.frame), 'frame' if self.preload else 'D',
                         ('F' if self.step == 1 else 'B')+str(self.origin),
                         '83mr' if self.complement else 'r',
                         'reset' if self.restart else 'carry',
                         'first' if self.first else 'last'))

    def display82(self):
        return (self.origin, self.step, self.complement, self.restart, self.first) == (0,1,0,0,0)


def menu():
    bit = (False, True)
    for f,h,(t,d),x,b,g in itertools.product((1,3),bit,((0,1),(9,1),(81,-1),(8,-1)),bit,bit,bit):
        yield Rule(f,h,t,d,x,b,g)


def physical(rule, wire, deck=D, tape=T, events=None):
    """Inverse. Yield (rank, cursor for next event, full post-deck), stop on zero."""
    cards = list(deck)
    if rule.preload:
        i = cards.index(wire[rule.frame-1])
        cards[0],cards[i] = cards[i],cards[0]
    t = rule.origin
    for glyph in wire[rule.frame:]:
        r = cards.index(glyph)
        if not r:
            return
        n = 83-r if rule.complement else r
        if rule.first:
            cards[0],cards[r] = cards[r],cards[0]
        if events is not None:
            events['wrap'] += int(not 0 <= t + rule.step*n < len(tape))
            events['turn'] += int(n == len(tape))
        for _ in range(n):
            i,j = tape[t]
            t = (t + rule.step) % len(tape)
            if events is not None:
                events['self'] += i == j
            if rule.first and (not i or not j):
                if events is not None:
                    events['skipped'] += 1
            else:
                cards[i],cards[j] = cards[j],cards[i]
        if not rule.first:
            k = cards.index(glyph)
            if events is not None:
                events['displaced'] += k != r
                events['already_zero'] += not k
            cards[0],cards[k] = cards[k],cards[0]
        assert cards[0] == glyph
        if rule.restart:
            t = rule.origin
        yield r,t,tuple(cards)


@lru_cache(None)
def prefixes(step, first):
    # Gather maps on two turns. P[a]^-1 P[b] maps a slot after b
    # instructions back to the slot occupied after a.
    prefix = [I]
    for i,j in (T if step > 0 else T[::-1])*2:
        if first and 0 in (i,j):
            prefix.append(prefix[-1])
        else:
            p = prefix[-1]
            prefix.append(tuple(p[j] if x == i else p[i] if x == j else p[x] for x in I))
    return prefix


@lru_cache(None)
def action(step, first, t, n, r):
    # Position image, not a gather. Include the hold as another permutation.
    p = prefixes(step, first)
    a = t if step == 1 else 81-t
    after = inv(p[a+n])
    image = [after[s] for s in p[a]]
    if first:
        image[0],image[r] = image[r],image[0]
    else:
        z = image.index(0)
        image[z],image[r] = image[r],image[z]
    assert image[r] == 0
    return bytes(image)


def composed(rule, prefix, symbols, encrypt, check=False):
    """Independent forward / inverse with position images. No physical swaps."""
    positions = bytes(D.index(c) for c in I)
    if rule.preload:
        z = positions[prefix[-1]]
        positions = bytes(z if x == 0 else 0 if x == z else x for x in positions)
    stream = rule.origin
    for x in symbols:
        r = x if encrypt else positions[x]
        if not r:
            assert not encrypt
            return
        emitted = positions.index(r)
        length = (r, 83-r)[rule.complement]
        positions = positions.translate(action(rule.step, rule.first, stream, length, r)
                                        +bytes(range(83,256)))
        if not rule.restart:
            stream = (stream+rule.step*length)%82
        yield (emitted if encrypt else r),stream,tuple(inv(positions)) if check else None


def encode(rule, prefix, ranks):
    return list(prefix)+[s[0] for s in composed(rule,prefix,ranks,True)]


def audit(rule, line, events=None):
    trail = list(physical(rule,line,events=events))
    assert trail == list(composed(rule,line[:rule.frame],line[rule.frame:],False,True))
    ranks = [r for r,_,_ in trail]
    assert encode(rule,line[:rule.frame],ranks) == line[:rule.frame+len(ranks)]
    return ranks


def controls():
    randomizer = random.Random(700)
    texts = books()
    count = Counter()
    for rule in menu():
        prefix = [50,66,5][:rule.frame]
        for name,alphabet in ALPHA.items():
            src = texts[int(name.startswith('FI'))]
            t = randomizer.randrange(len(src)-151+1)
            passage = src[t:t+151]
            ranks = [alphabet.index(c)+1 for c in passage]
            wire = encode(rule,prefix,ranks)
            assert audit(rule,wire,count) == ranks
            assert ''.join(alphabet[x-1] for x in ranks) == passage
            assert all(a!=b for a,b in zip(wire[rule.frame:],wire[rule.frame+1:]))
            count['prose_'+name] += 1
        # 82 repeats force full turns, even at a restart. Exercise every reader.
        turn = 1 if rule.complement else 82
        ranks = [turn]*5 + list(range(1,83))*2 + [17]*100
        wire = encode(rule,prefix,ranks)
        assert audit(rule,wire,count) == ranks
        for n in (1,5,45,103,269):
            bad = wire[:rule.frame+n]
            assert audit(rule,bad+[bad[-1],11]) == ranks[:n]
            count['illegal_double'] += 1
        forbidden = prefix[-1] if rule.preload else D[0]
        assert audit(rule,prefix+[forbidden]) == []
        count['initial_zero'] += 1
        count['mixed'] += 1
    assert all(count[k] for k in ('wrap','turn','self','displaced','already_zero','skipped'))
    return dict(count)


def failure(ranks, f, size):
    return next((i for i,r in enumerate(ranks,f) if r > size), None)


def support(ranks, f):
    seen = set()
    for i,x in enumerate(ranks,f):
        seen.add(x)
        if len(seen) == 38:
            return i
    return None


def main():
    start = time.perf_counter()
    partial = check_deal()
    display = canon()
    counts = controls()
    print('Controls',counts,flush=True)
    mid = time.perf_counter()
    wires = data()
    lines = from_csv()
    assert wires == lines and [line[0] for line in lines] == partial[74:]
    results, readings = [], []
    paths = defaultdict(list)
    unique = defaultdict(list)
    for rule in menu():
        f = rule.frame
        packet = []
        rows = []
        for panel,line,other in zip(PANELS,wires,lines):
            ranks = audit(rule,line)
            packet.append(bytes(ranks))
            length = len(ranks)
            zero = f+length if f+length != len(line) else None
            if zero is None:
                for name,ab in list(ALPHA.items()) + ([('CANON82',display)] if rule.display82() else []):
                    if max(ranks) <= len(ab):
                        s = ''.join(ab[r-1] for r in ranks)
                        assert encode(rule,other[:f],[ab.index(c)+1 for c in s]) == line
                        readings.append([rule.tag(),panel,name,s])
            unique[panel,f,bytes(ranks)].append(rule.tag())
            rows.append([panel,length,len(set(ranks)),max(ranks,default=0),zero,support(ranks,f),
                         failure(ranks,f,27),failure(ranks,f,30)])
        paths[f,tuple(packet)].append(rule.tag())
        results.append(dict(rule=rule.tag(),support=len(set(b''.join(packet))),panels=rows))
    assert len(results) == 128
    report = dict(inputs=[digest(x) for x in [DEAL,KEYWORD,*BOOKS,ROOT/'data/derived/messages.json',
                  ROOT/'data/derived/trigrams.csv']],alphabet=display,controls=counts,
                  columns=['panel','decoded','distinct','max','zero','38th','first>27','first>30'],
                  packet_classes=len(paths),panel_classes=len(unique),
                  packet_aliases=[v for v in paths.values() if len(v)>1],
                  panel_aliases=[[k[0],v] for k,v in unique.items() if len(v)>1],
                  rows=results,readings=readings,
                  seconds=[mid-start,time.perf_counter()-mid])
    save('primary.json',report)
    for tag,panel,ab,s in readings:
        print(tag,panel,ab,'|'+s+'|')
    print('rows,classes,unique,displays,time',len(results),len(paths),len(unique),len(readings),report['seconds'])


if __name__ == '__main__':
    main()
