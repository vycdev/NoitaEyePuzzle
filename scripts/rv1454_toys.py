"""Seven-card exhaustive oracle for the two variable-reader arms."""
from itertools import permutations, product
from random import Random
import sys

from rv1454_common import ASSETS, WORK, load, write

N = 7
IDENTITY = tuple(range(N))
SEED = 145400
COUNT = 32
TOYS = WORK / 'rv_toys'


def cycle_count(row):
    sites = set(row)
    count = 0
    while sites:
        k = min(sites)
        count += 1
        while k in sites:
            sites.remove(k)
            k = row[k]
    return count


ACTIONS = tuple(row for row in permutations(IDENTITY) if cycle_count(row) in (N, N-2))


def legal(row, r, readers):
    forbidden = (r-1) % N
    return all(row[site] != forbidden for site in readers)


def layouts(a, mode):
    for extra in permutations(range(1, N-1), a-1):
        reads = (0, *extra)
        if mode == 'spaced' and len({(v-u) % N for u, v in zip(reads, reads[1:])}) != 1:
            continue
        yield reads


def encode(texts, deck, actions, readers):
    output = []
    for text in texts:
        current = deck
        cards = []
        for x in text:
            cards.append(current[readers[x]])
            current = tuple(current[(i+1) % N] for i in actions[x])
        output.append(tuple(cards))
    return tuple(output)


def decode(ciphertexts, cri, deck, actions, readers):
    pushes = [tuple(row.index((r-1) % N) for r in IDENTITY) for row in actions]
    lookup = {r: x for x, r in enumerate(readers)}
    result = []
    for body, crib in zip(ciphertexts, cri, strict=True):
        positions = [deck.index(card) for card in IDENTITY]
        plain = []
        for c, hint in zip(body, crib, strict=True):
            x = lookup.get(positions[c])
            if x is None or (hint >= 0 and hint != x):
                return None
            plain.append(x)
            positions = [pushes[x][r] for r in positions]
        result.append(tuple(plain))
    return tuple(result)


def agree(candidate, constraints):
    return all(expected < 0 or x == expected for x, expected in zip(candidate, constraints, strict=True))


def matching_names(pins, ciphertext, known, readers, actions):
    """Deduce reset names directly by carrying reset-slot indices through a prefix."""
    names = list(pins)
    for body, crib in zip(ciphertext, known, strict=True):
        slots = IDENTITY
        for c, x in zip(body, crib, strict=True):
            if x < 0:
                break
            at = slots[readers[x]]
            if names[at] not in (-1, c):
                return
            names[at] = c
            slots = tuple(slots[(i+1) % N] for i in actions[x])
    pinned = [x for x in names if x >= 0]
    if len(pinned) != len(set(pinned)):
        return
    positions = [r for r, x in enumerate(names) if x < 0]
    for unused in permutations(sorted(set(IDENTITY)-set(pinned))):
        for r, x in zip(positions, unused, strict=True):
            names[r] = x
        yield tuple(names)


def oracle(fixture, mode):
    n, a, q, pins, ciphertext, crib = fixture
    assert n == N
    sets = set()
    for readers in layouts(a, mode):
        options = [(IDENTITY,)]
        for x in range(1, a):
            options.append(tuple(row for row in ACTIONS if agree(row, pins[x]) and
                                 legal(row, readers[x], readers)))
        for moves in product(*options):
            for names in matching_names(q, ciphertext, crib, readers, moves):
                text = decode(ciphertext, crib, names, moves, readers)
                if text is not None:
                    assert encode(text, names, moves, readers) == tuple(map(tuple, ciphertext))
                    sets.add((text, names, moves, readers))
    return sets


def build_graph(crib, ciphertext, reader_of):
    ids = {(): 0}
    edges, obs = [], []
    for known, cipher in zip(crib, ciphertext, strict=True):
        count = next((i for i, x in enumerate(known) if x < 0), len(known))
        prefix = ()
        for t in range(count):
            x = known[t]
            obs.append((ids[prefix], reader_of[x], cipher[t]))
            if t+1 == count:
                break
            extended = prefix+(x,)
            if extended not in ids:
                ids[extended] = len(ids)
                edges.append((ids[prefix], ids[extended], x))
            prefix = extended
    return len(ids), edges, obs


def packet(path, fixture, *, readers=None, budget=45, keep=1):
    n, a, q, pins, ciphertext, crib = fixture
    coordinates = tuple(range(a)) if readers is None else readers
    states, edges, observations = build_graph(crib, ciphertext, coordinates)
    lines = [(n, a, 4, budget, 0, SEED, 0), q, *pins,
             (states, len(edges), len(observations)), *edges, *observations, (0,), (len(crib),)]
    for ct, hints in zip(ciphertext, crib, strict=True):
        lines.extend([(len(ct),), ct, hints])
    lines.extend([(ASSETS/'lm_en.bin',), (keep,), ('-',), (ASSETS/'S_en.bin',),
                  (0,), ('-', 0, 'frequent')])
    path.write_text(''.join(' '.join(map(str, line))+'\n' for line in lines))


