"""No-search diagnostic for the opened and randomly re-planted puzzles."""
from collections import Counter
from functools import cache
from math import factorial, log2, perm
from random import Random
import random
from pathlib import Path
import sys

from fg1412_common import runtime_packet
from fg1412_sources import serialize
from lb1394_common import READERS, parse_packet, prefix_graph
from rv1454_common import ASSETS, PYTHON, ROOT, WORK, checkpoint, child, load, pin, write
from rv1454_exactness import NATIVE, succeeded
from rv1454_grade import verify
from rv1454_publish import require_published

PLANTS = ('en0', 'en1', 'fi0', 'fi1')
REPLANTS = ('random_en0', 'random_fi0')
BITE_CASES = (*PLANTS, *REPLANTS)
LAYOUT_SEEDS = (145420261119, 145420261120)
KEY_SEEDS = (11454003000000, 11454003000001)
SEARCH_SEEDS = (1454004000, 1454004001)
VOTE_SHUFFLE_SEED = 245420261119
N, A = 29, 27
GENERATOR = ROOT / 'scripts/tq1283_common.py'


def replant():
    import ast

    for i, (original, case) in enumerate(zip(('en0', 'fi0'), REPLANTS, strict=True)):
        old = parse_packet(WORK / 'packets' / f'{original}.txt')
        truth = load(WORK / 'answers' / f'{original}.json')
        # Uniform on anchored layouts with reader 0 at site 0 and site 28 empty.
        readers = (0, *Random(LAYOUT_SEEDS[i]).sample(range(1, N-1), A-1))
        assert readers != READERS
        names = {'inverse', 'defect', 'legal', 'keygen', 'encrypt', 'decrypt'}
        nodes = [node for node in ast.parse(GENERATOR.read_text()).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
        assert {node.name for node in nodes} == names
        context = dict(random=random, readers=lambda n, a: readers)
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(GENERATOR), 'exec'), context)
        key, attempts = context['keygen'](KEY_SEEDS[i], N)
        text = truth['plaintext']
        ciphertext = context['encrypt'](text, key, N)
        assert context['decrypt'](ciphertext, key, N) == text
        assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
        packet = dict(ciphertext=ciphertext, language=old['language'], readers=readers,
                      crib=[[None if x < 0 else x for x in row] for row in old['crib']])
        target = WORK / 'packets' / f'{case}.txt'
        packed = serialize(target, packet, SEARCH_SEEDS[i])
        witness = dict(key, readers=readers, plaintext=text, row_rejections=attempts,
                       layout_seed=LAYOUT_SEEDS[i], key_seed=KEY_SEEDS[i], source=original)
        assert len(verify(witness, packed, 'free')) == 1027
        write(WORK / 'answers' / f'{case}.json', witness)
        (WORK / 'answers' / f'{case}.json').chmod(0o600)


def layout_count(domains, holes, n):
    """Count distinct complete layouts in the root mask projection exactly."""
    a = len(domains)
    anchor = 1 << (n-1)
    masks = sorted([*domains, anchor, *([holes & ~anchor] * (n-a-1))], key=int.bit_count)
    columns = Counter(sum(1 << i for i, mask in enumerate(masks) if mask & (1 << site))
                      for site in range(n))

    @cache
    def count(groups):
        if not groups:
            return 1
        suffix = Counter()
        for signature, amount in groups:
            suffix[signature >> 1] += amount
        result = 0
        for signature, multiplicity in groups:
            if not signature & 1:
                continue
            remaining = suffix.copy()
            later = signature >> 1
            remaining[later] -= 1
            if remaining.get(0, 0):
                continue
            del remaining[0]
            pattern = tuple(sorted((sig, qty) for sig, qty in remaining.items() if qty))
            result += multiplicity * count(pattern)
        return result

    total = count(tuple(sorted(columns.items())))
    assert total % factorial(n-a-1) == 0
    return total // factorial(n-a-1)


def count_check():
    from itertools import permutations

    rng = Random(1454)
    for _ in range(48):
        n, a = 7, rng.randrange(2, 6)
        domains = [1] + [rng.randrange(1 << (n-1)) for _ in range(a-1)]
        anchor = 1 << (n-1)
        holes = anchor | rng.randrange(anchor)
        wanted = sum(all(mask & (1 << r) for mask, r in zip(domains, sites, strict=True)) and
                     all(holes & (1 << r) for r in range(n) if r not in sites)
                     for sites in permutations(range(n-1), a))
        assert layout_count(domains, holes, n) == wanted
    base = [1] + [(1 << (N-1))-2] * (A-1)
    assert layout_count(base, (1 << N)-2, N) == perm(N-2, A-1)


