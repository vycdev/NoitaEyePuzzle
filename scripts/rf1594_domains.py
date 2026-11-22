"""Project exact local W4 return-window constraints onto reader offsets."""
from collections import Counter, defaultdict, deque
from itertools import combinations_with_replacement
from types import SimpleNamespace

from cg1426_pool import MeteredFormula, ProjectedModel
from lf1591_paths import route_lanes
from lf1591_remedies import rotate_key
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues, SEED
from wl1585_coordinates import keys

GAP = 12


def anchor_letter(packet):
    counts = Counter(letter for body in packet["crib"] for letter in body)
    return max(range(packet["a"]), key=lambda letter: (counts[letter], -letter))


def canonical(packet, key):
    return rotate_key(key, -key["readers"][anchor_letter(packet)])


def windows_by_pair(packet, endpoints_only=False):
    groups = defaultdict(set)
    for body, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        for end, glyph in enumerate(glyphs):
            for start in range(max(0, end-GAP), end):
                if glyphs[start] != glyph:
                    continue
                letters = tuple(body[start:end+1])
                if endpoints_only:
                    pattern = (0,) * len(letters)
                else:
                    names = {}
                    pattern = tuple(names.setdefault(g, len(names)) for g in glyphs[start:end+1])
                groups[tuple(sorted((letters[0], letters[-1])))].add((letters, pattern))
    return {pair: sorted(windows) for pair, windows in groups.items()}


def position(formula, n):
    choices = [formula.fresh() for _ in range(n)]
    formula.exactly_one(choices)
    return choices


class WindowPaths:
    """Trace each recorded emission back to its window's initial deck."""
    def __init__(self, formula, n, alphabet):
        self.formula, self.n = formula, n
        self.advance = list(range(1, n)) + [0]
        self.readers = {letter: position(formula, n) for letter in alphabet}
        for column in zip(*self.readers.values(), strict=True):
            formula.amo(column)
        case = SimpleNamespace(n=n, a=len(alphabet))
        _, moves = keys(formula, case, [(1 << n)-1] * ((case.a+1)*n), self.advance)
        self.moves = dict(zip(alphabet, moves, strict=True))
        self.lanes, self.paths = {}, {}

    def rewind(self, letter, past):
        path = letter, past
        if not past:
            return self.readers[letter]
        if path not in self.paths:
            formula = self.formula
            after = self.rewind(letter, past[:-1])
            before = position(formula, self.n)
            move = past[-1]
            if move not in self.lanes:
                self.lanes[move] = route_lanes(formula, self.moves[move], self.advance)
            diagonal, inputs, outputs = self.lanes[move]
            advanced = [before[old] for old in self.advance]
            for guard, left, right in zip(diagonal, advanced, after, strict=True):
                formula.equality(guard, left, right)
            for source, target in zip(inputs, outputs, strict=True):
                selected_glyph = formula.fresh()
                for slots, observations in ((source, advanced), (target, after)):
                    for selected, observed in zip(slots, observations, strict=True):
                        formula.equality(selected, observed, selected_glyph)
            self.paths[path] = before
        return self.paths[path]

    def add_window(self, letters, pattern, endpoints_only):
        representatives = {}
        indices = (0, len(pattern)-1) if endpoints_only else range(len(pattern))
        for index in indices:
            glyph = pattern[index]
            before = self.rewind(letters[index], letters[:index][::-1])
            same = representatives.setdefault(glyph, before)
            if same is not before:
                for left, right in zip(same, before, strict=True):
                    self.formula.add(-left, right)
        for column in zip(*representatives.values(), strict=True):
            self.formula.amo(column)


def pair_projection(n, pair, windows, endpoints_only=False, enumerate_models=False, progress=None):
    """Exactly solve this pair's windows, with a fresh deck per window."""
    left, right = pair
    alphabet = sorted({letter for letters, _ in windows for letter in letters})
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        formula = MeteredFormula(solver)
        paths = WindowPaths(formula, n, alphabet)
        formula.add(paths.readers[left][0])
        for letters, pattern in windows:
            paths.add_window(letters, pattern, endpoints_only)
        solver.set_phases(formula.phases)
        candidates = [0] if left == right else range(1, n)
        if not enumerate_models or left == right:
            allowed = [difference for difference in candidates
                       if solver.solve(assumptions=[paths.readers[right][difference]])]
        else:
            allowed = []
            choices = paths.readers[right]
            values = ProjectedModel(FixedValues(solver))
            while len(allowed) < n-1 and solver.solve():
                offset = next(i for i in candidates if choices[i] in values)
                allowed.append(offset)
                formula.add(-choices[offset])
                if progress:
                    progress(sorted(allowed), solver.accum_stats())
        return sorted(allowed), formula.counts(), solver.accum_stats()


