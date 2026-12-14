"""Step 2088 practice law. Load only pure definitions, without historical runners."""
import ast
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
from random import Random
import re

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'scripts'
OUT = ROOT / 'results/work/W687'
TEMP = ROOT / 'generated/work_W687'
N, SPACE, BLANK, MIN_SIZE, MAX_SIZE = 83, 26, 27, 2, 35
IDENTITY = list(range(N))
SITES = range(BLANK)  # Only len(SITES) used for default bank size.
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
LAYOUT = 'results/windowlegal_2011_20261128/EYE_LAYOUT.json'
TIES = 'results/schedprice_2027_20261128/TIES.json'
DEAL = 'results/work/W671/deck.json'
BOOKS = dict(EN='data/reference_texts/kalevala_english_pg5186.txt',
             FI='data/reference_texts/kalevala_finnish_pg7000.txt')
FILES = [LAYOUT, TIES, DEAL, *BOOKS.values(), 'scripts/kf2088_score.cpp']


def pairwise(row):
    return zip(row, row[1:])


def strict_zip(a, b, strict):
    assert strict and len(a) == len(b)
    return zip(a, b)


def defs(module, names, **extra):
    path = 'scripts/' + module + '.py'
    FILES.append(path)
    tree = ast.parse((ROOT / path).read_text())
    tree.body = [x for x in tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))
                 and x.name in names.split()]
    assert len(tree.body) == len(names.split())
    scope = {**globals(), **extra}
    exec(compile(tree, path, 'exec'), scope)
    return [scope[x] for x in names.split()]


prefix_lengths, = defs('cz1759_model', 'prefix_lengths')
canonical, = defs('mk1961_practice', 'canonical')
coordinate_encrypt, = defs('cd1917_intake', 'encode')
support, legal, physical, encrypt, trace, replay = defs(
    'dr2012_model', 'support legal physical encrypt trace replay', zip=strict_zip)
_, _, bank = defs('nj1775_model', 'marked_bank separated bank')
universal_no_double, = defs('el1774_model', 'universal_no_double')
derangement, = defs('ra1941_model', 'derangement', zip=strict_zip)
_, make_key = defs('sc2082k_pilot', 'seed make_key')
Components, = defs('jp1746_model', 'Components')
equalities, = defs('wj1969_windows', 'equalities')
seed, = defs('wl2011_runtime', 'seed')
source_parts, word_clauses, validate_sheet = defs(
    'wl2011_cases', 'source_parts word_clauses validate_sheet')


def read(path):
    return json.loads((ROOT / path).read_text())


