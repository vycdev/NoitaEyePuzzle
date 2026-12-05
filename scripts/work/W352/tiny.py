"""Exhaustive F5 checks for row-trade legality, charts, fits and reply partitions."""

from itertools import combinations, product
from time import process_time

from model import DIRECTIONS, RESULTS, RowCatalogue, repair_cells, write_json
from follow335 import ShiftHistogram
from w352_replay import fit_rows_literal, repair_sequences
from w335 import charts

P = 5
PAIRS = tuple(combinations(range(P), 2))
CHARTS = charts(P)
SITES = tuple(product(range(P), repeat=2))
FIT = ((1, 1), (2, 3), (3, 2))


def chart_permutations():
    result = []
    for pair in CHARTS:
        image = list(range(P))
        if pair:
            i, j = pair
            image[i], image[j] = image[j], image[i]
        result.append(image)
    return result


def literal_trades(parent):
    return [[parent[b if x == a else a if x == b else x][y] for x, y in SITES] for a, b in PAIRS]


def charts_and_legality(permutations):
    count = 0
    expected = set(range(P))
    for a, b, d in product(range(1, P), range(1, P), range(P)):
        parent = [[(a*x+b*y+d) % P for y in range(P)] for x in range(P)]
        for pair, table in zip(PAIRS, literal_trades(parent)):
            assert sum(table[x*P+y] != parent[x][y] for x, y in SITES) == 2*P
            # Degree three is expected over F5. Finite differences check it
            # independently of the row-support proof used over F83.
            first_column = [table[x*P] for x in range(P)]
            difference = first_column
            for step in range(4):
                difference = [(v-u) % P for u, v in zip(difference, difference[1:])]
                if step == 2:
                    assert difference[0] == difference[1] != 0
            assert difference == [0]
            for permutation in permutations:
                matrix = [[permutation[table[x*P+y]] for y in range(P)] for x in range(P)]
                assert all(set(line) == expected for line in (*matrix, *zip(*matrix)))
                count += 1
    return count


def fits_and_partitions(permutations):
    grid = [[(2*x+3*y+4) % P for y in range(P)] for x in range(P)]
    parent = bytes(value for row in grid for value in row)
    alternatives = literal_trades(grid)
    histogram = ShiftHistogram(P)
    model = RowCatalogue(parent, histogram)
    probes = replies = tickets = 0
    for plant, chart, fault in product([parent, *alternatives], permutations, range(1+len(FIT)*len(DIRECTIONS))):
        reported = list(repair_sequences(FIT, P))[fault]
        raw = tuple(chart[plant[x*P+y]] for x, y in FIT)
        repairs = [tuple(x*P+y for x, y in seq) for seq in repair_sequences(reported, P)]
        assert repairs == [tuple(x*P+y for x, y in repair_cells(reported, k, P)) for k in range(len(repairs))]
        expected = []
        for table in alternatives:
            ids = {i for i, image in enumerate(permutations)
                   if any(tuple(image[table[loc]] for loc in seq) == raw for seq in repairs)}
            expected.append(ids)
        masks, digest = model.fit(reported, raw)
        _, second, digest_again = fit_rows_literal(parent, reported, raw, P)
        assert masks == second == [sum(1 << i for i in ids) for ids in expected]
        assert digest == digest_again
        all_counts = model.counts_all(masks)
        for cell, packed in enumerate(all_counts):
            assert packed == model.counts_at(masks, cell)
            for raw_reply in range(P):
                literal = [{i for i in ids if permutations[i][table[cell]] == raw_reply}
                           for ids, table in zip(expected, alternatives)]
                assert histogram.count(packed, raw_reply) == sum(bool(ids) for ids in literal)
                assert model.update(masks, cell, raw_reply) == [sum(1 << i for i in ids) for ids in literal]
                replies += 1
            probes += 1
        tickets += 1
    return {'tickets': tickets, 'coordinate_partitions': probes, 'reply_branches': replies}


if __name__ == '__main__':
    start = process_time()
    permutations = chart_permutations()
    legal = charts_and_legality(permutations)
    result = {'affine_parents': 80, 'placements_per_parent': len(PAIRS),
              'charts_per_placement': len(CHARTS), 'legal_charted_trades': legal,
              'checks': fits_and_partitions(permutations)}
    result['cpu_seconds'] = process_time()-start
    print(result, write_json(RESULTS / 'tiny_f5.json', result))
