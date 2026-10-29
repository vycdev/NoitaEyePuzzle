"""Step141 independent TC/BE rebuild. No imports from historical generators.

The baseline source algorithm was clarified using the published step76 adapter;
TC and BE are implemented from their written protocols. Mulberry32 is a port of
the disclosed historical RNG, not an independent random-number algorithm.
"""
import hashlib
import json
import re
from pathlib import Path

N = 83
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
OPEN = [24, 24, 24, 5, 9, 5, 20, 20, 20]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
C = .015673386
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

def compact(x):
    return json.dumps(x, separators=(',', ':'), ensure_ascii=False).encode()

def digest(x):
    return hashlib.sha256(compact(x)).hexdigest()

class RNG:
    def __init__(self, seed):
        self.state = seed & 0xffffffff

    def below(self, n):
        assert n > 0
        self.state = (self.state + 0x6d2b79f5) & 0xffffffff
        v = self.state
        v = ((v ^ (v >> 15)) * (v | 1)) & 0xffffffff
        v ^= (v + ((v ^ (v >> 7)) * (v | 61) & 0xffffffff)) & 0xffffffff
        return ((v ^ (v >> 14)) & 0xffffffff) * n // (1 << 32)

    def shuffle(self, values):
        a = list(values)
        for i in range(len(a)-1, 0, -1):
            j = self.below(i+1)
            a[i], a[j] = a[j], a[i]
        return a

def stream(*parts):
    return RNG(int.from_bytes(hashlib.sha256(compact(list(parts))).digest()[:4], 'little'))

def lcp(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))

def opening_ok(messages):
    return [lcp(messages[i], messages[j]) for i in range(9) for j in range(i+1, 9)] == PREFIX

def matrix():
    m = [[10000 if i == j else 0 for j in range(9)] for i in range(9)]
    k = 0
    for i in range(9):
        for j in range(i+1, 9):
            m[i][j] = m[j][i] = PREFIX[k]
            k += 1
    return m

PAIR = matrix()

def split_groups(members, t):
    groups = []
    for i in members:
        if not any(i in g for g in groups):
            groups.append([j for j in members if PAIR[i][j] > t])
    return groups

def fork_tree():
    result = []
    for t in sorted(set(PREFIX)):
        seen = set()
        for i in range(9):
            if i in seen:
                continue
            parent = [j for j in range(9) if PAIR[i][j] >= t]
            seen.update(parent)
            children = split_groups(parent, t)
            if len(children) > 1:
                result.append((t, parent, children))
    return result

FORKS = fork_tree()

def normalize(text, language):
    start = re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n', text, re.I)
    if start:
        text = text[start.end():]
    end = re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG', text, re.I)
    if end:
        text = text[:end.start()]
    return re.sub('[^A-Z]+' if language == 'en' else '[^A-ZÄÖÅ]+', ' ', text.upper()).strip()

def load_books(specs):
    books = []
    for s in specs:
        raw = Path(s['resolved']).read_bytes()
        assert len(raw) == s['bytes'] and hashlib.sha256(raw).hexdigest() == s['sha256']
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if s['language'] == 'en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
        text = normalize(raw.decode('utf8'), s['language'])
        books.append(dict(s, text=text, alphabet=alphabet))
    return books

def baseline(trial, books):
    book = books[trial % 9]
    alphabet, text = book['alphabet'], book['text']
    A = len(alphabet)
    r = RNG(202610292314 + 300000000 + trial * 107)
    start = r.below(len(text)-400)
    base = [alphabet.index(x) for x in text[start:start+400]]
    pt = [base[:n] for n in LENGTHS]
    for t in range(25):
        seen = set()
        for i in range(9):
            if i in seen:
                continue
            parent = [j for j in range(9) if PAIR[i][j] >= t]
            seen.update(parent)
            children = split_groups(parent, t)
            if len(children) > 1:
                values = r.shuffle(range(A))[:len(children)]
                for g, a in zip(children, values):
                    for j in g:
                        pt[j][t] = a
            elif len(parent) > 1:
                a = pt[parent[0]][t]
                for j in parent:
                    pt[j][t] = a
    for i in range(9):
        for t in range(OPEN[i]+1, LENGTHS[i]):
            if r.below(100) < 12:
                a = r.below(A-1)
                pt[i][t] = a + (a >= pt[i][t])
    # Exact frozen optional/forced copied-motif streams, including discarded
    # optional positions in bodies 1 and 2. These draws are not rejection draws.
    r = RNG(202610290103 + 500000000 + trial * 137)
    force = RNG(202610290201 + 700000000 + trial * 151)
    original = 24 + r.below(17)
    source = r.below(len(text)-original)
    length = min(original, 30)
    tokens = [alphabet.index(x) for x in text[source:source+length]]
    events = []
    optional = 0
    for i in range(9):
        if r.below(1000000) < 600000:
            optional += 1
            at = OPEN[i]+1+r.below(LENGTHS[i]-OPEN[i]-original)
            if i not in (1, 2):
                events.append(dict(phrase=0, body=i, at=at, source=source, tokens=tokens))
    for i, gap in [(1, 30), (2, 35)]:
        lo, hi = OPEN[i]+1, LENGTHS[i]-length-gap
        at = lo + force.below(hi-lo+1)
        for t in (at, at+gap):
            events.append(dict(phrase=0, body=i, at=t, source=source, tokens=tokens))
    for e in events:
        pt[e['body']][e['at']:e['at']+length] = tokens
    assert opening_ok(pt)
    return dict(pt=pt, events=events, optional_count=optional,
                book=dict(id=book['book'], language=book['language'], start=start), alphabet=alphabet)

