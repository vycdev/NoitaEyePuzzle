"""Exhaustive F5 fit and short-schedule checks with literal charted grids."""

from collections import Counter, defaultdict
from itertools import combinations, product
from time import process_time

from settings418 import RESULTS, write_json
from model import RowCatalogue
from policy import PairReplies, shortest_subsets
from probe335 import ChartHistogram
from replay418 import ForwardRanks, chart_tables
from w335 import iter_bits
from w352_replay import repair_sequences

P = 5
FIT = ((1, 1), (2, 3), (3, 2))
RESERVE = (0, 10, 24)
PAIRS = tuple(combinations(range(P), 2))


def charted_words(points, table, charts):
    return {i: bytes(charts[i][table[point]] for point in points) for i in range(len(charts))}


def masks_for(table, repairs, raw, images):
    return sum(1 << i for i, chart in enumerate(images)
               if any(bytes(chart[table[x*P+y]] for x, y in path) == raw for path in repairs))


def literal_partition(point, p, charted, initial):
    return [sum(1 << chart for chart in iter_bits(initial) if charted[chart][point] == reply) for reply in range(p)]


def literal_scores(available, tables, masks):
    result = {}
    for point in available:
        legal = literal_partition(point, P, tables[0], masks[0])
        trade = Counter()
        for table, mask in zip(tables[1:], masks[1:]):
            trade.update({table[i][point] for i in iter_bits(mask)})
        result[point] = max(trade[reply] for reply in range(P) if legal[reply])
    return result


def audit_schedules(available, charts, target, parent, tables, initial, rank, second, rows):
    checked = Counter()
    root = [frozenset(iter_bits(mask)) for mask in initial]
    for depth in range(4):
        for schedule in combinations(available, depth):
            words = [defaultdict(int) for _ in tables]
            for i, (table, ids) in enumerate(zip(tables, root)):
                for chart in ids:
                    word = bytes(table[chart][point] for point in schedule)
                    words[i][word] |= 1 << chart
            for answer, mask in words[0].items():
                current = tuple(word.get(answer, 0) for word in words[1:])
                delta = list(initial[1:])
                for point, reply in zip(schedule, answer):
                    delta = rows.update(delta, point, reply)
                assert tuple(delta) == current
                literal_domains = tuple({charts[i][z] for i in iter_bits(mask)} for z in target)
                assert all(literal_domains)
                checked['branches'] += 1
                if depth == 3:
                    continue
                remains = sorted(set(available)-set(schedule))
                scores = literal_scores(remains, tables, (mask, *current))
                expected = min((score, pt) for pt, score in scores.items())
                assert rank.winner(remains, parent, PAIRS, current, mask) == expected
                assert second.winner(remains, parent, PAIRS, current, mask) == expected
                checked['rankings'] += 1
            checked['short_schedules'] += 1
    return checked


def check_subsets(available, charts, target, parent, hist, initial):
    # Compare every subset of an entire miniature seed against literal chart
    # words. Both candidate rules permit at most one ambiguous reserve.
    points = available[:7]
    names = tuple(parent[pos] for pos in points)
    affine = initial[0]
    if not affine & 1:
        return 0
    hard = hist.full ^ affine
    forecasts = charted_words(RESERVE, parent, charts)
    indices = list(range(len(points)))
    shortest = [None, None]
    feasible = [0, 0]
    for depth in range(len(indices)+1):
        for subset in combinations(indices, depth):
            values = tuple(points[i] for i in subset)
            replies = charted_words(values, parent, charts)
            worlds = defaultdict(list)
            for i in iter_bits(affine):
                worlds[replies[i]].append(i)
            enough = all(sum(len({forecasts[i][j] for i in ids}) == 1 for j in range(len(target))) >= len(target)-1
                         for ids in worlds.values())
            separates = enough and all(replies[i] not in worlds for i in iter_bits(hard))
            for arm, valid in enumerate((enough, separates)):
                if valid:
                    feasible[arm] += 1
                    if shortest[arm] is None:
                        shortest[arm] = subset
    assert shortest_subsets(names, target, affine, hard, hist) == (shortest, feasible)
    return 1 << len(indices)


def main():
    begin = process_time()
    hist = ChartHistogram(P)
    charts, _ = chart_tables(P, hist.menu)
    parent = bytes((2*x+3*y+4) % P for x, y in product(range(P), repeat=2))
    primes = [parent, *(bytes(parent[(b if x == a else a if x == b else x)*P+y]
                              for x, y in product(range(P), repeat=2)) for a, b in PAIRS)]
    tables = [[word.translate(image + bytes(range(P, 256))) for image in charts] for word in primes]
    assert all(all(set(table[r*P:(r+1)*P]) == set(range(P)) and set(table[r::P]) == set(range(P))
                   for r in range(P)) for charted in tables for table in charted)
    forms = defaultdict(dict)
    counts = Counter()
    rows = RowCatalogue(parent, hist)
    target = tuple(parent[i] for i in RESERVE)
    rank = PairReplies(hist)
    second = ForwardRanks(P, hist.menu, charts)
    for table, image, report in product(primes, charts, repair_sequences(FIT, P)):
        raw = bytes(image[table[x*P+y]] for x, y in FIT)
        repairs = tuple(repair_sequences(report, P))
        masks = [masks_for(rule, repairs, raw, charts) for rule in primes]
        got, _ = rows.fit(report, tuple(raw))
        assert got == masks[1:]
        avoid = {x*P+y for x, y in (*FIT, *report)} | set(RESERVE)
        available = tuple(i for i in range(P*P) if i not in avoid)
        if masks[0]:
            role = (bool(masks[0] & 1), masks[0].bit_count() > 1) if hasattr(int, 'bit_count') else (
                bool(masks[0] & 1), len(list(iter_bits(masks[0]))) > 1)
            forms[role].setdefault((available, tuple(masks)), None)
        counts['fit_packets'] += 1
        counts['pair_repair_chart_comparisons'] += len(primes)*len(repairs)*len(charts)
    for examples in forms.values():
        for available, initial in list(examples)[:6]:
            counts.update(audit_schedules(available, charts, target, parent, tables, initial, rank, second, rows))
            counts['seed_subsets'] += check_subsets(available, charts, target, parent, hist, initial)
            counts['short_schedule_packets'] += 1
    counts['legal_charted_tables'] = len(primes)*len(charts)
    result = {'checks': counts, 'cpu_seconds': process_time()-begin}
    print('F5', write_json(RESULTS / 'f5.json', result), result, flush=True)


if __name__ == '__main__':
    main()