def digest(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def lcp(a, b):
    return next((t for t, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


geometry = read(LAYOUT)
ties = read(TIES)
assert all(geometry[k] == ties[k] for k in ('opening_pairs', 'opening_tree'))
geometry['windows'] = ties['trim_windows']
assert geometry['lengths'] == LENGTHS
PAIRS = list(map(tuple, geometry['opening_pairs']))
NODES = geometry['opening_tree']
tree_source, = defs('eg1279_generator', 'tree_source', L=LENGTHS, A=BLANK)
GROUPS, FLAGS, FORKS = source_parts(geometry)
CLAUSES = word_clauses(geometry, FLAGS, FORKS, 12)


@lru_cache(None)
def corpus(lang):
    path = ROOT / BOOKS[lang]
    text = path.read_text(encoding='utf-8-sig').upper().translate(str.maketrans('ÅÄÖ', 'AAO'))
    text = re.sub('[^A-Z]+', ' ', text).strip()
    return ['ABCDEFGHIJKLMNOPQRSTUVWXYZ '.index(x) for x in text]


def solve_part(clauses, costs, budget=200000):
    """Minimum unary costs under monotone clauses by exact branch and bound.

    Start with each cheapest value. Every extension must flip some still-free
    variable in each violated clause. Pack clauses up to flip costs for a lower bound,
    branch on which variable is flipped first, locking earlier choices.
    """
    base = {i for i, (no, yes) in costs.items() if yes < no}
    weight = {i: abs(no-yes) for i, (no, yes) in costs.items()}
    enabled = defaultdict(set)
    covers = defaultdict(set)
    bad = set()
    for j, clause in enumerate(clauses):
        for lit in clause:
            i = abs(lit)
            covers[i].add(j)
            if (lit > 0) == (i in base):
                enabled[j].add(i)
        if not enabled[j]:
            bad.add(j)
    best, sol, nodes = float('inf'), None, 0
    locked, changed = set(), set()

    def visit(cost):
        nonlocal best, sol, nodes
        nodes += 1
        if nodes > budget:
            raise RuntimeError('space projection search cap')
        if not bad:
            best, sol = cost, base ^ changed
            return
        free = []
        for j in sorted(bad):
            options = [abs(x) for x in clauses[j] if abs(x) not in locked]
            if not options:
                return
            free.append(options)
        # Fractional lower bound via a feasible dual hitting-set solution.
        # Each violated clause must consume one flip. Charge only the
        # minimum residual cost, leaving unused capacities available.
        bound = cost
        residual = weight.copy()
        for opts in free:
            charge = min(map(residual.get, opts))
            if charge:
                bound += charge
                if bound >= best:
                    return
                for v in opts:
                    residual[v] -= charge
        opts = free[0]
        def priority(i):
            gain = len(bad & covers[i])
            breaks = sum(len(enabled[j]) == 1 and i in enabled[j] for j in covers[i])
            return (weight[i] + breaks, -gain, i)
        opts.sort(key=priority)
        for i in opts:
            locked.add(i)
            if cost + weight[i] >= best:
                continue
            changed.add(i)
            for _ in range(2):
                for j in covers[i]:
                    enabled[j].symmetric_difference_update((i,))
                    if enabled[j]:
                        bad.discard(j)
                    else:
                        bad.add(j)
                if not _:
                    visit(cost + weight[i])
            changed.remove(i)
            if best == bound:
                break
        locked.difference_update(opts)

    visit(0)
    assert sol is not None
    assert all(any((i > 0) == (abs(i) in sol) for i in c) for c in clauses)
    edits = sum(min(pair) for pair in costs.values()) + best
    assert edits == sum(costs[i][i in sol] for i in costs)
    return sol, edits, nodes


def minimum(clauses, costs):
    """Solve a relaxation and add all currently violated constraints.
    The final feasible optimum of a subset certifies the full optimum.
    """
    base = {i for i, (no, yes) in costs.items() if yes < no}
    nodes, sol, active = 0, base, set()
    cache = {}
    while True:
        bad = {c for c in clauses if not any((x > 0) == (abs(x) in sol) for x in c)}
        if not bad:
            return sol, sum(costs[i][i in sol] for i in costs), nodes
        assert bad.isdisjoint(active)
        active.update(bad)
        groups = Components()
        parts = defaultdict(list)
        for c in sorted(active):
            for x in c:
                groups.join(abs(x), abs(c[0]))
        for c in sorted(active):
            parts[groups.root(abs(c[0]))].append(c)
        sol = base.copy()
        for cc in parts.values():
            ids = {abs(x) for c in cc for x in c}
            key = tuple(cc)
            if key not in cache:
                chosen, _, count = solve_part(cc, {i: costs[i] for i in ids})
                nodes += count
                cache[key] = chosen
            sol.difference_update(ids)
            sol.update(cache[key])


def draw(lang, label, quarter=None):
    book = corpus(lang)
    lo, hi = (1, 3) if quarter is None else (quarter, quarter+1)
    pool = book[len(book)*lo//4:len(book)*hi//4]
    prose, offsets = tree_source(pool, seed(f'source/{label}'), 'P')
    costs = {}
    for g, cells in enumerate(GROUPS, 1):
        spaces = sum(prose[i][t] == SPACE for i, t in cells)
        costs[g] = (spaces, len(cells)-spaces)
    spaces, edits, nodes = minimum(CLAUSES, costs)
    # wl2011_cases.draw_source's letter projection and fork repair.
    connected = defaultdict(set)
    for a, b in FORKS:
        connected[a].add(b)
        connected[b].add(a)
    ranks = dict.fromkeys(spaces, SPACE)
    text = [[None]*n for n in LENGTHS]
    rng = Random(seed(f'source/fork-colors/{label}'))
    for g, cells in enumerate(GROUPS, 1):
        if g not in ranks:
            banned = {ranks[h] for h in connected[g] if h in ranks}
            choices = [prose[i][t] for i,t in cells if prose[i][t] != SPACE and prose[i][t] not in banned]
            ranks[g] = choices[0] if choices else rng.choice(sorted(set(range(SPACE))-banned))
        for i, t in cells:
            text[i][t] = ranks[g]
    assert prefix_lengths(text) == PAIRS
    assert all(text[i][s] == text[j][t] for (i,s),(j,t) in equalities(geometry['windows']))
    assert all(row[0] != SPACE and all(x != SPACE or y != SPACE for x,y in pairwise(row))
               and all(SPACE in row[i:i+13] for i in range(len(row)-12)) for row in text)
    assert edits == sum((x == SPACE) != (y == SPACE) for a,b in zip(prose,text) for x,y in zip(a,b))
    return text, dict(edits=edits, branches=nodes, offsets=offsets)


def key_for(deck, advance, key):
    return dict(physical=list(deck), advance=advance, sites=list(key['readers']), row=key['moves'][26])


def packet(deck, advance, key, size, text):
    physical_key = key_for(deck, advance, key)
    assert legal(physical_key) and support(physical_key) == size
    reset = [deck[i*advance % 83] for i in IDENTITY]
    glyphs = coordinate_encrypt(key['readers'], reset, key['moves'], text)
    assert replay(physical_key, text, glyphs) == LENGTHS
    assert trace(physical_key, glyphs) == text
    assert len(validate_sheet(geometry, glyphs)) == 18
    return glyphs


def decks():
    p, s = 2147483647, 234899046
    e = read(DEAL)
    assert (e['p'], e['multiplier'], e['initial_state']) == (p, 16807, s)
    direct, other = IDENTITY[:], IDENTITY[:]
    for k,i in enumerate(range(82,0,-1),1):
        s = 16807*s % p
        j = (i*s+p//2)//p
        z = (234899046*pow(16807,k,p)) % p
        q, r = divmod(i*z, p)
        alt = q + (2*r > p)
        assert s == z == e['raw_draws'][k-1] and j == alt == e['j'][k-1]
        direct[i], direct[j] = direct[j], direct[i]
        other.insert(i,other.pop(alt))
        if alt != i:
            other.insert(alt,other.pop(i-1))
        assert other == direct
        if k == 9:
            short = direct[:]
    assert direct == e['deck'] and s == e['state_after_shuffle'] == 278659395
    assert short[74:] == direct[74:] == e['c0_by_id']
    return bytes(direct), bytes(short)


def head(rng, deck):
    return bytes(rng.sample(deck[:74],74)) + deck[74:]


def seeds():
    root = Random(687)
    return [root.getrandbits(128) for _ in range(129)]


def pair(i, value, lang, size, quarter=None, namespace='primary'):
    rng = Random(value)
    label = f'W687/{namespace}/{lang}/{size}/{i}/{rng.getrandbits(128)}'
    text, record = draw(lang, label, quarter)
    key, rejects = make_key(f'SEP{size}', label, lambda: None)
    advance = rng.randrange(1,83)
    deck, _ = decks()
    ctrl = head(rng, deck)
    a, b = [packet(order, advance, key, size, text) for order in (deck,ctrl)]
    rename = dict(zip(deck,ctrl))
    assert all([rename[x] for x in xrow] == yrow for xrow,yrow in zip(a,b))
    record.update(rejects=rejects[-1], lang=lang, size=size, i=i,
                  all83=len(set().union(*map(set,a))) == 83)
    return rng, a, b, record