def reader_domains(n, a, anchor, projections):
    """Arc consistency for pairwise difference tables and injective readers."""
    domains = [set(range(n)) for _ in range(a)]
    domains[anchor] = {0}
    allowed = {}
    for (left, right), offsets in projections.items():
        if left == right:
            if not offsets:
                domains[left].clear()
            continue
        allowed[left, right] = offsets
        allowed[right, left] = [(-value) % n for value in offsets]
    arcs = deque(allowed)
    while arcs:
        left, right = arcs.popleft()
        supported = {site for site in domains[left]
                     if any((site+offset) % n in domains[right] for offset in allowed[left, right])}
        if supported != domains[left]:
            domains[left] = supported
            arcs.extend((neighbor, left) for neighbor in range(a) if neighbor not in (left, right))
    return [sorted(row) for row in domains]


def project(packet, progress=None, endpoints_only=False):
    n, a = packet["n"], packet["a"]
    assert packet["sites"] is None and not packet["moves"] and not packet["names"]
    anchor = anchor_letter(packet)
    groups = windows_by_pair(packet, endpoints_only=endpoints_only)
    rows, projections = [], {}
    totals, largest = Counter(), 0
    for pair in combinations_with_replacement(range(a), 2):
        windows = groups.get(pair, ())
        theoretical = [0] if pair[0] == pair[1] else list(range(1, n))
        if windows:
            allowed, cnf, stats = pair_projection(n, pair, windows, endpoints_only=endpoints_only)
            totals.update(stats)
            largest = max(largest, cnf["clauses"])
        else:
            allowed = theoretical
        projections[pair] = allowed
        rows.append(dict(letters=list(pair), windows=len(windows), allowed=allowed))
        if progress and windows:
            progress(len(rows), len(windows), totals)
    domains = reader_domains(n, a, anchor, projections)
    off_diagonal = [row for row in rows if row["letters"][0] != row["letters"][1]]
    return dict(status="PASS", anchor=anchor, gap=GAP, cards=n, alphabet=a, pairs=rows,
                observations="endpoints" if endpoints_only else "full_windows",
                domains=domains, windows=sum(map(len, groups.values())), window_groups=len(groups),
                checked_offsets=sum((1 if left == right else n-1) for left, right in groups),
                offset_candidates=len(off_diagonal)*(n-1),
                offsets_removed=sum(n-1-len(row["allowed"]) for row in off_diagonal),
                reduced_pairs=sum(len(row["allowed"]) < n-1 for row in off_diagonal),
                unanchored_sites=n*a, anchored_sites=1+(a-1)*(n-1),
                remaining_sites=sum(map(len, domains)), largest_pair_cnf_clauses=largest,
                solver_totals=dict(totals))


def r0(pool, packet):
    if pool.names is not None:
        anchor = anchor_letter(packet)
        pool.formula.add(pool.reader[anchor][0])
        pool.topology["rotation_anchors"] = 1


def r1(pool, packet, table):
    assert (table["anchor"], table["cards"], table["alphabet"], table["gap"]) == (
        anchor_letter(packet), pool.n, pool.a, GAP)
    if pool.names is None:
        return
    with pool.formula.section("r1_reader_domains"):
        for letter, (row, domain) in enumerate(zip(pool.reader, table["domains"], strict=True)):
            if letter == table["anchor"]:
                continue
            for site, literal in enumerate(row[1:], start=1):
                if site not in domain:
                    pool.formula.add(-literal)
        for row in table["pairs"]:
            left, right = row["letters"]
            if left == right:
                continue
            for offset in sorted(set(range(1, pool.n))-set(row["allowed"])):
                for site in table["domains"][left]:
                    other = (site+offset) % pool.n
                    if other in table["domains"][right]:
                        pool.formula.add(-pool.reader[left][site], -pool.reader[right][other])


def survives(table, readers):
    n = table["cards"]
    assert readers[table["anchor"]] == 0
    assert all(site in domain for site, domain in zip(readers, table["domains"], strict=True))
    for row in table["pairs"]:
        left, right = row["letters"]
        assert (readers[right]-readers[left]) % n in row["allowed"], row