def free_runtime(source, target, seconds, packet):
    """The serializer uses clamped sites; free-reader input names letters."""
    runtime_packet(source, target, seconds, packet['language'], ASSETS)
    lines = target.read_text().splitlines()
    _, edges, observations = prefix_graph(packet['ciphertext'], packet['crib'])
    by_site = {r:x for x,r in enumerate(READERS)}
    for index, (state, site, glyph) in enumerate(observations, 3 + A + len(edges)):
        assert tuple(map(int, lines[index].split())) == (state, site, glyph)
        lines[index] = f'{state} {by_site[site]} {glyph}'
    target.write_text('\n'.join(lines)+'\n')


def shuffle_observations(prepared, target, seed):
    rng = Random(seed)
    shuffled = []
    for ct in prepared['ciphertext']:
        body = list(ct)
        rng.shuffle(body)
        assert sorted(body) == sorted(ct)
        shuffled.append(body)
    _, _, obs = prefix_graph(shuffled, prepared['crib'])
    by_site = {r:x for x,r in enumerate(READERS)}
    target.write_text(''.join(f'{state} {by_site[r]} {glyph}\n' for state, r, glyph in obs))


def decode_diagnostics(path, readers):
    lines = path.read_text().splitlines()
    ok, holes = map(int, lines[0].split())
    assert ok, 'Sound propagation rejected a legal planted puzzle'
    domains = list(map(int, lines[1].split()))
    assert len(domains) == A and all(mask & (1 << r) for mask, r in zip(domains, readers, strict=True))
    orders = [list(map(int, row.split())) for row in lines[2:]]
    assert len(orders) == 2*A
    for i, order in enumerate(orders):
        mask = domains[i % A]
        assert sorted(order) == [r for r in range(N) if mask & (1 << r)]
    vote, control = ([order.index(r)+1 for order, r in zip(group, readers, strict=True)]
                     for group in (orders[:A], orders[A:]))
    without = perm(N-2, A-1)
    after = layout_count(domains, holes, N)
    assert 0 < after <= without
    return dict(layouts_before=without, layouts_after=after, bits_before=log2(without),
                bits_after=log2(after), bits_removed=log2(without)-log2(after),
                reader_domains=domains, hole_domain=holes, true_readers=list(readers),
                ranks=vote, shuffled_ranks=control, top3=sum(r <= 3 for r in vote),
                shuffled_top3=sum(r <= 3 for r in control),
                unforced=sum(m.bit_count()>1 for m in domains),
                unforced_top3=sum(rank <= 3 for rank, m in zip(vote, domains) if m.bit_count()>1),
                unforced_shuffled_top3=sum(rank <= 3 for rank, m in zip(control, domains) if m.bit_count()>1))


def bite():
    commit = require_published()
    checkpoint('STAGE2_START', published_freeze=commit)
    build = succeeded(child([PYTHON, '-B', __file__, 'generate'], WORK / 'replant', 60))
    rows = []
    for i, case in enumerate(BITE_CASES):
        packet = WORK / 'packets' / f'{case}.txt'
        witness = WORK / 'answers' / f'{case}.json'
        prepared = parse_packet(packet)
        truth = load(witness)
        readers = truth.get('readers', READERS)
        seed = VOTE_SHUFFLE_SEED + i
        destination = WORK / 'bite' / case
        destination.mkdir(parents=True, exist_ok=True)
        sham, runtime, native = [destination / name for name in ('sham.txt', 'input.txt', 'native.json')]
        shuffle_observations(prepared, sham, seed)
        free_runtime(packet, runtime, 45, prepared)
        measure = succeeded(child([NATIVE, runtime, native, '--rd-free', '--rv-prop', '--rv-vote',
                                   '--rv-root-only', '--rv-shuffle-votes', sham], destination, 60))
        location = native.with_suffix('.json.rv-root')
        calibration = destination / 'counts.json'
        counted = succeeded(child([PYTHON, '-B', __file__, 'count', location, witness, calibration],
                                  destination / 'count', 90))
        result = load(calibration)
        assert load(native)['expanded'] == 0
        qualifies = (result['bits_removed'] >= 10 or (2*result['top3'] >= A and
                     result['top3'] > result['shuffled_top3']))
        rows.append(dict(case=case, qualifies=qualifies, vote_shuffle_seed=seed, **result,
                         shuffle=pin(sham), diagnostics=pin(location), packet=pin(packet),
                         witness=pin(witness), measurements=measure, count=counted))
    qualifying = [r['case'] for r in rows if r['qualifies']]
    advance = len(qualifying) >= 2 and any(c in REPLANTS for c in qualifying)
    checkpoint('STAGE2', status='COMPLETE', advance=advance, rows=rows, qualifying=qualifying,
               replant_child=build, published_freeze=commit)


if __name__ == '__main__':
    if sys.argv[1:] == ['generate']:
        count_check()
        replant()
    elif sys.argv[1:2] == ['count']:
        location, witness, output = map(Path, sys.argv[2:])
        write(output, decode_diagnostics(location, load(witness).get('readers', READERS)))
    else:
        from rv1454_common import setup
        setup()
        bite()
