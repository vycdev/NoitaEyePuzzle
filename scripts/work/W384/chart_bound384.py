"""Check the single-table chart bounds and the F83 closed form for reserve names."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import process_time

from settings384 import BULK, CHARTS, NOTE, P, RESERVE, RESULTS
from focus384 import independent_name_count, sealed_inputs as focused_inputs
from model import pin, read_json, write_json
from queries import optimum
from replay384 import transcript_inputs
from w317_replay import literal, rename

SEED = 2026120538403


def discrepancies(reported, raw):
    return [i for i, (a, b) in enumerate(zip(reported, raw)) if a != b]


def check_no_identity(reported, observed, menu, alphabet):
    differences = discrepancies(reported, observed)
    assert differences and () not in menu
    count = len(differences)
    if count >= 3:
        assert len(menu) <= 1
    if count == 2:
        forced = {tuple(sorted((reported[i], observed[i]))) for i in differences}
        assert set(menu) <= forced
    if count == 1:
        assert len(menu) <= 5 and all(observed[differences[0]] in chart for chart in menu)
    witnesses = [z for z in alphabet if len({rename(chart, z) for chart in menu}) == len(menu)]
    assert witnesses
    return count


def star_graph(observed, menu, alphabet, center):
    unseen = set(alphabet)-set(observed)
    clique = set(combinations(sorted(unseen), 2))
    edges = set(menu)-{()}
    assert clique <= edges
    star = edges-clique
    assert all(center in edge for edge in star)
    return unseen, star


def formula(reserve, unseen, star):
    weights = Counter(reserve)
    assert len(unseen) >= len(weights)+2
    least = len(weights)
    for omission in [None, *(name for name, count in weights.items() if count == 1)]:
        wanted = set(weights)-{omission}
        forced = wanted & unseen
        observed = wanted-unseen
        extra = any(observed.intersection(edge) and not forced.intersection(edge) for edge in star)
        least = min(least, len(forced)+extra)
    return least


def tiny():
    alphabet = range(5)
    charts = ((), *combinations(alphabet, 2))
    words = tuple(product(alphabet, repeat=4))
    chart_orbits = {word: [tuple(rename(chart, z) for z in word) for chart in charts] for word in words}
    counts = Counter()
    maximum = defaultdict(int)
    for reported in words:
        candidates = {reported}
        for i in range(len(reported)):
            candidates.update(reported[:i]+(replacement,)+reported[i+1:] for replacement in alphabet)
        forward = defaultdict(set)
        without_identity = defaultdict(set)
        for normalized in candidates:
            for j, raw in enumerate(chart_orbits[normalized]):
                forward[raw].add(j)
                if raw != normalized:
                    without_identity[raw].add(j)
        for raw in words:
            inverse = {j for j, normalized in enumerate(chart_orbits[raw]) if normalized in candidates}
            restricted = {j for j in inverse if chart_orbits[raw][j] != raw}
            assert inverse == forward.get(raw, set())
            assert restricted == without_identity.get(raw, set())
            counts['report_raw_pairs'] += 1
            if raw != reported and restricted:
                d = check_no_identity(reported, raw, tuple(charts[j] for j in restricted), alphabet)
                maximum[d] = max(maximum[d], len(restricted))
                counts['nonidentity_menus'] += 1
            d = discrepancies(reported, raw)
            if len(d) == 1 and 0 in inverse:
                star_graph(raw, tuple(charts[j] for j in inverse), alphabet, raw[d[0]])
                counts['identity_star_menus'] += 1
    return {'counts': counts, 'maximum_charts_without_identity_by_discrepancies': maximum}


def random_stars():
    rng = Random(SEED)
    widths = Counter()
    for index in range(256):
        seen = rng.sample(range(P), rng.randrange(4, 13))
        center = rng.choice(seen)
        unseen = sorted(set(range(P))-set(seen))
        neighbors = rng.sample([z for z in range(P) if z != center], index % 6)
        star = {tuple(sorted((center, other))) for other in neighbors}
        menu = ((), *sorted(star | set(combinations(unseen, 2))))
        target_pool = (seen, unseen, list(range(P)), sorted(set(seen) | set(neighbors)))[index % 4]
        reserve = rng.choices(target_pool, k=9)
        closed = formula(reserve, set(unseen), star)
        assert closed == len(optimum(menu, reserve, 8, P)) == independent_name_count(menu, reserve)
        widths[closed] += 1
    return widths


def initial_cases():
    sources = [('primary', transcript_inputs, RESULTS / 'comparison.json'),
               ('focus', focused_inputs, RESULTS / 'focus_comparison.json')]
    checked, count = {}, defaultdict(Counter)
    for cohort, load, path in sources:
        _, public, seal, sealed, _ = load()
        judged = read_json(path)
        assert seal == judged['sealed_sha256']
        grade_by_id = {row['id']: row for row in judged['tickets']}
        for packet in public:
            name = packet['id']
            grade = grade_by_id[name]
            if grade.get('plan_status') != 'affine_cubic' or grade['kind'] == 'alias':
                continue
            record = sealed['records'][name]
            form, groups = record['fit_cubics'][0]
            normalized = tuple(literal(form, x, y) for x, y in packet['cells'])
            raw = tuple(packet['labels'])
            d = discrepancies(normalized, raw)
            menu = tuple(CHARTS[j] for j in sorted({j for _, menu in groups for j in menu}))
            names = record['plan']['names']
            if () not in menu:
                check_no_identity(normalized, raw, menu, range(P))
                assert len(names) <= 1
            elif len(d) == 1:
                unseen, star = star_graph(raw, menu, range(P), raw[d[0]])
                target = tuple(literal(form, x, y) for x, y in RESERVE)
                assert len(names) == formula(target, unseen, star)
            else:
                assert not d
            plan = record['plan']['points']
            a, b = plan['mixed'], plan['distinct_rows']
            row = {'identity': () in menu, 'chart_count': len(menu), 'initial_mismatches': len(d),
                   'names': len(names), 'same_coordinates': a == b, 'same_points_unordered': set(a) == set(b),
                   'kind': grade['kind']}
            checked[f'{cohort}/{name}'] = row
            key = f'{cohort}/{grade["kind"]}/{"identity" if row["identity"] else "no_identity"}'
            count[key][f'minimum_{len(names)}'] += 1
            count[key]['same_coordinates'] += row['same_coordinates']
            count[key]['same_points_unordered'] += row['same_points_unordered']
    return checked, count


def run():
    assert not (RESULTS / 'chart_bound.json').exists()
    start = process_time()
    protocol = BULK / 'chart_bound_frozen.md'
    protocol.write_bytes(NOTE.read_bytes())
    assert '### Follow-up C' in protocol.read_text()
    checks = tiny()
    widths = random_stars()
    cases, totals = initial_cases()
    result = {'source': pin(Path(__file__).resolve()), 'protocol': pin(protocol), 'tiny': checks,
              'random_star_seed': SEED, 'random_star_widths': widths, 'sealed_cases': cases,
              'sealed_totals': totals, 'cpu_seconds': process_time()-start}
    print('Chart bound SHA-256', write_json(RESULTS / 'chart_bound.json', result), checks, totals, flush=True)


if __name__ == '__main__':
    run()
