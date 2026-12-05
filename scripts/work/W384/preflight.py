"""Exhaustive F5 checks for fitting and exact reserve-domain replay."""

from collections import defaultdict
from itertools import product
from time import process_time

from settings384 import RESULTS
from model import RowCatalogue, repair_cells, write_json
from probe335 import ChartHistogram, CubicCatalogue
from scripts.work.W352.tiny import CHARTS, FIT, P, SITES, chart_permutations, charts_and_legality, literal_trades
from w352_replay import repair_sequences

RESERVE = ((0, 0), (2, 0), (4, 4))


def index(point):
    x, y = point
    return x*P + y


def check():
    begin = process_time()
    images = chart_permutations()
    histogram = ChartHistogram(P)
    parent = [[(2*x+3*y+4) % P for y in range(P)] for x in range(P)]
    rows = RowCatalogue(bytes(sum(parent, [])), histogram)
    affine = [bytes((a*x+b*y+c) % P for x, y in SITES)
              for a, b, c in product(range(1, P), range(1, P), range(P))]
    grids = [*affine, *map(bytes, literal_trades(parent))]
    charted = [[bytes(image[z] for z in grid) for image in images] for grid in grids]
    fits = repair_checks = endpoints = partitions = 0
    for reported in repair_sequences(FIT, P):
        variants = [tuple(map(index, seq)) for seq in repair_sequences(reported, P)]
        assert variants == [tuple(map(index, repair_cells(reported, i, P))) for i in range(len(variants))]
        grid_words = [[tuple(grid[cell] for cell in seq) for seq in variants] for grid in grids]
        literal = defaultdict(lambda: defaultdict(set))
        for i, world in enumerate(charted):
            for j, image in enumerate(world):
                for k, seq in enumerate(variants):
                    literal[tuple(image[cell] for cell in seq)][i, k].add(j)
        eligible = set(range(P*P)) - set(map(index, (*reported, *FIT, *RESERVE)))
        for raw in product(range(P), repeat=len(FIT)):
            match = histogram.word_filter(raw)
            direct = literal[raw]
            candidates = []
            expected_rows = []
            for i, words in enumerate(grid_words):
                charts_here = set()
                combined = 0
                for k, word in enumerate(words):
                    expected = direct.get((i, k), set())
                    actual = match(word)
                    assert actual == sum(1 << j for j in expected)
                    combined |= actual
                    charts_here.update(expected)
                    repair_checks += 1
                if i >= len(affine):
                    expected_rows.append(combined)
                if charts_here:
                    candidates.append((i, combined, charts_here))
            assert rows.fit(reported, raw)[0] == expected_rows
            fits += 1
            catalogue = CubicCatalogue([grids[i] for i, _, _ in candidates], RESERVE, histogram)
            masks = [mask for _, mask, _ in candidates]
            reserve_points = tuple(map(index, RESERVE))
            worlds = [charted[i][chart] for i, _, charts_here in candidates for chart in charts_here]
            assert catalogue.domains(masks) == [sorted({world[cell] for world in worlds})
                                                for cell in reserve_points]
            endpoints += 1
            for point in eligible:
                partitions += 1
                for reply in range(P):
                    actual = catalogue.update(masks, point, reply)
                    kept = [[j for j in ids if charted[i][j][point] == reply] for i, _, ids in candidates]
                    assert tuple(actual) == tuple(sum(1 << j for j in ids) for ids in kept)
                    assert catalogue.domains(actual) == [sorted({charted[i][j][cell]
                            for (i, _, _), ids in zip(candidates, kept) for j in ids})
                        for cell in reserve_points]
                    endpoints += 1
    return {'affine_tables': len(affine), 'row_trades_for_fit': len(grids)-len(affine),
            'charts': len(CHARTS), 'fit_packets': fits, 'per_repair_masks': repair_checks,
            'coordinate_partitions': partitions, 'reserve_domain_vectors': endpoints,
            'legal_charted_trades': charts_and_legality(images), 'cpu_seconds': process_time()-begin}


if __name__ == '__main__':
    result = check()
    print(result, write_json(RESULTS / 'f5_preflight.json', result), flush=True)
