"""Independent A: deleted cyclic orders, edge records, integer-mask checker."""
import hashlib
import itertools
import json

CELLS = ((7, 5), (11, 7), (101, 83))

def build(p, n):
    maps = []
    for b in range(1, p):
        raw = [(j * b) % p for j in range(p)]
        assert len(set(raw)) == p
        visible = [v for v in raw if v < n]
        assert len(visible) == n
        row = [-1] * n
        for j, x in enumerate(visible):
            row[x] = visible[(j + 1) % n]
        maps.append(row)
    pairs = []
    for i in range(p - 1):
        for j in range(i + 1, p - 1):
            hits = [x for x in range(n) if maps[i][x] == maps[j][x]]
            pairs.append([i + 1, j + 1, hits])
    return dict(p=p, n=n, maps=maps, pairs=pairs)

def authenticate(cell):
    p, n = cell['p'], cell['n']
    assert (p, n) in CELLS
    assert len(cell['maps']) == p - 1
    for row in cell['maps']:
        assert len(row) == n and sorted(row) == list(range(n))
        x, visited = 0, set()
        for _ in range(n):
            assert x not in visited
            visited.add(x)
            assert row[x] != x
            x = row[x]
        assert x == 0 and len(visited) == n
    expected = build(p, n)
    assert cell == expected, 'A complete arithmetic/pair authentication'

def check(cell, cert):
    p = cell['p']
    menu, cover = cert['menu'], cert['cover']
    assert isinstance(menu, list) and menu
    assert all(type(x) is int and 1 <= x < p for x in menu)
    assert len(set(menu)) == len(menu)
    adjacency = [0] * p
    for b, d, xs in cell['pairs']:
        if xs:
            adjacency[b] |= 1 << d
            adjacency[d] |= 1 << b
    mask = sum(1 << b for b in menu)
    assert all(adjacency[b] & mask == 0 for b in menu), 'A lower collision'
    used = 0
    for block in cover:
        assert isinstance(block, list) and block
        assert all(type(b) is int and 1 <= b < p for b in block)
        assert len(set(block)) == len(block)
        bits = sum(1 << b for b in block)
        assert not used & bits, 'A duplicate upper vertex'
        for b in block:
            assert adjacency[b] & bits == bits ^ (1 << b), 'A nonclique'
        used |= bits
    assert used == sum(1 << b for b in range(1, p)), 'A missing upper vertex'
    assert len(menu) <= len(cover)
    return len(menu), len(cover)

def exhaustive(cell):
    m = cell['p'] - 1
    assert m in (6, 10)
    edges = [(b - 1, d - 1) for b, d, xs in cell['pairs'] if xs]
    best, count = 0, 0
    for mask in range(1 << m):
        count += 1
        if all(not (mask >> b & 1 and mask >> d & 1) for b, d in edges):
            best = max(best, mask.bit_count())
    return {'alpha': best, 'subsets': count}

def parse_candidate(raw):
    def unique(items):
        out = {}
        for k, v in items:
            assert k not in out, 'duplicate JSON key'
            out[k] = v
        return out
    root = json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    flats, covers = [], []
    def visit(x):
        if isinstance(x, dict):
            for v in x.values(): visit(v)
        elif isinstance(x, list):
            if x and all(type(v) is int for v in x): flats.append(x)
            if x and all(isinstance(v, list) and v and
                         all(type(t) is int for t in v) for v in x): covers.append(x)
            for v in x: visit(v)
    visit(root)
    size = max(map(len, flats))
    menus = [x for x in flats if len(x) == size]
    assert len(menus) == len(covers) == 1, 'candidate shape is ambiguous'
    return dict(menu=menus[0], cover=covers[0])

def catalogue(cell, cert, depth):
    # Explicit tuples of source indices; raw-order maps drive encoding.
    h = hashlib.sha256()
    counts = []
    for k in (27, 30):
        menu = sorted(cert['menu'])[:k]
        assert len(menu) == k
        for rev in (False, True):
            rows = [dict((cell['maps'][b-1][x], i) for i,b in enumerate(menu))
                    for x in range(cell['n'])]
            assert all(len(r) == k for r in rows)
            words = symbols = 0
            for length in range(depth + 1):
                for word in itertools.product(range(k), repeat=length):
                    x, labels = 0, []
                    for i in word:
                        x = cell['maps'][menu[i]-1][x]
                        labels.append(cell['n']-1-x if rev else x)
                    x, decoded = 0, []
                    for label in labels:
                        y = cell['n']-1-label if rev else label
                        decoded.append(rows[x][y])
                        x = y
                    assert tuple(decoded) == word
                    x, reen = 0, []
                    for i in decoded:
                        x = cell['maps'][menu[i]-1][x]
                        reen.append(cell['n']-1-x if rev else x)
                    assert reen == labels
                    h.update(json.dumps([k, int(rev), list(word), labels, decoded, reen],
                                        separators=(',', ':')).encode() + b'\n')
                    words += 1
                    symbols += length
            counts.append([k, int(rev), words, symbols])
    return {'depth':depth, 'cells':counts, 'words':sum(r[2] for r in counts),
            'symbols':sum(r[3] for r in counts), 'sha256':h.hexdigest()}