def generate():
    TOYS.mkdir(exist_ok=True)
    rng = Random(SEED)
    fixtures = []
    for i in range(24):
        a = 2 if i < 12 else 3
        choices = list(layouts(a, 'spaced'))
        if a == 3 and i % 2:
            choices = sorted(set(layouts(a, 'free'))-set(choices))
        readers = rng.choice(choices)
        q = tuple(rng.sample(IDENTITY, N))
        moves = (IDENTITY, *(rng.choice([row for row in ACTIONS if legal(row, readers[x], readers)])
                             for x in range(1, a)))
        available = 2 if i % 5 == 0 else a
        texts = [[b % 2, (b+1) % 2] + [rng.randrange(available) for _ in range(6)]
                 for b in range(3)]
        if a == 3 and available == 3 and i % 3 == 0:
            texts[1][0] = 2
        prefixes = (3, 4, 2)
        crib = [tuple(x if t < k else -1 for t, x in enumerate(body))
                for body, k in zip(texts, prefixes, strict=True)]
        ciphertext = encode(texts, q, moves, readers)
        q_keep = set(rng.sample(IDENTITY, (0, 2, 4, 7, 7, 7)[i % 6]))
        q_pin = tuple(x if r in q_keep else -1 for r, x in enumerate(q))
        row_pins = [IDENTITY]
        for x in range(1, a):
            row_keep = set(rng.sample(IDENTITY, (0 if i % 3 != 1 else 2) if x == 1 else 4+i%3))
            row_pins.append(tuple(y if r in row_keep else -1 for r, y in enumerate(moves[x])))
        fixture = (N, a, q_pin, row_pins, ciphertext, crib)
        directory = TOYS / str(i)
        directory.mkdir(exist_ok=True)
        packet(directory/'input.txt', fixture)
        fixtures.append(dict(fixture=fixture, q=q, T=moves, readers=readers, text=texts))
    # Short, pinned-row variants leave more than one legal completion.
    # The last two impose contradictory observations of a shared reset.
    for i in range(24, COUNT):
        a = 3
        readers = (0, 2, 4)
        moves = (IDENTITY,) * a
        q = tuple(rng.sample(IDENTITY, N))
        texts = ((0, 1, 0), (1, 0, 1)) if i < 30 else ((0, 1, 0), (0, 1, 0))
        crib = ((texts[0][0], -1, -1), (texts[1][0], -1, -1))
        ciphertext = encode(texts, q, moves, readers)
        if i >= 30:
            ciphertext = (ciphertext[0], ((ciphertext[1][0]+1) % N, *ciphertext[1][1:]))
        names = q if i % 2 else (q[0], -1, q[2], -1, -1, -1, -1)
        pins = (IDENTITY, IDENTITY, IDENTITY if i % 3 else (-1,) * N)
        fixture = (N, a, names, pins, ciphertext, crib)
        directory = TOYS / str(i)
        directory.mkdir(exist_ok=True)
        packet(directory/'input.txt', fixture)
        fixtures.append(dict(fixture=fixture, q=q, T=moves, readers=readers, text=texts))
    wrong = fixtures[0]
    old = wrong['fixture']
    wrong_readers = (0, next(r for r in range(1, N-1) if r != wrong['readers'][1]))
    wrong_fixture = (N, 2, wrong['q'], wrong['T'], old[4], old[5])
    directory = TOYS / 'wrong_layout'
    directory.mkdir(exist_ok=True)
    (directory/'readers.txt').write_text(' '.join(map(str, wrong_readers))+'\n')
    packet(directory/'input.txt', wrong_fixture, readers=wrong_readers, keep=0)
    write(TOYS/'fixtures.json', fixtures)


def hash_set(keys):
    import hashlib
    import json
    return hashlib.sha256(json.dumps(sorted(keys), separators=(',', ':')).encode()).hexdigest()


def native_keys(raw, fixture):
    n, a, q, pins, ciphertext, crib = fixture
    keys = set()
    for flat in raw:
        moves = tuple(tuple((y-1) % n for y in flat[x*n:(x+1)*n]) for x in range(a))
        names = tuple(flat[a*n:(a+1)*n])
        readers = tuple(flat[(a+1)*n:])
        assert agree(names, q) and all(agree(row, p) for row, p in zip(moves, pins, strict=True))
        assert all(legal(row, readers[x], readers) for x, row in enumerate(moves))
        text = decode(ciphertext, crib, names, moves, readers)
        assert text is not None
        assert encode(text, names, moves, readers) == tuple(map(tuple, ciphertext))
        keys.add((text, names, moves, readers))
    assert len(keys) == len(raw)
    return keys


def audit():
    fixtures = load(TOYS/'fixtures.json')
    receipt = []
    for i, record in enumerate(fixtures):
        fixture = record['fixture']
        for mode in ('prop', 'combined'):
            directory = TOYS/str(i)/mode
            result = load(directory/'native.json')
            assert result['status'] in ('ALL', 'UNSAT'), (i, mode, result['status'])
            expected = oracle(fixture, 'free')
            actual = native_keys(result['solutions'], fixture)
            assert actual == expected, (i, mode, len(actual), len(expected),
                                        next(iter(actual-expected), None), next(iter(expected-actual), None))
            receipt.append(dict(case=i, arm=mode, keys=len(actual), texts=len({k[0] for k in actual}),
                                layouts=len({k[3] for k in actual}), sha256=hash_set(actual)))
    write(TOYS/'audit.json', receipt)


if __name__ == '__main__':
    {'generate': generate, 'audit': audit}[sys.argv[1]]()