def edit_source(base, trial, books, length=3, namespace=141000000, accept=None):
    """Whole-plan BE conditioning. `accept` checks ciphertext doubles if supplied."""
    book = books[trial % 9]
    r = stream(namespace, 'source', 'TB'+str(length), trial)
    rejected = dict(opening_tree=0, doubles=0)
    for attempt in range(1, 100001):
        pt = [x[:] for x in base['pt']]
        edits = []
        for t, parent, children in FORKS:
            group = children[r.below(len(children))]
            start = r.below(len(book['text'])-length+1)
            tokens = [book['alphabet'].index(x) for x in book['text'][start:start+length]]
            changed = sum(pt[i][t+1+k] != a for i in group for k, a in enumerate(tokens))
            for i in group:
                pt[i][t+1:t+1+length] = tokens
            edits.append(dict(fork=t, parent=parent, children=children, members=group,
                              L=length, at=t+1, start=start, tokens=tokens, changed=changed, masked=0))
        if not opening_ok(pt):
            rejected['opening_tree'] += 1
            continue
        if accept is not None and not accept(pt):
            rejected['doubles'] += 1
            continue
        return dict(pt=pt, edits=edits, structural_attempts=attempt, rejections=rejected)
    raise RuntimeError('BE whole-plan cap; no replacement allowed')

def make_key(A, trial):
    """Independent sampler of the written key law; fresh call order is disclosed.

    No historical key factory is called. The shared Mulberry32 and historical
    salt are retained, but this rewrite does not promise old seed->key identity.
    """
    r = stream(109000000, 'key', 16, 3, trial)
    sites = r.shuffle(range(N))
    readers = sites[:A]
    F = readers + sites[A:41]
    G = [x for x in range(N) if x not in set(F)]
    labels = r.shuffle(range(N))
    favorites, other = labels[:41], labels[41:]
    deck = [None]*N
    for positions, values in [(F, favorites), (G, other)]:
        for p, x in zip(positions, values):
            deck[p] = x
    common = [None]*N
    for positions in [F, G]:
        for p, x in zip(positions, r.shuffle(positions)):
            common[p] = x
    crosses = []
    for x, y in zip(r.shuffle(F), r.shuffle(G)):
        if r.below(1000000000) < C*1000000000:
            common[x], common[y] = common[y], common[x]
            crosses.append([x,y])
    fset = set(F)
    actions, pairs, attempts = [], [], []
    for a in range(A):
        for attempt in range(1, 100001):
            action = common[:]
            transcript = []
            for _ in range(16):
                x = r.below(N)
                crossing = r.below(1000000000) < C*1000000000
                region = G if ((x in fset) == crossing) else F
                eligible = [y for y in region if y != x]
                y = eligible[r.below(len(eligible))]
                action[x], action[y] = action[y], action[x]
                transcript.append([x, y])
            if all(action[p] != readers[a] for p in readers):
                actions.append(action);pairs.append(transcript);attempts.append(attempt)
                break
        else:
            raise RuntimeError('TC transcript cap; no key replacement allowed')
    return dict(family='near_class', declared_family='two_class_fixed', deck=deck, read=readers,
                S=common, actions=actions, pairs=pairs, attempts=attempts, favorites=favorites,
                regionF=F, regionN=G, shuffleCross=crosses, trial=trial, m=16, c=C,
                guard_universally_inactive=True)

def validate_key(k):
    universe = list(range(N))
    F, G = set(k['regionF']), set(k['regionN'])
    assert len(F) == 41 and len(G) == 42 and F.isdisjoint(G) and F|G == set(universe)
    assert len(set(k['read'])) == len(k['read']) and set(k['read']) <= F
    assert sorted(k['deck']) == sorted(k['S']) == universe
    assert {k['deck'][p] for p in F} == set(k['favorites'])
    assert len(k['actions']) == len(k['read']) == len(k['pairs'])
    for a, (action, pairs) in enumerate(zip(k['actions'], k['pairs'])):
        assert len(pairs) == 16
        predicted = k['S'][:]
        for x, y in pairs:
            assert x != y
            predicted[x], predicted[y] = predicted[y], predicted[x]
        assert predicted == action and sorted(action) == universe
        assert all(action[p] != k['read'][a] for p in k['read'])
    crossedF = [p for p in F if k['S'][p] in G]
    crossedG = [p for p in G if k['S'][p] in F]
    assert len(crossedF) == len(crossedG) == len(k['shuffleCross'])

def encode(k, pt):
    deck = k['deck'][:]
    out = []
    previous = -1
    for a in pt:
        y = deck[k['read'][a]]
        assert y != previous, 'guard would fire'
        out.append(y)
        deck = [deck[p] for p in k['actions'][a]]
        previous = y
    return out

def decode(k, ct):
    # Inverse/scatter physical implementation, separate from the pull encoder.
    deck = k['deck'][:]
    out = []
    previous = -1
    for y in ct:
        assert y != previous
        bank = {deck[p]: a for a,p in enumerate(k['read'])}
        a = bank[y]
        out.append(a)
        action = k['actions'][a]
        destination = [0]*N
        for new, old in enumerate(action):
            destination[old] = new
        next_deck = [None]*N
        for old, label in enumerate(deck):
            next_deck[destination[old]] = label
        deck = next_deck
        previous = y
    return out

def check_packet(k, pt, ct):
    validate_key(k)
    assert list(map(len,pt)) == list(map(len,ct)) == LENGTHS
    assert opening_ok(pt) and opening_ok(ct)
    for a, b in zip(pt, ct):
        assert encode(k, a) == b and decode(k, b) == a
        assert all(0 <= y < N for y in b)
    return sum(map(len,pt))
