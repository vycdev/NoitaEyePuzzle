"""Independent exhaustive partition and rank checks on physical toy puzzle sheets."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from random import Random

from op1974_model import ARMS, GEN, Sheet, awake, bin_weight, labels, native, ranked_bins
from op1974_model import summarize, total_before
from os1967_toys import bare_costs, physical


def oracle(glyphs, rows, deck, limit):
    """Compare explicit offset projections, independently of graph counting."""
    histories = defaultdict(list)
    for row, letters in zip(glyphs, rows, strict=True):
        h = ()
        age = 0
        for t, (glyph, letter) in enumerate(zip(row, letters, strict=True)):
            if (letter < 0 and not age) or (letter >= 0 and age == limit):
                return False
            histories[h].append((t, glyph, letter))
            if letter < 0:
                h = (*h, t)
                age = 0
            else:
                age += 1
    readings = defaultdict(set)
    readings[None].add((0, -1))
    sites = defaultdict(set)
    for h, cells in histories.items():
        pins, clocks = {}, {}
        for t, glyph, letter in cells:
            if clocks.setdefault((t, letter), glyph) != glyph:
                return False
            if letter < 0 and pins.setdefault(glyph, t) != t:
                return False
        for t, glyph, letter in cells:
            component = None if glyph in pins else (h, glyph)
            origin = pins.get(glyph, 0)
            readings[component].add(((origin - t) % deck, letter))
            sites[component].add((h, glyph, origin))

    def consistent(coords):
        for (x, a), (y, b) in combinations(coords, 2):
            delta = (x - y) % deck
            if (x == y) != (a == b) or delta in (1, deck - 1):
                return False
        return True

    if not all(consistent(points) for points in readings.values()):
        return False
    for (a, first), (b, second) in combinations(readings.items(), 2):
        first_labels = {label: coord for coord, label in first}
        second_labels = {label: coord for coord, label in second}
        known = set(first_labels) & set(second_labels)
        if not known:
            continue
        shared = next(iter(known))
        delta = first_labels[shared] - second_labels[shared]
        translated = {(coord + delta) % deck for coord, _ in second}
        if len(translated) != len(second):
            raise AssertionError('Offset translation is one-to-one')
        if not consistent(first | {((coord + delta) % deck, label) for coord, label in second}):
            return False
        if any(h == j and g != k and (x - y - delta) % deck == 0
               for h, g, x in sites[a] for j, k, y in sites[b]):
            return False
    return True


def partitions(n, alphabet, prefix=(), classes=0):
    if not n:
        yield prefix
        return
    for label in range(min(classes + 1, alphabet)):
        yield from partitions(n - 1, alphabet, (*prefix, label), max(classes, label + 1))


def schedule_key(glyphs, rows):
    def actions(bodies, t):
        if not bodies or t == len(glyphs[0]):
            return ()
        ordinary = tuple(i for i in bodies if rows[i][t] >= 0)
        space = tuple(i for i in bodies if rows[i][t] < 0)
        action = glyphs[space[0]][t] if space else -1
        return (action, *actions(ordinary, t + 1), *actions(space, t + 1))

    return actions(tuple(range(len(glyphs))), 0)


def truth_pattern(values):
    ids = {}
    return tuple(-1 if v < 0 else ids.setdefault(v, len(ids)) for v in values)


def row_score(sheet, rows, costs):
    age = [0] * sheet.bodies
    score = 0
    for t in range(sheet.depth):
        seen = set()
        for i, row in enumerate(rows):
            space = row[t] < 0
            cost = costs[age[i]][space]
            if cost is None:
                return None
            if sheet.cells[i][t] not in seen:
                score += cost
                seen.add(sheet.cells[i][t])
            age[i] = 0 if space else age[i] + 1
    return score


def brute(sheet, limit):
    expected = {arm: [] for arm in ARMS}
    for space_bits in product((False, True), repeat=len(sheet.nodes)):
        values = [-1 if s else 0 for s in space_bits]
        rows = [[values[i] for i in cell_ids] for cell_ids in sheet.cells]
        scores = [row_score(sheet, rows, sheet.priors[arm]['costs']) for arm in ARMS]
        if None in scores:
            continue
        letters = space_bits.count(False)
        action = schedule_key(sheet.glyphs, rows)
        for equalities in partitions(letters, sheet.alphabet):
            p = iter(equalities)
            pattern = tuple(-1 if space else next(p) for space in space_bits)
            rows = [[pattern[i] for i in cell_ids] for cell_ids in sheet.cells]
            if not oracle(sheet.glyphs, rows, sheet.deck, limit):
                continue
            classes = len(set(equalities))
            for arm, score in zip(ARMS, scores, strict=True):
                key = score, letters, classes
                expected[arm].append((bin_weight(arm, key, sheet.priors),
                                      key, action, pattern))
    return {arm: sorted(rows, key=lambda item: (-item[0], *item[1:]))
            for arm, rows in expected.items()}


def toy_checks(seed, tick, deadline):
    rng = Random(seed)
    receipts = []
    for index in range(36):
        tick()
        deck = 8 + (index % 3)
        depth = 4 + index % 2
        limit = 2 + index % 2
        alphabet = 2 + (index % 2)
        n = 2 + (index % 3 == 0)
        offset = rng.randrange(deck)
        readers = [(offset + 2 * i) % deck for i in range(alphabet + 1)]
        rng.shuffle(readers)
        reset = tuple(rng.sample(range(deck), deck))
        sites = rng.sample(range(deck), 2 + index % 3)
        move = list(range(deck))
        for dst, src in zip(sites, sites[1:] + sites[:1], strict=True):
            move[dst] = src

        def source():
            row = []
            while len(row) < depth:
                row += [rng.choice((0, *range(2, alphabet + 1)))
                        for _ in range(rng.randint(1, limit))]
                row.append(1)
            return row[:depth]

        rows = [source() for _ in range(n)]
        if n == 3:
            rows[2][:3] = rows[0][:3]
            # Preserve legal word lengths at the splice.
            if row_score_for_one(rows[2], limit) is False:
                rows[2] = rows[0].copy()
        glyphs = labels(physical(rows, reset, readers, move)[0], depth)
        costs = bare_costs(limit)
        alt = [(None if a is None else a * 2, None if b is None else b + 1)
               for a, b in costs]
        priors = {ARMS[0]: dict(costs=costs, mixture=[[alphabet, '1']]),
                  ARMS[1]: dict(costs=alt, mixture=[[alphabet - 1, '1/3'], [alphabet, '2/3']])}
        case = Sheet(glyphs, priors, tick, deck=deck, alphabet=alphabet)
        truth, prefix = case.truth(rows, 1)
        assert prefix and oracle(glyphs, [[truth[i] for i in cell] for cell in case.cells],
                                 deck, limit)
        expected = brute(case, limit)
        wire = case.wire(GEN / 'toy_input.txt', truth)
        idx = GEN / 'toy_index'
        report = native(case, wire, deadline, truth, idx)
        assert report['status'] == 'EXACT' and report['truth']['retained'], index
        stats = {}
        for a, arm in enumerate(ARMS):
            rows_expected = expected[arm]
            hist = Counter(item[1] for item in rows_expected)
            assert report['hist'][arm] == hist, (index, arm)
            bins = ranked_bins(hist, arm, priors)
            true = report['truth']
            key = (true['costs'][a], true['letters'], true['classes'])
            true_rank = total_before(bins, key) + true['within'][a] + 1
            assert true_rank == next(i for i, row in enumerate(rows_expected, 1)
                                     if row[3] == truth_pattern(truth)), (index, arm)
            mass, thresholds = summarize(bins)
            assert mass == sum(row[0] for row in rows_expected)
            running = Fraction(0)
            coverage = {}
            for i, (weight, _, _, _) in enumerate(rows_expected, 1):
                running += weight
                for pct in (50, 90):
                    if running * 100 >= pct * mass:
                        coverage.setdefault(str(pct), i)
            assert coverage == thresholds, (index, arm)
            actual = []
            for _, (score, letters, classes), num in bins:
                start, schedules = report['index'][arm][score, letters]
                actual.extend(map(tuple, case.stream_rows(wire, f'{idx}.{a}', start, schedules,
                                                          classes, 0, num, deadline)))
            assert actual == [item[3] for item in rows_expected], (index, arm)
            stats[arm] = dict(survivors=len(actual), guesses=coverage, planted_rank=true_rank)
        receipts.append(dict(sheet=index, deck=deck, bodies=n, depth=depth,
                             prefix_nodes=len(case.nodes), arms=stats))
    return receipts


def row_score_for_one(row, limit):
    age = 0
    for cell in row:
        if (cell == 1 and age == 0) or (cell != 1 and age == limit):
            return False
        age = age + 1 if cell != 1 else 0
    return True
