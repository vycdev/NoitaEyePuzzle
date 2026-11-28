"""Independent exhaustive partition and rank checks on physical toy puzzle sheets."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from random import Random
import sys

from op1975_model import ARMS, GEN, OUT, ROOT, Sheet, awake, bin_weight, build, labels, native, ranked_bins
from nc1957_run import read, utc, write
from op1975_model import summarize, total_before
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


def stress_witness(glyphs, rows, deck):
    """Describe hard toy features independently of the native board builder."""
    by_group = defaultdict(list)
    for body, source in zip(glyphs, rows, strict=True):
        history = ()
        for t, (glyph, symbol) in enumerate(zip(body, source, strict=True)):
            by_group[history, glyph].append((t, symbol))
            if symbol == 1:
                history = (*history, t)
    pinned = defaultdict(set)
    relative = []
    for (history, _), entries in by_group.items():
        pin = next((t for t, symbol in entries if symbol == 1), None)
        if pin is None:
            relative.append({(-t) % deck for t, _ in entries})
        else:
            for t, symbol in entries:
                if symbol != 1:
                    pinned[(pin - t) % deck].add(history)
    cross_offsets = sorted(x for x, histories in pinned.items() if len(histories) >= 2)
    translations = sorted({(x - y + z) % deck for x in pinned for group in relative
                           for y, z in product(group, repeat=2)
                           if y != z and (x - y + z) % deck in (0, 1, deck - 1)})
    if cross_offsets and translations:
        return dict(cross_pinned_offsets=cross_offsets, near_origin=translations,
                    spaces_per_body=[row.count(1) for row in rows])
    return None


def fresh_toy(seed, stressed, tick):
    rng = Random(seed)
    deck = rng.choice((9, 10, 11) if stressed else (8, 9, 10))
    alphabet = 2 if stressed else rng.choice((2, 3))
    limit = 3 if stressed else rng.choice((2, 3))
    depth = 8 if stressed else rng.choice((4, 5))
    bodies = 2 if stressed else rng.choice((2, 3))
    symbols = (0, *range(2, alphabet + 1))
    costs = bare_costs(limit)
    alt = [(None if a is None else a * 2, None if b is None else b + 1)
           for a, b in costs]
    priors = {ARMS[0]: dict(costs=costs, mixture=[[alphabet, '1']]),
              ARMS[1]: dict(costs=alt, mixture=[[alphabet - 1, '1/3'], [alphabet, '2/3']])}
    for attempt in range(1, 20001):
        tick()
        offset = rng.randrange(deck)
        readers = [(offset + 2 * i) % deck for i in range(alphabet + 1)]
        if stressed:
            readers[0], readers[1] = readers[1], readers[0]
        else:
            rng.shuffle(readers)
        reset = tuple(rng.sample(range(deck), deck))
        sites = rng.sample(range(deck), rng.randint(2, 4))
        move = list(range(deck))
        for dst, src in zip(sites, sites[1:] + sites[:1], strict=True):
            move[dst] = src

        def source():
            row = []
            while len(row) < depth:
                row += [rng.choice(symbols) for _ in range(rng.randint(1, limit))]
                row.append(1)
            return row[:depth]

        rows = [source() for _ in range(bodies)]
        if not stressed and bodies == 3:
            prefix = rng.randrange(1, depth)
            splice = rows[0][:prefix] + rows[2][prefix:]
            if row_score_for_one(splice, limit):
                rows[2] = splice
        glyphs = labels(physical(rows, reset, readers, move)[0], depth)
        stress = (stress_witness(glyphs, rows, deck)
                  if stressed and all(row.count(1) >= 2 for row in rows) else None)
        if not stressed or stress:
            case = Sheet(glyphs, priors, tick, deck=deck, alphabet=alphabet)
            truth, prefix = case.truth(rows, 1)
            assert prefix
            return case, truth, limit, dict(seed=seed, attempt=attempt, stress=stress)
    raise RuntimeError(f'Could not construct stressed toy for seed {seed}')


def verify(case, truth, limit, deadline):
    planted = truth_pattern(truth)
    assert oracle(case.glyphs, [[truth[i] for i in cell] for cell in case.cells],
                  case.deck, limit)
    expected = brute(case, limit)
    wire = case.wire(GEN / 'toy_input.txt', truth)
    idx = GEN / 'toy_index'
    report = native(case, wire, deadline, truth, idx)
    assert report['status'] == 'EXACT' and report['truth']['retained'], report['truth']
    stats = {}
    for a, arm in enumerate(ARMS):
        rows_expected = expected[arm]
        hist = Counter(item[1] for item in rows_expected)
        bins = ranked_bins(report['hist'][arm], arm, case.priors)
        actual = []
        for _, (score, letters, classes), num in bins:
            start, schedules = report['index'][arm][score, letters]
            actual.extend(map(tuple, case.stream_rows(wire, f'{idx}.{a}', start, schedules,
                                                       classes, 0, num, deadline)))
        expected_patterns = [item[3] for item in rows_expected]
        if actual != expected_patterns or report['hist'][arm] != hist:
            extra = set(actual) - set(expected_patterns)
            missing = set(expected_patterns) - set(actual)
            raise AssertionError(dict(arm=arm, actual=len(actual), expected=len(expected_patterns),
                                      extra=min(extra, default=None),
                                      missing=min(missing, default=None),
                                      first_order_difference=next(
                                          (i for i, pair in enumerate(zip(actual, expected_patterns))
                                           if pair[0] != pair[1]), None)))
        true = report['truth']
        key = (true['costs'][a], true['letters'], true['classes'])
        true_rank = total_before(bins, key) + true['within'][a] + 1
        assert true_rank == expected_patterns.index(planted) + 1
        mass, thresholds = summarize(bins)
        assert mass == sum(row[0] for row in rows_expected)
        running = Fraction(0)
        coverage = {}
        for i, (weight, _, _, _) in enumerate(rows_expected, 1):
            running += weight
            for pct in (50, 90):
                if running * 100 >= pct * mass:
                    coverage.setdefault(str(pct), i)
        assert coverage == thresholds
        stats[arm] = dict(survivors=len(actual), guesses=coverage, planted_rank=true_rank)
    return dict(deck=case.deck, bodies=case.bodies, depth=case.depth,
                prefix_nodes=len(case.nodes), arms=stats)


def row_score_for_one(row, limit):
    age = 0
    for cell in row:
        if (cell == 1 and age == 0) or (cell != 1 and age == limit):
            return False
        age = age + 1 if cell != 1 else 0
    return True


def battery(seed_base):
    assert read(OUT / 'STAGE0.json')['status'] == 'MATCH'
    start = read(OUT / 'START.json')['awake_anchor']
    deadline = min(start + 10800, awake() + 1800)

    def tick():
        if awake() >= deadline:
            raise TimeoutError('Toy awake cap')

    def checkpoint(path, status, **data):
        write(OUT / f'{path}.json', dict(utc=utc(), awake_seconds=round(awake() - start, 3),
                                        status=status, raw_eye_reads=0, **data))

    tick()
    checkpoint(f'STAGE1_START_{seed_base}', 'START', seed_base=seed_base)
    build()
    old = read(ROOT / 'results/openpattern_1974_20261128/STAGE1.json')
    regression = Sheet(old['glyph_rows'], old['toy_priors'], tick,
                       deck=old['cards'], alphabet=old['alphabet'])
    witness = old['witness']
    assert not native(regression, regression.wire(GEN / 'regression-witness.wire', witness),
                      deadline, witness, check=True)
    disagreement = read(OUT / 'STAGE1_FAILURE.json')
    two_shifts = Sheet(disagreement['glyphs'], disagreement['priors'], tick,
                       deck=disagreement['deck'], alphabet=disagreement['alphabet'])
    witness = (0, 1, -1, 0, 0, -1, -1, 0, 0, -1, 0, 1, 1, 0, -1, 0)
    assert not oracle(two_shifts.glyphs, [[witness[i] for i in cells]
                                         for cells in two_shifts.cells], two_shifts.deck, 3)
    assert not native(two_shifts, two_shifts.wire(GEN / 'translation-witness.wire', witness),
                      deadline, witness, check=True)
    results = []
    for i in range(25):
        tick()
        if i == 0:
            case, truth, limit, info = regression, old['truth'], 3, dict(regression='toy 8')
        else:
            case, truth, limit, info = fresh_toy(seed_base + i - 1, i <= 8, tick)
        try:
            result = verify(case, truth, limit, deadline)
        except (AssertionError, RuntimeError, TimeoutError) as error:
            checkpoint(f'STAGE1_FAILURE_{seed_base}', 'TOY_DISAGREEMENT_OR_CAP', completed=results,
                       case=info, glyphs=case.glyphs, truth=truth, priors=case.priors,
                       deck=case.deck, alphabet=case.alphabet, error=repr(error))
            raise
        results.append({**info, **result})
        print(i, result['arms']['EN12']['survivors'], flush=True)
    assert all(result['arms']['EN12']['survivors'] == 5211 for result in results[:1])
    checkpoint('STAGE1', 'PASS', cases=results, new_cases=24, stressed=8,
               origin_witness_rejected=True, distinct_shift_witness_rejected=True,
               all_survivor_lists_and_ranks_equal=True)


if __name__ == '__main__':
    battery(int(sys.argv[1]))
