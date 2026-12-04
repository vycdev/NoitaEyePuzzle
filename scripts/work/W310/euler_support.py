"""Count and exhaust the endpoint-fixed Euler null's finite support."""

from collections import Counter, defaultdict
from itertools import product
import math
import time

from scan import HELD, NAMES, TRAIN, Run, exposure, held_score, scan, select


RUN_CAP = 100_000
HALF_CAP = 100_000
CPU_CAP = 180
WIDTHS = (2, 1)


class Capped(RuntimeError):
    pass


class Budget:
    def __init__(self):
        self.started = time.process_time()

    def check(self):
        if time.process_time() - self.started >= CPU_CAP:
            raise Capped("180 aggregate CPU seconds")


def bigrams(word):
    return Counter(zip(word, word[1:]))


def determinant(matrix):
    if not matrix:
        return 1
    grid = [row.copy() for row in matrix]
    sign, divisor = 1, 1
    size = len(grid)
    for i in range(size - 1):
        pivot_row = next((r for r in range(i, size) if grid[r][i]), None)
        if pivot_row is None:
            return 0
        if pivot_row != i:
            grid[i], grid[pivot_row] = grid[pivot_row], grid[i]
            sign = -sign
        pivot = grid[i][i]
        for r in range(i + 1, size):
            for c in range(i + 1, size):
                scaled = pivot * grid[r][c] - grid[r][i] * grid[i][c]
                grid[r][c], remainder = divmod(scaled, divisor)
                assert remainder == 0
            grid[r][i] = 0
        divisor = pivot
    return sign * grid[-1][-1]


def word_count(word):
    edges = bigrams(word)
    outdegree = Counter()
    for (a, _), n in edges.items():
        outdegree[a] += n
    root = word[-1]
    sources = sorted(set(word) - {root})
    # Directed outdegree Laplacian with the sink's row and column removed.
    matrix = [[(outdegree[a] if a == b else 0) - edges[a, b] for b in sources] for a in sources]
    trees = determinant(matrix)
    orders = math.factorial(outdegree[root]) * math.prod(math.factorial(outdegree[a] - 1) for a in sources)
    parallel = math.prod(math.factorial(n) for n in edges.values())
    answer, remainder = divmod(trees * orders, parallel)
    assert answer >= 1 and remainder == 0
    return answer


def enumerate_words(word, expected, budget):
    if expected > RUN_CAP:
        raise Capped(f"run support {expected} exceeds {RUN_CAP}")
    remaining = defaultdict(Counter)
    for (left, right), n in bigrams(word).items():
        remaining[left][right] = n
    current = [word[0]]
    found = []
    expanded = 0

    def visit(here):
        nonlocal expanded
        expanded += 1
        if expanded % 1024 == 0:
            budget.check()
        if len(current) == len(word):
            if here == word[-1]:
                found.append(tuple(current))
            return
        for next_symbol in remaining[here]:
            if remaining[here][next_symbol]:
                remaining[here][next_symbol] -= 1
                current.append(next_symbol)
                visit(next_symbol)
                current.pop()
                remaining[here][next_symbol] += 1

    visit(word[0])
    assert len(set(found)) == expected == len(found)
    assert word in found
    return found


def tiny_universe(budget):
    words = groups_checked = 0
    for n in range(1, 8):
        groups = defaultdict(list)
        for original in product(range(3), repeat=n):
            key = original[0], original[-1], tuple(sorted(bigrams(original).items()))
            groups[key].append(original)
        for group in groups.values():
            budget.check()
            count = word_count(group[0])
            assert count == len(group)
            assert set(enumerate_words(group[0], count, budget)) == set(group)
        words += 3**n
        groups_checked += len(groups)
    return dict(words=words, classes=groups_checked)


def half_words(catalog, panels, budget):
    local = [(run, words) for run, words in catalog if run.panel in panels]
    size = math.prod(len(words) for _, words in local)
    if size > HALF_CAP:
        raise Capped(f"Cartesian half support {size} exceeds {HALF_CAP}")
    for variant in product(*(words for _, words in local)):
        budget.check()
        yield [Run(run.panel, run.row, run.start, word) for (run, _), word in zip(local, variant)]


def collect_training(catalog, budget):
    locks = {width: Counter() for width in WIDTHS}
    for variant in half_words(catalog, TRAIN, budget):
        for width in WIDTHS:
            pair, _ = select(scan(variant, width, TRAIN))
            locks[width][pair] += 1
    return locks


def collect_held(catalog, locks, budget):
    score_counts = {width: Counter() for width in WIDTHS}
    exposure_counts = {width: Counter() for width in WIDTHS}
    pair_support = {width: {pair: dict(exposed_held_variants=0, score_counts=Counter())
                            for pair in locks[width]} for width in WIDTHS}
    for variant in half_words(catalog, HELD, budget):
        for width in WIDTHS:
            held = scan(variant, width, HELD)
            any_exposed = bool(exposure(held.heads)["reaching_floor"])
            exposure_counts[width]["held_variants_with_any_exposure"] += any_exposed
            for pair, multiplicity in locks[width].items():
                outcome = held_score(held, pair)
                pair_census = pair_support[width][pair]
                pair_census["exposed_held_variants"] += outcome["exposed"]
                pair_census["score_counts"][outcome["score"]] += 1
                score_counts[width][outcome["score"]] += multiplicity
                exposure_counts[width]["packets_with_selected_exposure"] += multiplicity * outcome["exposed"]
                exposure_counts[width]["packets_with_any_success"] += multiplicity * bool(outcome["successful_heads"])
    support = {width: sorted(((pair, counts) for pair, counts in by_pair.items()), key=lambda item: str(item[0]))
               for width, by_pair in pair_support.items()}
    return score_counts, exposure_counts, support


def exact(runs, observed):
    budget = Budget()
    qualification = tiny_universe(budget)
    per_run, catalog = [], []
    for run in runs:
        count = word_count(run.word)
        per_run.append(dict(panel=NAMES[run.panel], row=run.row, start=run.start, length=len(run.word), count=count))
        catalog.append((run, count))
    train_count = math.prod(count for run, count in catalog if run.panel in TRAIN)
    held_count = math.prod(count for run, count in catalog if run.panel in HELD)
    proof = dict(per_run=per_run, qualification=qualification, train_variants=train_count,
                 held_variants=held_count, packet_count=train_count * held_count)
    try:
        support = [(run, enumerate_words(run.word, count, budget)) for run, count in catalog]
        locks = collect_training(support, budget)
    except Capped as exc:
        return dict(**proof, complete=False, phase="run support or training half", cap=str(exc),
                    cpu_seconds=time.process_time() - budget.started)
    assert all(sum(counts.values()) == train_count for counts in locks.values())
    selections = {width: sorted(((pair, n) for pair, n in by_pair.items()), key=lambda item: (-item[1], str(item[0])))
                  for width, by_pair in locks.items()}
    try:
        score_counts, exposure_counts, pair_support = collect_held(support, locks, budget)
    except Capped as exc:
        return dict(**proof, complete=False, phase="held half", cap=str(exc), training_selections=selections,
                    cpu_seconds=time.process_time() - budget.started)
    assert all(sum(hist.values()) == train_count * held_count for hist in score_counts.values())
    return dict(**proof, complete=True, training_selections=selections, score_counts=score_counts,
                exposure_counts=exposure_counts, held_profiles_by_selected_pair=pair_support,
                tail_numerators={width: sum(n for s, n in hist.items() if s >= observed[width])
                                 for width, hist in score_counts.items()},
                cpu_seconds=time.process_time() - budget.started)
